#!/usr/bin/env python3
"""Re-tune a cluster checkpoint's thresholds on validation with a lean allowance; no retraining.

Writes a copy of the checkpoint whose cluster cut-offs, lean cut-offs and thresholds follow
train.tune_validation (for example hr reported when hr|bs|sr is present and the hr lean calls
at most 5% of Bosnian/Serbian validation texts hr). The input checkpoint is left unchanged.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from langid32.training import clusters as clustering
from langid32.training.inference import LanguageIdentifier, predict_outputs
from langid32.common.prepared import load_prepared
from langid32.training.train import tune_validation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--data", required=True, help="prepared data the checkpoint was trained on")
    parser.add_argument("--output", required=True, help="new checkpoint path")
    parser.add_argument("--allowance", type=float, default=0.05)
    args = parser.parse_args()

    checkpoint = torch.load(Path(args.checkpoint), map_location="cpu", weights_only=False)
    model = LanguageIdentifier(args.checkpoint)
    if not model.clusters:
        raise SystemExit("the checkpoint has no clusters")
    _, classes, splits = load_prepared(Path(args.data))
    if classes != model.classes:
        raise SystemExit("the data's language order differs from the checkpoint")
    valid = splits["validation"]
    other = classes.index("other") if "other" in classes else -1
    presence = clustering.presence_labels(valid.labels, valid.sources, model.clusters, other)
    raw = predict_outputs(model.model, valid.texts, model.route, model.hyper, model.device)
    config = checkpoint.get("config") or {}
    bounds = (float(config.get("threshold_min", 0.05)), float(config.get("threshold_max", 0.95)))
    _, thresholds, cluster_thresholds, cuts = tune_validation(
        raw, model.hyper, valid.labels, valid.sources, presence, float(config.get("target_fpr", 0.001)),
        bounds, args.allowance)
    changes = {classes[i]: [round(float(a), 4), round(float(b), 4)]
               for i, (a, b) in enumerate(zip(checkpoint["thresholds"], thresholds)) if abs(a - b) > 1e-6}
    checkpoint.update({"thresholds": thresholds.tolist(), "cluster_thresholds": cluster_thresholds,
                       "lean_cutoffs": cuts})
    checkpoint["hyper"]["lean_allowance"] = args.allowance
    torch.save(checkpoint, Path(args.output))
    print(json.dumps({"output": args.output, "cluster_thresholds": cluster_thresholds,
                      "lean_cutoffs": {classes[int(k)]: v for k, v in cuts.items()},
                      "threshold_changes_old_new": changes}, indent=1))


if __name__ == "__main__":
    main()
