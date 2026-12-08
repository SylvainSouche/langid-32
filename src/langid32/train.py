"""Train one of the three model routes on the prepared multi-label dataset.

Policy (docs/evaluation-policy.md): training mixes are regenerated every epoch, the
per-language thresholds are re-tuned on validation after every epoch, and training stops
when validation macro-F1 at those thresholds stops improving.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import torch
from torch.nn import functional as F

from .evaluation import macro_f1, report, tune_thresholds
from .inference import build_model, encode, forward, pick_device, predict_scores, release_cache
from .mixing import is_mixable, make_mixtures, per_anchor_counts
from .models import parameter_count
from .settings import load_config
from .training_data import AUGMENTED_SOURCES

OTHER = "other"

HYPER_KEYS = ("max_bytes", "ngram_buckets", "embedding_dimension", "dimension", "layers",
              "heads", "feedforward_dimension", "dropout", "word_buckets", "word_dimension", "word_dropout")


@dataclass
class Rows:
    """Texts with a compact (rows x languages) int8 target matrix and per-row metadata."""
    texts: list[str]
    labels: np.ndarray
    ids: list[str]
    sources: list[str]

    def __len__(self) -> int:
        return len(self.texts)

    @property
    def lengths(self) -> np.ndarray:
        return np.fromiter((len(text) for text in self.texts), dtype=np.int64, count=len(self.texts))

    @property
    def language_counts(self) -> np.ndarray:
        """Languages present per row (ignored cells, -1, do not count)."""
        return (self.labels == 1).sum(1)

    def take(self, index) -> "Rows":
        index = np.asarray(index, dtype=np.int64)
        return Rows([self.texts[i] for i in index], self.labels[index],
                    [self.ids[i] for i in index], [self.sources[i] for i in index])

    @staticmethod
    def concat(*parts: "Rows") -> "Rows":
        return Rows([t for p in parts for t in p.texts], np.concatenate([p.labels for p in parts]),
                    [i for p in parts for i in p.ids], [s for p in parts for s in p.sources])

    @staticmethod
    def from_dicts(rows: list[dict], width: int) -> "Rows":
        labels = np.asarray([row["labels"] for row in rows], dtype=np.int8).reshape(len(rows), width)
        return Rows([row["text"] for row in rows], labels, [str(row["id"]) for row in rows],
                    [row.get("source") or "" for row in rows])


def load_prepared(directory: Path):
    """Return (manifest, classes, {split: Rows}) for the five prepared Parquets."""
    manifest_path = directory / "dataset-manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Missing dataset-manifest.json; language-vector order must be explicit")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    classes = list(manifest.get("language_order", []))
    if not classes or len(classes) != len(set(classes)):
        raise ValueError("Dataset manifest has an invalid language order")
    parts: dict[str, list[Rows]] = {"train": [], "validation": [], "test": []}
    for name in ["monolingual.parquet"] + [f"multilingual_{k}.parquet" for k in (2, 3, 4, 5)]:
        path = directory / name
        if not path.is_file():
            raise ValueError("Missing prepared training Parquet: " + str(path))
        names = pq.ParquetFile(path).schema_arrow.names
        columns = ["id", "text", "split", "labels", "language_count"] + (["source"] if "source" in names else [])
        table = pq.read_table(path, columns=columns)
        flat = np.asarray(table.column("labels").combine_chunks().flatten(), dtype=np.int8)
        if flat.size != table.num_rows * len(classes):
            raise ValueError("Every row must have a binary target for all configured languages")
        labels = flat.reshape(table.num_rows, len(classes))
        if not np.isin(labels, (-1, 0, 1)).all():
            raise ValueError("Targets must be 1 (present), 0 (absent) or -1 (ignored) for every language")
        if not ((labels == 1).sum(1) == np.asarray(table.column("language_count"))).all():
            raise ValueError("Target vector cardinality does not match language_count")
        splits = np.asarray(table.column("split").to_pylist())
        texts = table.column("text").to_pylist()
        ids = [str(i) for i in table.column("id").to_pylist()]
        sources = (table.column("source").to_pylist() if "source" in columns else [""] * table.num_rows)
        del table
        for split in parts:
            index = np.flatnonzero(splits == split)
            parts[split].append(Rows([texts[i] for i in index], labels[index],
                                     [ids[i] for i in index], [sources[i] or "" for i in index]))
    return manifest, classes, {split: Rows.concat(*rows) for split, rows in parts.items()}


def _option(args, name, default):
    value = getattr(args, name, None)
    return default if value is None else value


def limit_per_language(rows: Rows, cap: int, fraction: float, seed: int) -> Rows:
    """Deterministic per-language subsample of single-language rows (debug, learning curves)."""
    if cap <= 0 and fraction >= 1.0:
        return rows
    # Rows with no language present (name-only fragments) form their own group, -1.
    language = np.where((rows.labels == 1).any(1), rows.labels.argmax(1), -1)
    rng = random.Random(seed)
    kept = []
    for j in sorted(set(language.tolist())):
        values = np.flatnonzero(language == j).tolist()
        rng.shuffle(values)
        keep = len(values)
        if fraction < 1.0:
            keep = max(1, round(keep * fraction))
        if cap > 0:
            keep = min(keep, cap)
        kept.extend(values[:keep])
    return rows.take(sorted(kept))


def _empty(width: int) -> Rows:
    return Rows([], np.zeros((0, width), dtype=np.int8), [], [])


def crop_text(text: str, min_chars: int, max_chars: int, rng: random.Random) -> str:
    """An excerpt of min_chars..max_chars characters of ``text`` (shorter than the text).

    In text with spaces the excerpt starts at a word and is cut back to the last whole word
    (never below min_chars), or on to the end of the word if that still fits; otherwise
    (Chinese, Japanese) it is cut at characters.
    """
    length = rng.randint(min_chars, min(max_chars, len(text) - 1))
    if " " in text:
        starts = [0] + [k + 1 for k, c in enumerate(text) if c == " " and k + 1 + min_chars <= len(text)]
        start = rng.choice(starts)
        end = start + length
        if end < len(text) and text[end] != " ":   # mid-word: back to the last whole word,
            back = text.rfind(" ", start, end)     # or on to the end of this one if that fits
            forward = text.find(" ", end)
            forward = len(text) if forward < 0 else forward
            if back - start >= min_chars:
                end = back
            elif forward - start <= max_chars:
                end = forward
        return text[start:end].strip()
    start = rng.randint(0, len(text) - length)
    return text[start:start + length].strip()


def _croppable(rows: Rows) -> np.ndarray:
    single = (rows.labels == 1).sum(1) == 1
    plain = np.array([s not in AUGMENTED_SOURCES for s in rows.sources], dtype=bool)
    return single & plain if len(rows) else np.zeros(0, bool)


def short_crops(rows: Rows, share: float, min_chars: int, max_chars: int, rng: random.Random) -> Rows:
    """Short excerpts of single-language training rows, drawn afresh every epoch.

    ``share`` x len(rows) excerpts of min_chars..max_chars characters keep their row's labels
    (see crop_text). Name-only and other augmented rows are not cropped.
    """
    if share <= 0:
        return _empty(rows.labels.shape[1])
    ok = _croppable(rows)
    eligible = [i for i in np.flatnonzero(ok).tolist() if len(rows.texts[i]) > min_chars]
    if not eligible:
        return _empty(rows.labels.shape[1])
    chosen = [eligible[rng.randrange(len(eligible))] for _ in range(round(share * len(rows)))]
    texts = [crop_text(rows.texts[i], min_chars, max_chars, rng) for i in chosen]
    ids = [f"crop:{rows.ids[i]}" for i in chosen]
    return Rows(texts, rows.labels[chosen], ids, ["short_crop"] * len(chosen))


def balance_source_lengths(rows: Rows, bands: list[tuple[int, int, float]], rng: random.Random,
                           classes: list[str]) -> tuple[Rows, dict]:
    """Shorten part of each source's long rows so that no source is long text only.

    Rows are grouped by (language, source); for each band (min_chars, max_chars, share), a
    group with fewer than ``share`` of its rows in that length band gets enough of its longer
    rows replaced by an excerpt in the band (see crop_text) to reach the share. Rows are
    replaced, not added, so a source keeps its weight; the choice is drawn afresh every epoch,
    so every full row is still seen in most epochs. Augmented and multi-label rows are left as
    they are. Returns the rows and, per "language/source", how many rows each band received.
    """
    if not bands or not len(rows):
        return rows, {}
    texts = list(rows.texts)
    ids = list(rows.ids)
    sources = list(rows.sources)
    lengths = np.array([len(t) for t in texts])
    ok = _croppable(rows)
    language = rows.labels.argmax(1)
    groups: dict[tuple[int, str], list[int]] = {}
    for i in np.flatnonzero(ok).tolist():
        groups.setdefault((int(language[i]), sources[i]), []).append(i)
    top = max(high for _, high, _ in bands)
    report = {}
    for (lang, source), members in sorted(groups.items()):
        taken: set[int] = set()
        added = []
        for low, high, share in bands:
            inside = sum(1 for i in members if low <= lengths[i] <= high)
            need = math.ceil(share * len(members)) - inside
            if need <= 0:
                added.append(0)
                continue
            # Cut from rows beyond every band first, so one band never drains another.
            beyond = [i for i in members if lengths[i] > top and i not in taken]
            pick = rng.sample(beyond, min(need, len(beyond)))
            if len(pick) < need:
                rest = [i for i in members if high < lengths[i] <= top and i not in taken]
                pick += rng.sample(rest, min(need - len(pick), len(rest)))
            for i in pick:
                texts[i] = crop_text(rows.texts[i], low, high, rng)
                ids[i] = f"balance:{rows.ids[i]}"
                sources[i] = f"{source}+shortened"
                taken.add(i)
            added.append(len(pick))
        if any(added):
            report[f"{classes[lang]}/{source}"] = added
    return Rows(texts, rows.labels, ids, sources), report


def length_bucketed_batches(texts: list[str], batch_size: int, rng: random.Random,
                            chunk_batches: int = 50, max_batch_bytes: int = 0,
                            max_bytes: int = 0) -> list[list[int]]:
    """Index batches of similar-length texts, to cut padding.

    Indices are shuffled, cut into chunks of ``chunk_batches`` batches, sorted by UTF-8
    length inside each chunk, batched, and the batches are shuffled again. With
    ``max_batch_bytes``, a batch also stops growing once rows x longest row (in bytes,
    capped at ``max_bytes``) would exceed it, so batches of long texts are smaller.
    """
    order = list(range(len(texts)))
    rng.shuffle(order)
    batches = []
    chunk = batch_size * chunk_batches
    for start in range(0, len(order), chunk):
        sized = sorted(((len(texts[i].encode("utf-8")), i) for i in order[start:start + chunk]))
        batch: list[int] = []
        for size, i in sized:
            width = min(size, max_bytes) + 1 if max_bytes else size + 1
            if batch and (len(batch) >= batch_size
                          or (max_batch_bytes and (len(batch) + 1) * width > max_batch_bytes)):
                batches.append(batch)
                batch = []
            batch.append(i)
        if batch:
            batches.append(batch)
    rng.shuffle(batches)
    return batches


def masked_bce(logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    """Binary cross-entropy over known cells only; -1 marks a language left untrained for a row."""
    known = target >= 0
    loss = F.binary_cross_entropy_with_logits(logits, target.clamp(min=0), reduction="none")
    return (loss * known).sum() / known.sum().clamp(min=1)


def make_scheduler(optimizer, schedule: str, warmup_steps: int, total_steps: int):
    if schedule == "plateau":
        return torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", factor=0.5, patience=1)
    if schedule == "warmup_cosine":
        def factor(step):
            if step < warmup_steps:
                return (step + 1) / max(1, warmup_steps)
            progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
            return 0.5 * (1.0 + math.cos(math.pi * min(1.0, progress)))
        return torch.optim.lr_scheduler.LambdaLR(optimizer, factor)
    return None


def train(args):
    seed = int(args.seed)
    random.seed(seed)
    torch.manual_seed(seed)
    device = pick_device(args.device)
    max_epochs = int(_option(args, "max_epochs", _option(args, "epochs", 1)))
    patience = int(_option(args, "patience", 3))
    min_delta = float(_option(args, "min_delta", 0.001))
    fresh = bool(_option(args, "fresh_mixing", True))
    mix_share = float(_option(args, "mix_share", 0.30))
    crop_share = float(_option(args, "short_crop_share", 0.0))
    crop_bounds = (int(_option(args, "short_crop_min_characters", 10)),
                   int(_option(args, "short_crop_max_characters", 60)))
    length_bands = [(int(lo), int(hi), float(share))
                    for lo, hi, share in (_option(args, "length_balance_bands", None) or [])]
    schedule = str(_option(args, "schedule", "constant"))
    warmup_steps = int(_option(args, "warmup_steps", 0))
    target_fpr = float(_option(args, "target_fpr", 0.001))
    threshold_bounds = (float(_option(args, "threshold_min", 0.05)), float(_option(args, "threshold_max", 0.95)))
    default_threshold = float(_option(args, "threshold", 0.5))
    hyper = {key: getattr(args, key) for key in HYPER_KEYS if getattr(args, key, None) is not None}

    data_dir = Path(args.data)
    manifest, classes, splits = load_prepared(data_dir)
    builder = manifest.get("builder", {})
    bounds = (int(builder.get("minimum_sentence_characters", 20)),
              int(builder.get("maximum_sentence_characters", 180)),
              int(builder.get("maximum_sentence_utf8_bytes", 80)))
    shares = {int(k): float(v) for k, v in
              builder.get("language_count_shares", {"2": .5, "3": .3, "4": .15, "5": .05}).items()}

    train_all = splits["train"]
    train_mono = limit_per_language(
        train_all.take(np.flatnonzero(train_all.language_counts <= 1)),
        int(_option(args, "max_train_per_language", 0)), float(_option(args, "train_fraction", 1.0)), seed)
    # "Monolingual" here means at most one language: name-only rows (none present) train too.
    fixed_train_mixes = train_all.take(np.flatnonzero(train_all.language_counts > 1))
    del train_all
    valid = splits.pop("validation")
    splits.clear()
    if not len(train_mono) or not len(valid):
        raise ValueError("train and validation splits must both be non-empty")
    pools: dict[str, list[dict]] = {language: [] for language in classes}
    for text, row_id, row_labels, source in zip(train_mono.texts, train_mono.ids, train_mono.labels,
                                                train_mono.sources):
        # Only clean single-language rows are mixed: no ignored cells, no augmented copies.
        if ((row_labels == 1).sum() == 1 and not (row_labels < 0).any()
                and source not in AUGMENTED_SOURCES and is_mixable(text, *bounds)):
            pools[classes[int(row_labels.argmax())]].append({"text": text, "id": row_id})
    # Out-of-scope rows: at most other_rows_per_epoch of them per epoch, drawn afresh each time,
    # so a large "other" set keeps its share of the epoch while every row is still used.
    other_cap = int(_option(args, "other_rows_per_epoch", 0))
    is_other = (train_mono.labels[:, classes.index(OTHER)] == 1) if OTHER in classes else np.zeros(len(train_mono), bool)
    other_rows = train_mono.take(np.flatnonzero(is_other))
    base_rows = train_mono.take(np.flatnonzero(~is_other))
    other_per_epoch = min(len(other_rows), other_cap) if other_cap > 0 else len(other_rows)
    mono_per_epoch = len(base_rows) + other_per_epoch
    mixes_per_epoch = round(mono_per_epoch * mix_share / (1.0 - mix_share)) if mix_share > 0 else 0
    counts = per_anchor_counts(max(1, round(mixes_per_epoch / len(classes))), shares) if mixes_per_epoch else {}

    valid_texts, valid_labels, valid_lengths, valid_sources = valid.texts, valid.labels, valid.lengths, valid.sources
    model = build_model(args.route, hyper, len(classes)).to(device)
    # bf16 mixed precision (CUDA only): the forward pass and loss run under bfloat16 autocast,
    # weights, optimiser and saved checkpoint stay FP32; validation scoring stays FP32.
    precision = str(_option(args, "mixed_precision", "") or "")
    if precision not in ("", "bf16"):
        raise ValueError(f"mixed_precision must be empty or bf16, not {precision!r}")
    use_bf16 = precision == "bf16" and device.type == "cuda" and torch.cuda.is_bf16_supported()
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(args.learning_rate))
    batch_size = int(args.batch_size)
    max_batch_bytes = int(_option(args, "max_batch_bytes", 0))
    steps_per_epoch = math.ceil((mono_per_epoch * (1 + crop_share)
                                 + (mixes_per_epoch if fresh else len(fixed_train_mixes))) / batch_size)
    scheduler = make_scheduler(optimizer, schedule, warmup_steps, max_epochs * steps_per_epoch)

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    evaluation_cfg = getattr(args, "evaluation_cfg", None) or {}
    history, best, best_epoch, waited, stop_reason = [], -1.0, None, 0, "max_epochs"
    shortened_first_epoch: dict = {}
    best_report, best_thresholds = None, None
    for epoch in range(1, max_epochs + 1):
        started = time.perf_counter()
        if fresh and counts:
            epoch_mixes = Rows.from_dicts(
                make_mixtures(pools, classes, counts, random.Random(seed * 1000 + epoch),
                              split="train", seed_tag=f"{seed}:{epoch}"), len(classes))
        else:
            epoch_mixes = fixed_train_mixes
        if other_per_epoch < len(other_rows):
            pick = random.Random(seed * 1000 + epoch + 700).sample(range(len(other_rows)), other_per_epoch)
            epoch_mono = Rows.concat(base_rows, other_rows.take(sorted(pick)))
        else:
            epoch_mono = train_mono
        epoch_mono, shortened = balance_source_lengths(
            epoch_mono, length_bands, random.Random(seed * 1000 + epoch + 900), classes)
        if epoch == 1:
            shortened_first_epoch = shortened
        epoch_crops = short_crops(epoch_mono, crop_share, *crop_bounds, random.Random(seed * 1000 + epoch + 500))
        epoch_rows = Rows.concat(epoch_mono, epoch_mixes, epoch_crops)
        model.train()
        loss_sum, batches = 0.0, 0
        for batch in length_bucketed_batches(epoch_rows.texts, batch_size, random.Random(seed + epoch),
                                             max_batch_bytes=max_batch_bytes,
                                             max_bytes=int(hyper.get("max_bytes", 0))):
            inputs = encode([epoch_rows.texts[i] for i in batch], args.route, hyper, device)
            target = torch.from_numpy(epoch_rows.labels[batch].astype(np.float32)).to(device)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=use_bf16):
                logits = forward(model, inputs)
            loss = masked_bce(logits.float(), target)
            loss.backward()
            optimizer.step()
            if schedule == "warmup_cosine":
                scheduler.step()
            loss_sum += loss.item()
            batches += 1

        release_cache(device)
        scores = predict_scores(model, valid_texts, args.route, hyper, device,
                                int(_option(args, "eval_batch_size", 512)))
        clipped = np.clip(scores, 1e-7, 1 - 1e-7)
        known = valid_labels >= 0
        cell_loss = -(valid_labels * np.log(clipped) + (1 - valid_labels) * np.log(1 - clipped))
        valid_loss = float(cell_loss[known].mean())
        thresholds = tune_thresholds(scores, valid_labels, target_fpr, *threshold_bounds)
        score = macro_f1(scores, valid_labels, thresholds)
        if schedule == "plateau":
            scheduler.step(score)
        row = {"epoch": epoch, "train_rows": len(epoch_rows), "train_mixes": len(epoch_mixes),
               "train_short_crops": len(epoch_crops),
               "train_shortened_rows": sum(sum(v) for v in shortened.values()), "train_other_rows": other_per_epoch,
               "train_loss": loss_sum / max(1, batches), "validation_loss": valid_loss,
               "validation_macro_f1": score,
               "validation_macro_f1_default_threshold": macro_f1(scores, valid_labels, default_threshold),
               "learning_rate": optimizer.param_groups[0]["lr"],
               "epoch_seconds": time.perf_counter() - started}
        history.append(row)
        print(json.dumps(row), flush=True)
        checkpoint = {"route": args.route, "classes": classes, "hyper": hyper,
                      "thresholds": thresholds.tolist(), "epoch": epoch,
                      "validation_macro_f1": score,
                      "target_type": "multi_label_language_presence",
                      "model_state": model.state_dict(),
                      "config": {k: v for k, v in vars(args).items() if k != "evaluation_cfg"}}
        # Every epoch is kept (a few MB each) so epochs can be compared after the run.
        torch.save(checkpoint, output / f"epoch-{epoch:02d}.pt")
        if score > best + min_delta:
            best, best_epoch, waited, best_thresholds = score, epoch, 0, thresholds
            best_report = report(scores, valid_labels, thresholds, classes, valid_lengths,
                                 valid_sources, evaluation_cfg)
            torch.save(checkpoint, output / "best.pt")
        else:
            waited += 1
            if waited >= patience:
                stop_reason = f"no validation macro-F1 gain >= {min_delta} for {patience} epochs"
                break

    result = {
        "route": args.route, "classes": classes,
        "target_type": "multi_label_language_presence_independent_sigmoid",
        "device": str(device), "parameter_count": parameter_count(model),
        "parameter_bytes_fp32": parameter_count(model) * 4,
        "train_single_language_rows": len(train_mono), "train_mixes_per_epoch": len(epoch_mixes),
        "fresh_mixes_each_epoch": fresh, "short_crops_per_epoch_share": crop_share,
        "other_rows_per_epoch": other_per_epoch, "other_rows_available": len(other_rows),
        "short_crop_characters": list(crop_bounds),
        "length_balance_bands": [list(b) for b in length_bands],
        "mixed_precision": "bf16" if use_bf16 else "fp32",
        "length_balance_first_epoch": shortened_first_epoch, "best_epoch": best_epoch,
        "best_validation_macro_f1": best, "stop_reason": stop_reason,
        "thresholds": dict(zip(classes, map(float, best_thresholds))),
        "validation_at_best_epoch": best_report, "history": history,
    }
    (output / "training-report.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def args_from_config(cli: argparse.Namespace) -> argparse.Namespace:
    config = load_config(cli.config)
    training = config["training"]
    route = training["routes"][cli.route]
    args = argparse.Namespace(**vars(cli))
    defaults = {
        "max_epochs": route["max_epochs"], "batch_size": route["batch_size"],
        "learning_rate": route["learning_rate"], "schedule": route["schedule"],
        "warmup_steps": route.get("warmup_steps", 0), "max_bytes": training["max_bytes"],
        "seed": training["seed"], "device": training["device"],
        "threshold": training["prediction_threshold"],
        "patience": training["stopping"]["patience"], "min_delta": training["stopping"]["min_delta"],
        "fresh_mixing": training["mixing"]["fresh_each_epoch"], "mix_share": training["mixing"]["epoch_share"],
        "target_fpr": training["thresholds"]["target_false_positive_rate"],
        "threshold_min": training["thresholds"]["minimum"], "threshold_max": training["thresholds"]["maximum"],
        "max_train_per_language": training["max_train_sentences_per_language"],
        "max_batch_bytes": route.get("max_batch_bytes", 0),
        "mixed_precision": route.get("mixed_precision", ""),
        "other_rows_per_epoch": training.get("out_of_scope", {}).get("max_rows_per_epoch", 0),
        "length_balance_bands": training.get("length_balance", {}).get("bands", []),
    }
    crops = training.get("short_crops", {})
    if cli.route in crops.get("routes", []):
        defaults.update({"short_crop_share": crops["epoch_share"],
                         "short_crop_min_characters": crops["min_characters"],
                         "short_crop_max_characters": crops["max_characters"]})
    for key, value in defaults.items():
        if getattr(args, key, None) is None:
            setattr(args, key, value)
    for key in HYPER_KEYS:
        if key in route and getattr(args, key, None) is None:
            setattr(args, key, route[key])
    args.evaluation_cfg = config["evaluation"]
    return args


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", choices=("a1", "a2", "b", "b1", "b2"), required=True)
    parser.add_argument("--data", required=True, help="Directory with the five prepared Parquet files")
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", help="TOML profile; defaults to config/langid32.toml")
    parser.add_argument("--max-epochs", type=int)
    parser.add_argument("--batch-size", type=int)
    parser.add_argument("--learning-rate", type=float)
    parser.add_argument("--max-train-per-language", type=int)
    parser.add_argument("--max-batch-bytes", type=int,
                        help="Cap rows x longest row (bytes) per batch; 0 = no cap")
    parser.add_argument("--train-fraction", type=float, default=1.0,
                        help="Share of training sentences per language (learning curves)")
    parser.add_argument("--short-crop-share", type=float,
                        help="Short excerpts per epoch, as a share of training sentences (0 = none)")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--device", help="cpu, cuda, mps or auto")
    size = parser.add_argument_group("model size overrides (route B)")
    size.add_argument("--layers", type=int)
    size.add_argument("--dimension", type=int)
    size.add_argument("--heads", type=int)
    size.add_argument("--feedforward-dimension", type=int)
    size.add_argument("--dropout", type=float)
    train(args_from_config(parser.parse_args()))


if __name__ == "__main__":
    main()
