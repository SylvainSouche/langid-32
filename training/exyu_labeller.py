#!/usr/bin/env python3
"""Train the Croatian / Bosnian / Serbian labeller, A form (hashed character n-grams).

Three independent outputs (hr, bs, sr), on the rows of corpus/exyu_rows.py; a label of -1 is not
trained. Same features, models and checkpoint format as the main A routes, so LanguageIdentifier
loads it. Keeps the epoch with the lowest validation loss.
"""
import argparse, json, os, random, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pyarrow.parquet as pq, torch
from langid32.training.features import char_ngram_ids, embedding_bag_batch, sparse_rows
from langid32.training.inference import build_model
from langid32.training.train import masked_bce

LANGUAGES = ("hr", "bs", "sr")


def featurise(job):
    texts, buckets = job
    ids = [np.asarray(char_ngram_ids(t, buckets), dtype=np.int32) for t in texts]
    return np.concatenate(ids), np.fromiter(map(len, ids), np.int64, len(ids))


def features(texts, buckets, workers):
    chunks = [(texts[i:i + 4000], buckets) for i in range(0, len(texts), 4000)]
    with ProcessPoolExecutor(workers) as ex:
        parts = list(ex.map(featurise, chunks))
    return np.concatenate([p[0] for p in parts]), np.r_[0, np.cumsum(np.concatenate([p[1] for p in parts]))]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rows", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--route", choices=("a1", "a2"), default="a2")
    p.add_argument("--ngram-buckets", type=int, default=131072)
    p.add_argument("--embedding-dimension", type=int, default=32)
    p.add_argument("--hidden-dimension", type=int, default=512)
    p.add_argument("--learning-rate", type=float, default=2e-3)
    p.add_argument("--batch-size", type=int, default=512)
    p.add_argument("--max-epochs", type=int, default=15)
    p.add_argument("--patience", type=int, default=2)
    p.add_argument("--limit", type=int, help="first rows only (trial)")
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--seed", type=int, default=20261221)
    a = p.parse_args()
    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    a.output.mkdir(parents=True, exist_ok=True)
    d = pq.read_table(a.rows).to_pydict()
    n = min(a.limit or len(d["text"]), len(d["text"]))
    y = torch.tensor(np.stack([d[l][:n] for l in LANGUAGES], 1), dtype=torch.float32)
    split = np.asarray(d["split"][:n]); started = time.time()
    flat, start = features(d["text"][:n], a.ngram_buckets, a.workers)
    print(json.dumps({"rows": n, "ngrams": len(flat), "seconds": round(time.time() - started)}), flush=True)
    hyper = {"ngram_buckets": a.ngram_buckets, "embedding_dimension": a.embedding_dimension,
             "hidden_dimension": a.hidden_dimension, "dropout": .1, "oos_output": "single"}
    model = build_model(a.route, hyper, len(LANGUAGES))
    optimizer = torch.optim.AdamW(model.parameters(), lr=a.learning_rate, weight_decay=1e-5)
    schedule = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, factor=.3, patience=0)

    def forward(rows):
        if a.route == "a1":
            return model(sparse_rows([flat[start[i]:start[i + 1]].tolist() for i in rows], a.ngram_buckets))
        ids = np.concatenate([flat[start[i]:start[i + 1]] for i in rows])
        sizes = start[rows + 1] - start[rows]
        return model(torch.from_numpy(ids.astype(np.int64)), torch.from_numpy(np.r_[0, np.cumsum(sizes)[:-1]]))

    train, valid = np.flatnonzero(split == "train"), np.flatnonzero(split == "validation")
    best, stale = float("inf"), 0
    for epoch in range(1, a.max_epochs + 1):
        t = time.time(); model.train(); order = np.random.permutation(train); total = 0.
        for i in range(0, len(order), a.batch_size):
            rows = order[i:i + a.batch_size]
            loss = masked_bce(forward(rows), y[rows])
            optimizer.zero_grad(set_to_none=True); loss.backward(); optimizer.step(); total += loss.item() * len(rows)
        model.eval()
        with torch.no_grad():
            z = torch.cat([forward(valid[i:i + 2048]) for i in range(0, len(valid), 2048)])
        v = float(masked_bce(z, y[valid])); schedule.step(v)
        known = y[valid] >= 0; right = ((z > 0) == (y[valid] == 1)) & known
        print(json.dumps({"epoch": epoch, "train_loss": round(total / len(order), 5), "validation_loss": round(v, 5),
                          "validation_right": {l: round(float(right[:, k].sum() / known[:, k].sum()), 4) for k, l in enumerate(LANGUAGES)},
                          "seconds": round(time.time() - t)}), flush=True)
        if v < best:
            best, stale = v, 0
            torch.save({"route": a.route, "classes": list(LANGUAGES), "hyper": hyper, "epoch": epoch, "validation_loss": v,
                        "target_type": "multi_label_language_validity", "model_state": model.state_dict(),
                        "config": {k: str(x) for k, x in vars(a).items()}}, a.output / "best.pt")
        else:
            stale += 1
            if stale > a.patience: break


if __name__ == "__main__":
    main()
