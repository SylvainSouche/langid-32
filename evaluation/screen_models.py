#!/usr/bin/env python3
"""Fast screening of every saved checkpoint against the acceptance criteria.

Scores a fixed, seeded sample of the VALIDATION split (the test split stays untouched for the
final evaluation) with each checkpoint's own thresholds, runs the acceptance checks and condenses
them into one readiness score (0-100, 100 = every blocking criterion met; see
langid32.common.metrics.readiness). Results are cached by checkpoint path and modification time, so a
rerun only scores new or changed checkpoints.

    .venv/bin/python evaluation/screen_models.py [--runs runs] [--per-language 400]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.metrics import accepted, check_targets, readiness, report  # noqa: E402
from langid32.training.inference import LanguageIdentifier  # noqa: E402
from langid32.common.settings import load_config  # noqa: E402
from langid32.common.prepared import Rows, load_prepared  # noqa: E402

CHECKPOINT = re.compile(r"^(best|epoch-\d+)\.pt$")
GROUP_LABELS = {"detection": "Detect", "false_positives": "FPR", "exact_match": "Exact",
                "mix2_recall": "Mix2", "mix2_exact_set": "Mix2 set", "mix3to5_recall": "Mix3-5",
                "nb_nn": "nb/nn"}


def sample(rows: Rows, per_language: int, per_mix: int, seed: int) -> Rows:
    rng = np.random.default_rng(seed)
    counts = rows.language_counts
    keep = []
    sources = np.asarray(rows.sources, dtype=object)
    augmented = np.isin(sources, ("names_only", "names_injected", "diacritics_stripped"))
    mono = np.flatnonzero((counts == 1) & ~augmented)
    owner = rows.labels[mono].argmax(1)
    for language in range(rows.labels.shape[1]):
        pool = mono[owner == language]
        keep.append(rng.choice(pool, min(per_language, len(pool)), replace=False))
    # Augmented rows (name-only fragments, names inserted, accents removed): their own samples.
    for source in ("names_only", "names_injected", "diacritics_stripped"):
        pool = np.flatnonzero(sources == source)
        keep.append(rng.choice(pool, min(per_language, len(pool)), replace=False))
    for k in (2, 3, 4, 5):
        pool = np.flatnonzero(counts == k)
        keep.append(rng.choice(pool, min(per_mix, len(pool)), replace=False))
    return rows.take(np.sort(np.concatenate(keep)))


def checkpoints(runs: Path) -> list[Path]:
    found = [p for p in runs.rglob("*.pt") if CHECKPOINT.match(p.name)]
    return sorted(found, key=lambda p: (str(p.parent), p.name != "best.pt", p.name))


def screen(path: Path, rows: Rows, classes: list[str], evaluation_cfg: dict, device: str) -> dict:
    started = time.perf_counter()
    model = LanguageIdentifier(path, device=device)
    if model.classes != classes:
        raise ValueError("language order differs from the prepared data")
    scores = model.scores(rows.texts)
    full = report(scores, rows.labels, model.thresholds, classes, rows.lengths, rows.sources, evaluation_cfg)
    checks = check_targets(full, evaluation_cfg["targets"])
    per = full["per_language"]
    worst_detection = min((v["detection_rate"], k) for k, v in per.items() if v["detection_rate"] is not None)
    worst_fpr = max((v["false_positive_rate"], k) for k, v in per.items())
    short = [v["short_text_detection_rate"] for v in per.values() if v["short_text_detection_rate"] is not None]
    return {
        "route": model.route, "epoch": model.epoch, "accepted": accepted(checks),
        "readiness": readiness(checks),
        "blocking_passed": sum(c["passed"] for c in checks if c["blocking"]),
        "blocking_total": sum(c["blocking"] for c in checks),
        "macro_f1": full["macro_f1"], "exact_match": full["single_language_exact_match"],
        "worst_detection": worst_detection, "worst_false_positive_rate": worst_fpr,
        "mix_recall": {k: v["language_recall"] for k, v in full["mixes"].items()},
        "mix2_exact_set": full["mixes"].get("2", {}).get("exact_set"),
        "nb_nn": full["confusion_pairs"].get("nb/nn", {}).get("pair_accuracy"),
        "short_text_detection_mean": float(np.mean(short)) if short else None,
        "seconds": time.perf_counter() - started,
    }


def pct(value, digits=1):
    return "—" if value is None else f"{100 * value:.{digits}f}"


def markdown(results: dict, runs: Path, rows: int) -> str:
    lines = ["# Checkpoint screening", "",
             f"Validation sample: {rows:,} rows (seeded), thresholds from each checkpoint. "
             "Readiness 100 = every blocking acceptance criterion met; each group below is 0–100.", "",
             "| Checkpoint | Epoch | Readiness | Passed | " + " | ".join(GROUP_LABELS.values())
             + " | Macro-F1 | Exact % | Worst detect % | Worst FPR % | Mix 2/3/4/5 % | Short % | s |",
             "|---|---:|---:|---:|" + "---:|" * len(GROUP_LABELS) + "---:|---:|---:|---:|---|---:|---:|"]
    for key, r in results.items():
        groups = r["readiness"]["groups"]
        mixes = "/".join(pct(r["mix_recall"].get(k), 0) for k in ("2", "3", "4", "5"))
        lines.append(
            f"| {key} | {r['epoch']} | **{r['readiness']['score']:.1f}** | {r['blocking_passed']}/{r['blocking_total']} | "
            + " | ".join(f"{groups[g]:.0f}" for g in GROUP_LABELS)
            + f" | {r['macro_f1']:.4f} | {pct(r['exact_match'])} | {pct(r['worst_detection'][0])} ({r['worst_detection'][1]})"
            f" | {pct(r['worst_false_positive_rate'][0], 2)} ({r['worst_false_positive_rate'][1]}) | {mixes}"
            f" | {pct(r['short_text_detection_mean'], 0)} | {r['seconds']:.0f} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=Path("runs"))
    parser.add_argument("--data", type=Path, default=Path("runs/training-data"))
    parser.add_argument("--config")
    parser.add_argument("--per-language", type=int, default=400, help="Single-language rows per language")
    parser.add_argument("--per-mix", type=int, default=1000, help="Rows per mix size (2-5 languages)")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--output", type=Path, default=Path("runs/screening"), help="Path without extension")
    parser.add_argument("--rescore", action="store_true", help="Ignore cached results")
    args = parser.parse_args()

    evaluation_cfg = load_config(args.config)["evaluation"]
    _, classes, splits = load_prepared(args.data)
    rows = sample(splits["validation"], args.per_language, args.per_mix, args.seed)
    del splits
    settings = {"per_language": args.per_language, "per_mix": args.per_mix, "seed": args.seed}
    cache_path = args.output.with_suffix(".json")
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.is_file() and not args.rescore else {}
    if cache.get("settings") != settings:
        cache = {"settings": settings, "results": {}}
    results = {}
    for path in checkpoints(args.runs):
        key = str(path.relative_to(args.runs).with_suffix(""))
        stamp = path.stat().st_mtime
        cached = cache["results"].get(key)
        if cached and cached.get("mtime") == stamp:
            results[key] = cached
            continue
        try:
            results[key] = screen(path, rows, classes, evaluation_cfg, args.device) | {"mtime": stamp}
        except Exception as error:  # a checkpoint being rewritten by training, or an old format
            print(f"skip {key}: {type(error).__name__}: {error}", file=sys.stderr)
            continue
        r = results[key]
        print(f"{key}: readiness {r['readiness']['score']:.1f}, macro-F1 {r['macro_f1']:.4f} ({r['seconds']:.0f} s)",
              flush=True)
        cache["results"] = results | {k: v for k, v in cache["results"].items() if k not in results}
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache, indent=1) + "\n", encoding="utf-8")
    cache["results"] = results
    cache_path.write_text(json.dumps(cache, indent=1) + "\n", encoding="utf-8")
    text = markdown(results, args.runs, len(rows))
    args.output.with_suffix(".md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
