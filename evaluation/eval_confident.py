#!/usr/bin/env python3
"""Methodology check: score every model, ours and the tools, with one fixed decision rule.

The rule ("confident"): a text gets its best candidate's label only if that candidate's
probability is at least C and ahead of the second-best by at least M; otherwise nothing is
detected (read as "other"). A 52% nb / 48% nn text is a coin toss and is not accepted as nb.
C and M are fixed in advance and identical for every model: nothing is tuned, so the result
does not depend on per-language thresholds. If the conclusions under this rule match those
under the tuned thresholds, the threshold method is not what produces them; if they differ,
the difference points at a methodological problem.

Candidates: for our models, the reported per-class scores (cluster members = presence x lean,
"other" included); for a tool, its probabilities summed per class, each out-of-scope label kept
on its own (BaselineIdentifier.top_two). Mixes are a multi-label task the rule does not cover:
their numbers are reported but do not compare the methods.

    .venv/bin/python evaluation/eval_confident.py --data runs/r4/training-data \
        --models runs/r7/b2/swa-lean5.pt baseline:glotlid-v4 --output runs/r7/confident-check.json
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from langid32.evaluation.identifiers import load_identifier
from langid32.common.baselines import OTHER, BaselineIdentifier
from langid32.common.metrics import report
from langid32.common.settings import load_config
from langid32.common.prepared import load_prepared

RULES = [(0.5, 0.2), (0.7, 0.4)]
# Adaptive rule: 0.5/0.2 by default; 0.7/0.4 on texts where the model's in-scope scores sum to at
# least DUAL_SUM, i.e. where it sees a second language. For a tool the sum never exceeds 1 (its
# probabilities sum to 1), so it always reads 0.5/0.2; with independent sigmoids (ours) a second
# language can score high next to the first, and there the margin condition is informative.
DUAL_SUM = 1.5
# Normalised rule: our scores divided by their sum, then 0.5/0.2 for every model alike.


def top_two(model, texts: list[str]) -> tuple[np.ndarray, np.ndarray | None]:
    """(best candidate, its probability, the second's) per text, and the threshold scores."""
    if isinstance(model, BaselineIdentifier):
        reader = BaselineIdentifier(model.name, model.classes, "top1")
        return reader.top_two(texts), model.scores(texts), np.ones(len(texts), dtype=np.float32)
    scores = model.scores(texts)
    order = np.argsort(-scores, axis=1)[:, :2]
    rows = np.arange(len(scores))
    top = np.stack([order[:, 0], scores[rows, order[:, 0]], scores[rows, order[:, 1]]], 1).astype(np.float32)
    in_scope = [i for i, c in enumerate(model.classes) if c != OTHER]
    return top, scores, scores[:, in_scope].sum(1)


def normalised_top_two(model, texts: list[str], top: np.ndarray, scores: np.ndarray) -> np.ndarray:
    """Our scores divided by their sum ("other" included), so they sum to 1 like a tool's
    probabilities; a tool's are already normalised and are returned unchanged."""
    if isinstance(model, BaselineIdentifier):
        return top
    total = np.maximum(scores.sum(1), 1e-9)
    out = top.copy()
    out[:, 1:] /= total[:, None]
    return out


def onehot(top: np.ndarray, classes: list[str], confidence, margin) -> np.ndarray:
    """confidence and margin: numbers, or per-text arrays (the adaptive rule)."""
    out = np.zeros((len(top), len(classes)), dtype=np.float32)
    sure = (top[:, 1] >= confidence) & (top[:, 1] - top[:, 2] >= margin)
    rows = np.flatnonzero(sure & (top[:, 0] >= 0))
    out[rows, top[rows, 0].astype(int)] = 1.0
    if OTHER in classes:
        out[np.flatnonzero(sure & (top[:, 0] == -2)), classes.index(OTHER)] = 1.0
    return out


def summary(full: dict) -> dict:
    pairs, per = full["confusion_pairs"], full["per_language"]
    oos = full.get("out_of_scope") or {}
    return {"macro_f1": full["macro_f1"], "single_language_exact_match": full["single_language_exact_match"],
            "detected": {c: per[c]["detection_rate"] for c in ("hr", "nb", "nn", "sl", "sk", "da")},
            "pairs": {k: v["pair_accuracy"] for k, v in pairs.items()},
            "out_of_scope_rejected": {k: v["rejected_from_in_scope"] for k, v in oos.items()
                                      if isinstance(v, dict) and "rejected_from_in_scope" in v},
            "mixes_2_language_recall": full["mixes"]["2"]["language_recall"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=Path("runs/r4/training-data"))
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config")
    args = parser.parse_args()
    cfg = load_config(args.config)["evaluation"]
    _, classes, splits = load_prepared(args.data)
    test = splits["test"]
    mono = test.take(np.flatnonzero(test.language_counts == 1))
    keep = np.flatnonzero(mono.lengths > 20)
    short = ([mono.texts[i][:20] for i in keep], mono.labels[keep], np.full(len(keep), 20),
             [mono.sources[i] for i in keep])
    results = json.loads(args.output.read_text()) if args.output.is_file() else {}
    for spec in args.models:
        started = time.perf_counter()
        model = load_identifier(spec, classes)
        top, scores, total = top_two(model, test.texts)
        top20, scores20, total20 = top_two(model, short[0])
        dual, dual20 = total >= DUAL_SUM, total20 >= DUAL_SUM
        norm, norm20 = normalised_top_two(model, None, top, scores), normalised_top_two(model, None, top20, scores20)
        entry = {"rules": {}}
        readings = [("thresholds", scores, model.thresholds, scores20)] + [
            (f"confident C={c} M={m}", onehot(top, classes, c, m), np.full(len(classes), 0.5), onehot(top20, classes, c, m))
            for c, m in RULES] + [
            (f"adaptive (0.7/0.4 if sum >= {DUAL_SUM}, else 0.5/0.2)",
             onehot(top, classes, np.where(dual, 0.7, 0.5), np.where(dual, 0.4, 0.2)),
             np.full(len(classes), 0.5),
             onehot(top20, classes, np.where(dual20, 0.7, 0.5), np.where(dual20, 0.4, 0.2))),
            ("normalised 0.5/0.2", onehot(norm, classes, 0.5, 0.2), np.full(len(classes), 0.5),
             onehot(norm20, classes, 0.5, 0.2))]
        for name, matrix, thresholds, matrix20 in readings:
            full = report(matrix, test.labels, thresholds, classes, test.lengths, test.sources, cfg)
            first = report(matrix20, short[1], thresholds, classes, short[2], short[3], cfg)
            entry["rules"][name] = {**summary(full),
                                    "first_20_exact": first["single_language_exact_match"]}
        sure = {f"C={c} M={m}": float(((top[:, 1] >= c) & (top[:, 1] - top[:, 2] >= m)).mean()) for c, m in RULES}
        entry["share_of_texts_answered"] = sure
        single = test.language_counts == 1
        entry["share_seen_as_dual"] = {"single_language_texts": float(dual[single].mean()),
                                       "mixed_texts": float(dual[test.language_counts > 1].mean()),
                                       "first_20_characters": float(dual20.mean())}
        entry["seconds"] = round(time.perf_counter() - started, 1)
        results[spec] = entry
        args.output.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
        print(f"{spec}: done in {entry['seconds']} s", flush=True)


if __name__ == "__main__":
    main()
