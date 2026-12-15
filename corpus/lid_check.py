"""Check every sentence of the published dataset with two independent identifiers.

Reads the per-language parquets of an HF snapshot (`data/*.parquet`), runs GlotLID v4 and
OpenLID-v3 on every sentence and stores, per sentence, each tool's top label, its
probability, and the probability it gives the sentence's own label. The flag rule is applied
separately (scripts/lid_check_flags.py), so it can be tuned without rescoring.

The output holds no sentence text, only ids and numbers.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from langid32.common.baselines import BASELINES, BaselineIdentifier, class_for

TOOLS = {"glotlid": "glotlid-v4", "openlid": "openlid-v3"}
LETTER = re.compile(r"[^\W\d_]", re.UNICODE)
WORD = re.compile(r"[^\W\d_]{3,}", re.UNICODE)


def tool_columns(identifier: BaselineIdentifier, texts: list[str], own: list[str],
                 classes: list[str]) -> dict[str, list]:
    scheme = BASELINES[identifier.name]["labels"]
    top, top_p, top_class, own_p = [], [], [], []
    for pairs, label in zip(identifier._distributions(texts), own):
        raw, p = (pairs[0][0], pairs[0][1]) if pairs else ("", 0.0)
        top.append(raw.replace("__label__", ""))
        top_p.append(p)
        mapped = class_for(raw, scheme, classes) if raw else None
        top_class.append(mapped or "none")
        own_p.append(sum(v for l, v in pairs if class_for(l, scheme, classes) == label))
    return {"top": top, "top_p": top_p, "top_class": top_class, "own_p": own_p}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True, help="HF snapshot directory")
    parser.add_argument("--output", type=Path, required=True, help="output parquet")
    args = parser.parse_args()

    files = sorted((args.snapshot / "data").glob("*.parquet"))
    classes = [f.stem for f in files] + ["other"]
    tools = {short: BaselineIdentifier(name, classes) for short, name in TOOLS.items()}
    parts = []
    for path in files:
        table = pq.read_table(path, columns=["id", "lang", "sentence", "source"]).to_pandas()
        texts = table.sentence.astype(str).tolist()
        own = table.lang.astype(str).tolist()
        out = pd.DataFrame({
            "id": table.id, "lang": table.lang, "source": table.source,
            "characters": [len(t) for t in texts],
            "letter_share": [len(LETTER.findall(t)) / max(len(t), 1) for t in texts],
            "has_word": [bool(WORD.search(t)) for t in texts],
        })
        for short, identifier in tools.items():
            for key, values in tool_columns(identifier, texts, own, classes).items():
                out[f"{short}_{key}"] = values
        parts.append(out)
        print(f"{path.stem}: {len(out)} sentences", flush=True)
    result = pd.concat(parts, ignore_index=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_parquet(args.output, index=False)
    print(f"wrote {len(result)} rows to {args.output}")


if __name__ == "__main__":
    main()
