"""Validation cluster-member F1 and macro-F1 of a checkpoint, computed as training does.

Same steps as train.validate(): scores on the prepared validation split, the fixed decision rule,
then clusters.member_f1.
Used to measure a model before a branch is added (its "epoch 0") on the same footing.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from langid32.training import clusters as clustering
from langid32.common.metrics import macro_f1
from langid32.training.inference import LanguageIdentifier
from langid32.common.prepared import load_prepared


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", action="append", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--device", default=None)
    args = parser.parse_args()

    _, classes, splits = load_prepared(Path(args.data))
    valid = splits["validation"]
    results = {}
    for path in args.checkpoint:
        model = LanguageIdentifier(path, args.device)
        if model.classes != classes:
            raise ValueError(f"{path}: classes differ from the data")
        clusters = model.clusters
        if not clusters:
            raise ValueError(f"{path}: no clusters")
        other_col = classes.index("other") if "other" in classes else -1
        presence = clustering.presence_labels(valid.labels, valid.sources, clusters, other_col)
        named = model.decide(model.scores(valid.texts))
        results[path] = {
            "epoch": model.epoch,
            "validation_cluster_f1": clustering.member_f1(named, valid.labels, presence, clusters),
            "validation_macro_f1": macro_f1(named, valid.labels),
        }
        print(json.dumps({path: results[path]}), flush=True)
        Path(args.output).write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
