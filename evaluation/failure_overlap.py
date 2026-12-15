#!/usr/bin/env python3
"""Which test sentences each system gets wrong: ours, the tools, or everyone.

For every single-language test sentence (in-scope languages and "other"; augmented copies
and mixes left out), records whether each system gives exactly the right answer: the
labelled language detected and nothing else (for "other" rows: "other" detected and no
in-scope language). Columns ignored by the label (-1) do not count. Writes one row per
sentence (Parquet, local only: it holds sentence text) and a JSON summary of the overlap
between our models and the tools.

    LANGID32_DEVICE=cpu python evaluation/failure_overlap.py --data runs/r2/training-data \
        --models runs/r2/a1/best.pt runs/r2/a2/best.pt runs/r2/b/best.pt \
        --tools glotlid-v4 openlid-v3 openlid-v2 nllb-lid218 fasttext-lid176 cld2 langid-py lingua \
        --output runs/r2/failures
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from langid32.evaluation.identifiers import load_identifier
from langid32.common.prepared import load_prepared
from langid32.training.training_data import AUGMENTED_SOURCES

OTHER = "other"


def predictions(spec: str, classes: list[str], texts: list[str]) -> np.ndarray:
    model = load_identifier(spec, classes)
    if list(model.classes) != classes:
        raise ValueError(f"{spec}: class order differs from the data")
    scores = model.scores(texts)
    return scores >= np.asarray(model.thresholds, dtype=np.float32)[None, :]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--tools", nargs="+", required=True)
    parser.add_argument("--split", default="test")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    _, classes, splits = load_prepared(args.data)
    rows = splits[args.split]
    single = (rows.labels == 1).sum(1) == 1
    keep = np.flatnonzero(single & np.array([s not in AUGMENTED_SOURCES for s in rows.sources]))
    rows = rows.take(keep)
    labels = rows.labels
    gold = labels.argmax(1)
    known = labels >= 0
    other = classes.index(OTHER) if OTHER in classes else None
    in_scope = np.array([c != OTHER for c in classes])

    systems = {Path(m).parent.name.upper(): m for m in args.models}
    systems.update({t: f"baseline:{t}" for t in args.tools})
    correct, predicted_sets = {}, {}
    for name, spec in systems.items():
        predicted = predictions(spec, classes, rows.texts) & known
        hit = predicted[np.arange(len(gold)), gold]
        extra = predicted.copy()
        extra[np.arange(len(gold)), gold] = False
        if other is not None:   # an "other" row may not name any in-scope language
            extra[:, ~in_scope] &= (gold != other)[:, None]
        correct[name] = hit & ~extra.any(1)
        predicted_sets[name] = [",".join(classes[j] for j in np.flatnonzero(p)) for p in predicted]
        print(f"{name}: exact {correct[name].mean():.4f}", flush=True)

    ours = [n for n in systems if not systems[n].startswith("baseline:")]
    tools = [n for n in systems if systems[n].startswith("baseline:")]
    ours_ok = np.sum([correct[n] for n in ours], 0)
    tools_ok = np.sum([correct[n] for n in tools], 0)
    category = np.where(
        (ours_ok == 0) & (tools_ok == 0), "all_fail",
        np.where((ours_ok == 0) & (tools_ok >= len(tools) / 2), "only_ours_fail",
                 np.where((ours_ok == len(ours)) & (tools_ok <= len(tools) / 2), "only_tools_fail",
                          np.where(ours_ok == len(ours), "ours_all_ok", "mixed"))))
    language = np.array([classes[g] for g in gold])
    lengths = rows.lengths

    args.output.mkdir(parents=True, exist_ok=True)
    table = {"id": rows.ids, "language": language.tolist(), "source": rows.sources, "text": rows.texts,
             "characters": lengths.tolist(), "category": category.tolist(),
             "ours_correct": ours_ok.tolist(), "tools_correct": tools_ok.tolist()}
    for name in systems:
        table[f"ok_{name}"] = correct[name].tolist()
        table[f"pred_{name}"] = predicted_sets[name]
    pq.write_table(pa.table(table), args.output / "per-sentence.parquet", compression="zstd")

    def counts(mask):
        return {"sentences": int(mask.sum()),
                "by_language": dict(Counter(language[mask].tolist()).most_common()),
                "by_source": dict(Counter(np.asarray(rows.sources)[mask].tolist()).most_common()),
                "by_length": dict(Counter(np.digitize(lengths[mask], [20, 50, 100]).tolist()))}
    summary = {"split": args.split, "sentences": int(len(gold)), "ours": ours, "tools": tools,
               "definition": {"all_fail": "no system exactly right",
                              "only_ours_fail": "none of ours right, at least half the tools right",
                              "only_tools_fail": "all of ours right, at most half the tools right",
                              "length_bins": "0: <20, 1: 20-49, 2: 50-99, 3: >=100 characters"},
                  "exact_match": {n: float(correct[n].mean()) for n in systems},
                  "categories": {c: counts(category == c) for c in
                                 ("all_fail", "only_ours_fail", "only_tools_fail", "mixed", "ours_all_ok")}}
    # Per system: of its errors, how many are shared with every tool / with no tool.
    for name in ours:
        wrong = ~correct[name]
        summary.setdefault("errors", {})[name] = {
            "wrong": int(wrong.sum()),
            "also_wrong_for_every_tool": int((wrong & (tools_ok == 0)).sum()),
            "right_for_most_tools": int((wrong & (tools_ok >= len(tools) / 2)).sum())}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({c: v["sentences"] for c, v in summary["categories"].items()}))
    print(json.dumps(summary["errors"]))


if __name__ == "__main__":
    main()
