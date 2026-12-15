"""Training rows that a trained model confidently rejects: likely mislabelled or language-free.

Scores every single-language, non-augmented row of a prepared split with one of our models and
keeps the rows whose score for their own label is below --max-own-score. Each suspect is then
checked with GlotLID and OpenLID-v3 (sentence level, mapped onto our classes), so the list says
whether the other tools agree with our model, with the label, or find no language at all.

The output (CSV and Parquet) holds sentence text: keep it local. The JSON summary does not.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from langid32.evaluation.identifiers import load_identifier
from langid32.common.metrics import AUGMENTED_SOURCES


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="prepared training-data directory")
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--split", default="train")
    parser.add_argument("--max-own-score", type=float, default=0.05)
    parser.add_argument("--tools", nargs="*", default=["glotlid-v4", "openlid-v3"])
    parser.add_argument("--output", type=Path, required=True, help="output path without extension")
    args = parser.parse_args()

    table = pq.read_table(args.data / "monolingual.parquet",
                          columns=["id", "text", "split", "languages", "source"]).to_pandas()
    table = table[(table.split == args.split) & (table.languages.map(len) == 1)
                  & ~table.source.isin(AUGMENTED_SOURCES)].reset_index(drop=True)
    table["language"] = table.languages.map(lambda l: l[0])
    model = load_identifier(args.checkpoint)
    classes = list(model.classes)
    own_index = table.language.map(classes.index).to_numpy()
    suspects, scored = [], 0
    for start in range(0, len(table), 50_000):           # in chunks, to keep memory flat
        part = table.iloc[start:start + 50_000]
        scores = model.scores(list(part.text))
        own = scores[np.arange(len(part)), own_index[start:start + 50_000]]
        keep = own < args.max_own_score
        chosen = part[keep].copy()
        chosen["own_score"] = own[keep]
        chosen["model_top"] = [classes[j] for j in scores[keep].argmax(1)]
        chosen["model_top_score"] = scores[keep].max(1)
        suspects.append(chosen)
        scored += len(part)
        print(f"scored {scored}/{len(table)}, suspects so far {sum(len(s) for s in suspects)}", flush=True)
    found = pd.concat(suspects, ignore_index=True)
    for tool in args.tools:
        identifier = load_identifier(f"baseline:{tool}", classes)
        predicted = identifier.scores(list(found.text)) >= identifier.thresholds
        found[tool] = [",".join(np.array(classes)[row]) for row in predicted]
    def verdict(row) -> str:
        said = [set(filter(None, row[t].split(","))) for t in args.tools]
        if all(row.language in s for s in said):
            return "tools agree with label"
        if all(not s for s in said):
            return "no language found by tools"
        if all(row.model_top in s for s in said):
            return "tools agree with model"
        return "unclear"
    found["verdict"] = found.apply(verdict, axis=1) if len(found) else []
    found = found.drop(columns=["languages", "split"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    found.to_parquet(args.output.with_suffix(".parquet"), index=False)
    found.to_csv(args.output.with_suffix(".csv"), index=False)
    summary = {
        "checkpoint": str(args.checkpoint), "split": args.split, "rows_scored": int(len(table)),
        "max_own_score": args.max_own_score, "suspects": int(len(found)),
        "by_verdict": dict(Counter(found.verdict)),
        "by_language": dict(Counter(found.language).most_common()),
        "by_language_and_model_top": {f"{a}->{b}": n for (a, b), n in
                                      Counter(zip(found.language, found.model_top)).most_common(40)},
        "by_source": dict(Counter(found.source).most_common()),
    }
    args.output.with_suffix(".json").write_text(json.dumps(summary, indent=2))
    print(json.dumps({k: summary[k] for k in ("rows_scored", "suspects", "by_verdict")}))


if __name__ == "__main__":
    main()
