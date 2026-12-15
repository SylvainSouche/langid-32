#!/usr/bin/env python3
"""Tune per-language thresholds for the baseline tools on our validation split.

Same rule as our models (lowest threshold with validation false positive rate within the
target, clipped to the configured bounds). Saved to runs/baselines/<name>.json and used by
the "tuned" mode of langid32.common.baselines.BaselineIdentifier.

    .venv/bin/python evaluation/tune_baseline_thresholds.py [--baselines glotlid-v4 lingua ...]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.baselines import BASELINES, THRESHOLDS, BaselineIdentifier  # noqa: E402
from langid32.common.metrics import macro_f1, tune_thresholds  # noqa: E402
from langid32.common.settings import load_config  # noqa: E402
from langid32.common.prepared import load_prepared  # noqa: E402


CONFIDENCE_GRID = [0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
MARGIN_GRID = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=Path("runs/training-data"))
    parser.add_argument("--baselines", nargs="+", default=list(BASELINES))
    parser.add_argument("--config")
    parser.add_argument("--confident", action="store_true",
                        help="also choose the confident mode's cut-offs (confidence, margin) on validation")
    args = parser.parse_args()
    bounds = load_config(args.config)["training"]["thresholds"]
    _, classes, splits = load_prepared(args.data)
    valid = splits["validation"]
    del splits
    THRESHOLDS.mkdir(parents=True, exist_ok=True)
    for name in args.baselines:
        started = time.perf_counter()
        model = BaselineIdentifier(name, classes, "tuned")
        scores = model.scores(valid.texts)
        thresholds = tune_thresholds(scores, valid.labels, float(bounds["target_false_positive_rate"]),
                                     float(bounds["minimum"]), float(bounds["maximum"]))
        result = {"baseline": name, "about": BASELINES[name]["about"], "classes": classes,
                  "thresholds": thresholds.tolist(),
                  "target_false_positive_rate": bounds["target_false_positive_rate"],
                  "validation_rows": len(valid), "validation_macro_f1": macro_f1(scores, valid.labels, thresholds),
                  "validation_macro_f1_top1": macro_f1(BaselineIdentifier(name, classes, "top1").scores(valid.texts),
                                                       valid.labels, 0.5),
                  "seconds": round(time.perf_counter() - started, 1)}
        (THRESHOLDS / f"{name}.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print(f"{name}: validation macro-F1 tuned {result['validation_macro_f1']:.4f}, "
              f"top-1 {result['validation_macro_f1_top1']:.4f} ({result['seconds']} s)", flush=True)
        if args.confident:
            reader = BaselineIdentifier(name, classes, "top1")
            top = reader.top_two(valid.texts)
            grid = [(macro_f1(reader.confident_scores(top, c, m), valid.labels, 0.5), c, m)
                    for c in CONFIDENCE_GRID for m in MARGIN_GRID]
            score, confidence, margin = max(grid, key=lambda g: (g[0], -g[1], -g[2]))
            plain = next(g[0] for g in grid if g[1] == 0.0 and g[2] == 0.0)
            (THRESHOLDS / f"{name}.confident.json").write_text(json.dumps(
                {"baseline": name, "classes": classes, "confidence": confidence, "margin": margin,
                 "validation_macro_f1": score, "validation_macro_f1_top1_candidates": plain,
                 "rule": "best candidate counted only if probability >= confidence and ahead of the "
                         "second-best by >= margin; cut-offs chosen on validation for the best macro-F1",
                 "grid": [{"confidence": c, "margin": m, "macro_f1": f} for f, c, m in grid]}, indent=1) + "\n",
                encoding="utf-8")
            print(f"{name}: confident mode, confidence {confidence}, margin {margin}: validation macro-F1 "
                  f"{score:.4f} (no cut-off: {plain:.4f})", flush=True)


if __name__ == "__main__":
    main()
