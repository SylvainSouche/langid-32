#!/usr/bin/env python3
"""Score a trained checkpoint on the frozen test split and check the acceptance targets.

Thresholds come from the checkpoint (tuned on validation); the test split is only read here.
Writes <output>.json (full report) and <output>.md (summary table).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from langid32.evaluation import accepted, check_targets, report
from langid32.baselines import load_identifier
from langid32.settings import load_config
from langid32.train import load_prepared


def evaluate(checkpoint: Path, data: Path, config_path: str | None, split: str) -> dict:
    config = load_config(config_path)
    evaluation_cfg = config["evaluation"]
    _, classes, splits = load_prepared(data)
    model = load_identifier(checkpoint, classes)
    if classes != model.classes:
        raise ValueError("Checkpoint language order differs from the prepared dataset")
    rows = splits[split]
    texts, labels, lengths, sources = rows.texts, rows.labels, rows.lengths, rows.sources
    import time
    started = time.perf_counter()
    scores = model.scores(texts)
    seconds = time.perf_counter() - started
    result = {"scoring_seconds": seconds, "texts_per_second": len(texts) / seconds if seconds else None,"checkpoint": str(checkpoint), "route": model.route, "best_epoch": model.epoch,
              "thresholds_source": getattr(model, "thresholds_source", "checkpoint"),
              "split": split,
              "full": report(scores, labels, model.thresholds, classes, lengths, sources, evaluation_cfg)}
    mono = rows.take(np.flatnonzero(rows.language_counts == 1))
    for limit in evaluation_cfg.get("truncations", []):
        keep = np.flatnonzero(mono.lengths > limit)
        t_texts = [mono.texts[i][:limit] for i in keep]
        t_labels, t_sources = mono.labels[keep], [mono.sources[i] for i in keep]
        t_lengths = np.full(len(keep), limit)
        t_scores = model.scores(t_texts)
        full = report(t_scores, t_labels, model.thresholds, classes, t_lengths, t_sources, evaluation_cfg)
        result[f"first_{limit}_characters"] = {
            "rows": full["rows"], "single_language_exact_match": full["single_language_exact_match"],
            "detection_rate": float(np.mean([
                (t_scores[i] >= model.thresholds)[np.flatnonzero(t_labels[i])].all()
                for i in range(len(t_texts))])) if t_texts else None,
        }
    result["checks"] = check_targets(result["full"], evaluation_cfg["targets"])
    result["accepted"] = accepted(result["checks"])
    return result


def markdown(result: dict) -> str:
    full = result["full"]
    lines = [f"# Test evaluation — {result['route'].upper()}"
             + (f" (epoch {result['best_epoch']})" if result["best_epoch"] is not None else ""), "",
             f"**Accepted: {'yes' if result['accepted'] else 'no'}**", "",
             "| Criterion | Value | Target |", "|---|---:|---|"]
    summary = [
        ("Minimum detection rate (≥ 50 chars)", full["minimum_detection_rate"], "≥ 0.99 each"),
        ("Maximum false positive rate", full["maximum_false_positive_rate"], "≤ 0.001 each"),
        ("Single-language exact match", full["single_language_exact_match"], "≥ 0.98"),
        ("Macro-F1", full["macro_f1"], "—"),
        ("Calibration error", full["expected_calibration_error"], "reported"),
    ]
    for cardinality, item in full["mixes"].items():
        summary.append((f"{cardinality}-language mixes: languages detected", item["language_recall"],
                        "≥ 0.95" if cardinality == "2" else "≥ 0.90"))
    for limit in (20, 50):
        item = result.get(f"first_{limit}_characters")
        if item:
            summary.append((f"First {limit} characters: exact match", item["single_language_exact_match"], "reported"))
    for name, value, target in summary:
        lines.append(f"| {name} | {value:.4f} | {target} |" if value is not None else f"| {name} | — | {target} |")
    failed = [c for c in result["checks"] if c["blocking"] and not c["passed"]]
    if failed:
        lines += ["", "## Failed blocking criteria", ""]
        lines += [f"- {c['criterion']}: {c['value'] if c['value'] is None else round(c['value'], 4)} "
                  f"(target {c['target']})" for c in failed]
    lines += ["", "## Close-language pairs", "", "| Pair | Pair accuracy |", "|---|---:|"]
    for pair, item in full["confusion_pairs"].items():
        value = item["pair_accuracy"]
        lines.append(f"| {pair} | {value:.4f} |" if value is not None else f"| {pair} | — |")
    lines += ["", "## By source", "", "| Source | Rows | Exact match |", "|---|---:|---:|"]
    for source, item in full["by_source"].items():
        lines.append(f"| {source} | {item['rows']} | {item['exact_match']:.4f} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True,
                        help="Checkpoint path, or baseline:<name>[:top1] (langid32.baselines)")
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Output path without extension")
    parser.add_argument("--config")
    parser.add_argument("--split", default="test", choices=("validation", "test"))
    args = parser.parse_args()
    result = evaluate(args.checkpoint, args.data, args.config, args.split)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.output.with_suffix(".md").write_text(markdown(result), encoding="utf-8")
    print(markdown(result))


if __name__ == "__main__":
    main()
