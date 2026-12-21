#!/usr/bin/env python3
"""GlotLID on the SETimes sentences of evaluation/exyu_tests.py. Writes scores by sentence hash, no text."""
import argparse, collections, sys, tomllib
from pathlib import Path
import fasttext, pandas as pd
from huggingface_hub import hf_hub_download

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / d) for d in ("evaluation", "corpus")]
from exyu_rows import key
from exyu_tests import setimes

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--setimes", type=Path, required=True)
p.add_argument("--output", type=Path, required=True)
a = p.parse_args()
spec = next(m for m in tomllib.loads((ROOT / "config/benchmark/models.toml").read_text())["model"] if m["name"] == "glotlid-v4")
model = fasttext.load_model(hf_hub_download(spec["repo"], spec["file"], revision=spec["revision"]))
wanted = {l: l.removeprefix("__label__").split("_")[0] for l in model.get_labels()}
print("labels:", [l for l, c in wanted.items() if c in ("hrv", "bos", "srp", "cnr", "hbs")])
column = {"hrv": "hr", "bos": "bs", "srp": "sr"}
texts = sorted({r["text"] for half in ("work", "sealed") for r in setimes(a.setimes, half)})
rows, top = [], collections.Counter()
for t in texts:
    found = model.f.predict(" ".join(t.split()), 50, 0.0, "replace")
    row = {"key": key(t).hex(), "hr": 0., "bs": 0., "sr": 0., "top": found[0][1]}
    for probability, label in found:
        if wanted[label] in column: row[column[wanted[label]]] += float(probability)
    rows.append(row); top[found[0][1]] += 1
a.output.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).drop_duplicates("key").to_parquet(a.output, index=False)
print(len(rows), top.most_common(8))
