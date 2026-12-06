#!/usr/bin/env python3
"""Tune per-language thresholds for the baseline tools on our validation split.

Same rule as our models (lowest threshold with validation false positive rate within the
target, clipped to the configured bounds). Saved to runs/baselines/<name>.json and used by
the "tuned" mode of langid32.baselines.BaselineIdentifier.

    .venv/bin/python scripts/tune_baseline_thresholds.py [--baselines glotlid-v4 lingua ...]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.baselines import BASELINES, THRESHOLDS, BaselineIdentifier  # noqa: E402
from langid32.evaluation import macro_f1, tune_thresholds  # noqa: E402
from langid32.settings import load_config  # noqa: E402
from langid32.train import load_prepared  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=Path("runs/training-data"))
    parser.add_argument("--baselines", nargs="+", default=list(BASELINES))
    parser.add_argument("--config")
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


if __name__ == "__main__":
    main()
