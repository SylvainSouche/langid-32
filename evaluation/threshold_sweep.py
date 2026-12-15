#!/usr/bin/env python3
"""How the false-positive budget trades against detection, for one trained checkpoint.

For each budget, thresholds are re-tuned on the validation split only, then the test split
is scored with them. Shows what the acceptance targets would look like under each budget.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from langid32.common.metrics import report, tune_thresholds
from langid32.training.inference import LanguageIdentifier
from langid32.common.settings import load_config
from langid32.common.prepared import load_prepared


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--budgets", type=float, nargs="+", default=[0.001, 0.002, 0.005, 0.01])
    parser.add_argument("--output", type=Path, required=True, help="JSON output path")
    parser.add_argument("--config")
    args = parser.parse_args()

    config = load_config(args.config)
    bounds = config["training"]["thresholds"]
    model = LanguageIdentifier(args.checkpoint)
    _, classes, splits = load_prepared(args.data)
    valid, test = splits["validation"], splits["test"]
    valid_scores, test_scores = model.scores(valid.texts), model.scores(test.texts)
    rows = []
    for budget in args.budgets:
        thresholds = tune_thresholds(valid_scores, valid.labels, budget, bounds["minimum"], bounds["maximum"])
        full = report(test_scores, test.labels, thresholds, classes, test.lengths, test.sources,
                      config["evaluation"])
        per = full["per_language"]
        rows.append({
            "validation_fpr_budget": budget,
            "test_macro_f1": full["macro_f1"],
            "test_single_language_exact_match": full["single_language_exact_match"],
            "test_min_detection_rate": full["minimum_detection_rate"],
            "test_max_false_positive_rate": full["maximum_false_positive_rate"],
            "test_mean_false_positive_rate": float(np.mean([v["false_positive_rate"] for v in per.values()])),
            "detection_rate": {k: per[k]["detection_rate"] for k in ("en", "da", "nb", "nn", "cs", "sk")},
            "mix_language_recall": {k: v["language_recall"] for k, v in full["mixes"].items()},
            "nb_nn_pair_accuracy": full["confusion_pairs"]["nb/nn"]["pair_accuracy"],
        })
        print(json.dumps(rows[-1]), flush=True)
    args.output.write_text(json.dumps({"route": model.route, "sweep": rows}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
