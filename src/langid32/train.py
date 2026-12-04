"""Shared multi-label training and validation loop for the three model routes."""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

import pyarrow.parquet as pq
import torch
from torch.nn import functional as F

from .features import byte_ids, char_ngram_ids, embedding_bag_batch, sparse_rows
from .models import ByteTransformer, CharEmbeddingBag, SparseNgramLogReg, parameter_count
from .settings import load_config


def read_records(directory: Path):
    records = []
    for path in [directory / "monolingual.parquet"] + [
            directory / ("multilingual_" + str(k) + ".parquet") for k in (2, 3, 4, 5)]:
        if not path.is_file():
            raise ValueError("Missing prepared training Parquet: " + str(path))
        records.extend(pq.read_table(path).to_pylist())
    return records


def batch_inputs(records, route, device, max_bytes, ngram_buckets=65536, embedding_dimension=32):
    texts = [record["text"] for record in records]
    if route == "a1":
        rows = [char_ngram_ids(text, buckets=ngram_buckets) for text in texts]
        return sparse_rows(rows, ngram_buckets).to_dense().to(device)
    if route == "a2":
        rows = [char_ngram_ids(text, buckets=ngram_buckets) for text in texts]
        return embedding_bag_batch(rows, device=device)
    sequences = [byte_ids(text, max_bytes=max_bytes) for text in texts]
    width = max(map(len, sequences))
    padded = [seq + [0] * (width - len(seq)) for seq in sequences]
    return torch.tensor(padded, dtype=torch.long, device=device)


def multilabel_metrics(y_true, y_pred, classes):
    tp = [0] * len(classes)
    fp = [0] * len(classes)
    fn = [0] * len(classes)
    exact = 0
    for truth, prediction in zip(y_true, y_pred):
        exact += int(truth == prediction)
        for i, (actual, predicted) in enumerate(zip(truth, prediction)):
            if actual and predicted:
                tp[i] += 1
            elif predicted:
                fp[i] += 1
            elif actual:
                fn[i] += 1
    per_language = {}
    f1s = []
    for i, language in enumerate(classes):
        precision = tp[i] / (tp[i] + fp[i]) if tp[i] + fp[i] else 0.0
        recall = tp[i] / (tp[i] + fn[i]) if tp[i] + fn[i] else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        f1s.append(f1)
        per_language[language] = {"precision": precision, "recall": recall,
                                  "f1": f1, "support": tp[i] + fn[i]}
    micro_p = sum(tp) / (sum(tp) + sum(fp)) if sum(tp) + sum(fp) else 0.0
    micro_r = sum(tp) / (sum(tp) + sum(fn)) if sum(tp) + sum(fn) else 0.0
    micro_f1 = 2 * micro_p * micro_r / (micro_p + micro_r) if micro_p + micro_r else 0.0
    return {"exact_set_accuracy": exact / len(y_true) if y_true else 0.0,
            "macro_f1": sum(f1s) / len(f1s), "micro_precision": micro_p,
            "micro_recall": micro_r, "micro_f1": micro_f1,
            "per_language": per_language}


@torch.no_grad()
def evaluate(model, records, route, classes, device, batch_size, max_bytes,
             ngram_buckets, embedding_dimension, threshold):
    model.eval()
    truths, predictions = [], []
    total_loss, count = 0.0, 0
    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]
        x = batch_inputs(batch, route, device, max_bytes, ngram_buckets, embedding_dimension)
        y = torch.tensor([r["labels"] for r in batch], dtype=torch.float32, device=device)
        logits = model(*x) if isinstance(x, tuple) else model(x)
        total_loss += F.binary_cross_entropy_with_logits(logits, y, reduction="sum").item()
        count += len(batch)
        truths.extend(y.to(torch.int8).cpu().tolist())
        predictions.extend((torch.sigmoid(logits) >= threshold).to(torch.int8).cpu().tolist())
    metrics = multilabel_metrics(truths, predictions, classes)
    metrics["loss"] = total_loss / (count * len(classes)) if count else None
    return metrics


def train(args):
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = torch.device(args.device or (
        "cuda" if torch.cuda.is_available() else
        "mps" if torch.backends.mps.is_available() else "cpu"
    ))
    data_dir = Path(args.data)
    manifest_path = data_dir / "dataset-manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Missing dataset-manifest.json; language-vector order must be explicit")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    classes = list(manifest.get("language_order", []))
    if not classes or len(classes) != len(set(classes)):
        raise ValueError("Dataset manifest has an invalid language order")
    records = read_records(data_dir)
    for row in records:
        if len(row["labels"]) != len(classes) or any(value not in (0, 1) for value in row["labels"]):
            raise ValueError("Every training row must have a binary target for all configured languages")
        if sum(row["labels"]) != int(row["language_count"]):
            raise ValueError("Target vector cardinality does not match language_count")
        if len(row["languages"]) != int(row["language_count"]):
            raise ValueError("Language list cardinality does not match language_count")
    train_rows = [row for row in records if row["split"] == "train"]
    valid_rows = [row for row in records if row["split"] == "validation"]
    if not train_rows or not valid_rows:
        raise ValueError("train and validation splits must both be non-empty")

    if args.route == "a1":
        model = SparseNgramLogReg(buckets=args.ngram_buckets, classes=len(classes))
    elif args.route == "a2":
        model = CharEmbeddingBag(buckets=args.ngram_buckets, dimension=args.embedding_dimension, classes=len(classes))
    else:
        model = ByteTransformer(max_bytes=args.max_bytes, dimension=args.dimension, layers=args.layers,
                                heads=args.heads, ff_dimension=args.feedforward_dimension,
                                classes=len(classes), dropout=args.dropout)
    model.to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    best_loss = float("inf")
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    history = []
    for epoch in range(1, args.epochs + 1):
        model.train()
        order = list(range(len(train_rows)))
        random.shuffle(order)
        started = time.perf_counter()
        for offset in range(0, len(order), args.batch_size):
            batch = [train_rows[i] for i in order[offset:offset + args.batch_size]]
            x = batch_inputs(batch, args.route, device, args.max_bytes,
                             args.ngram_buckets, args.embedding_dimension)
            y = torch.tensor([r["labels"] for r in batch], dtype=torch.float32, device=device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(*x) if isinstance(x, tuple) else model(x)
            loss = F.binary_cross_entropy_with_logits(logits, y)
            loss.backward()
            optimizer.step()
        validation = evaluate(model, valid_rows, args.route, classes, device,
                              args.batch_size, args.max_bytes, args.ngram_buckets,
                              args.embedding_dimension, args.threshold)
        row = {"epoch": epoch, "validation": validation,
               "epoch_seconds": time.perf_counter() - started}
        history.append(row)
        print(json.dumps(row, ensure_ascii=False))
        if validation["loss"] < best_loss:
            best_loss = validation["loss"]
            torch.save({"route": args.route, "classes": classes,
                        "target_type": "multi_label_language_presence",
                        "threshold": args.threshold, "model_state": model.state_dict(),
                        "config": vars(args)}, output / "best.pt")
    report = {
        "route": args.route, "classes": classes,
        "target_type": "multi_label_language_presence_independent_sigmoid",
        "threshold": args.threshold, "device": str(device),
        "parameter_count": parameter_count(model),
        "parameter_bytes_fp32": parameter_count(model) * 4,
        "history": history,
    }
    (output / "training-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", choices=("a1", "a2", "b"), required=True)
    parser.add_argument("--data", required=True, help="Directory containing five prepared Parquet files")
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", help="Central TOML profile; defaults to config/langid32.toml")
    parser.add_argument("--languages", default="config/languages.txt")
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--batch-size", type=int)
    parser.add_argument("--learning-rate", type=float)
    parser.add_argument("--max-bytes", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--device", help="cpu, cuda, mps, or auto")
    args = parser.parse_args()
    config = load_config(args.config)
    training = config["training"]
    route = training["routes"][args.route]
    args.epochs = args.epochs if args.epochs is not None else int(training["epochs"])
    args.batch_size = args.batch_size if args.batch_size is not None else int(training["batch_size"])
    args.learning_rate = args.learning_rate if args.learning_rate is not None else float(route["learning_rate"])
    args.max_bytes = args.max_bytes if args.max_bytes is not None else int(training["max_bytes"])
    args.seed = args.seed if args.seed is not None else int(training["seed"])
    args.device = args.device if args.device is not None else str(training["device"])
    args.threshold = float(training["prediction_threshold"])
    args.ngram_buckets = int(route.get("ngram_buckets", 65536))
    args.embedding_dimension = int(route.get("embedding_dimension", 32))
    args.dimension = int(route.get("dimension", 128))
    args.layers = int(route.get("layers", 4))
    args.heads = int(route.get("heads", 4))
    args.feedforward_dimension = int(route.get("feedforward_dimension", 384))
    args.dropout = float(route.get("dropout", 0.1))
    if args.device == "auto":
        args.device = None
    if args.epochs < 1 or args.batch_size < 1 or args.max_bytes < 1 or args.learning_rate <= 0:
        parser.error("epochs, batch-size, max-bytes and learning-rate must be positive")
    if not 0.0 < args.threshold < 1.0:
        parser.error("prediction threshold must be between zero and one")
    train(args)


if __name__ == "__main__":
    main()
