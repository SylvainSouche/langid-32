#!/usr/bin/env python3
"""Training rows from SLIDE (Fedorova et al. 2025, github.com/ltgoslo/slide, Apache-2.0): Danish,
Norwegian Bokmål, Nynorsk and Swedish sentences labelled with every one of the four they are valid in.

Only the two automatically labelled training files are used (Universal Dependencies treebank
sentences, CC BY-SA 4.0; Tatoeba sentences, CC BY 2.0 FR). SLIDE's hand-checked validation and test
sets stay outside tests. Rows labelled none of the four (another language) are left out: their
language is not given. A sentence valid in several languages is one row with all of them present;
its language_count is the number of labels, so it is kept whole and never cut into mixes.

Left out: texts that are not sentences (fewer than three words, under 80% letters, markup or links);
sentences that are, or whose normalised form is, already one of our rows, a sentence of a
held-out row, or a sentence of an outside test.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, re, sys, urllib.request
from pathlib import Path
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.out_of_scope import normalized_hash as H, split_sentences

COMMIT = "c79b8d74419f2e0eac59ec124098a5c9ee59aa04"
FILES = {"slide-ud": "training_data/ud/multilabel_ud_sentences_v2.jsonl",
         "slide-tatoeba": "training_data/tatoeba/multilabel_tatoeba_sentences_v2.jsonl"}
TESTS = ["validation_data/validation_annotated.jsonl", "test_data/test_other_2_new.jsonl"]
LANGS = ["da", "nb", "nn", "sv"]


def is_sentence(text: str) -> bool:
    """As for the short Scandinavian sentences: three words or more, mostly letters, no markup or link."""
    if "<" in text or "http" in text or "www." in text:
        return False
    words = re.findall(r"[a-zæøåäöéü]+", text.lower())
    return len(words) >= 3 and sum(c.isalpha() or c == " " for c in text) >= .8 * len(text)


def fetch(path: str, cache: Path) -> list[dict]:
    target = cache / Path(path).name
    if not target.exists():
        urllib.request.urlretrieve(f"https://raw.githubusercontent.com/ltgoslo/slide/{COMMIT}/{path}", target)
    return [json.loads(line) for line in target.open(encoding="utf-8")]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True, help="our training-data folder (monolingual.parquet, manifest)")
    p.add_argument("--outside", nargs="*", type=Path, default=[], help="texts of outside tests (pickle or parquet with a text column)")
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.cache.mkdir(parents=True, exist_ok=True)
    order = json.load(open(a.data / "dataset-manifest.json"))["language_order"]
    ours = pd.read_parquet(a.data / "monolingual.parquet", columns=["text", "split"])
    seen = {H(t) for t in ours.text}
    held = list(ours.text[ours.split != "train"])
    if (a.data / "length-test.parquet").exists():
        held += list(pd.read_parquet(a.data / "length-test.parquet").text)
    for m in sorted(a.data.glob("multilingual_*.parquet")):
        x = pd.read_parquet(m, columns=["text", "split"]); seen |= {H(t) for t in x.text}; held += list(x.text[x.split != "train"])
    outside = [r["text"] for f in TESTS for r in fetch(f, a.cache)]
    for f in a.outside:
        outside += list((pd.read_pickle(f) if f.suffix == ".pkl" else pd.read_parquet(f)).text)
    blocked = {H(s) for t in held + outside for s in [t, *split_sentences(t)]}
    rows, report = [], {}
    for source, path in FILES.items():
        count = collections.Counter()
        for r in fetch(path, a.cache):
            langs = sorted(set(r["languages"]) & set(LANGS))
            text = r["text"].strip()
            if not langs: count["none of the four"] += 1; continue
            if not is_sentence(text): count["not a sentence"] += 1; continue
            h = H(text)
            if h in blocked: count["in a test"] += 1; continue
            if h in seen: count["already a row"] += 1; continue
            seen.add(h)
            labels = [1 if c in langs else 0 for c in order]
            rows.append({"id": f"{source}:{hashlib.sha256(text.encode()).hexdigest()[:24]}", "text": text, "split": "train",
                         "languages": langs, "labels": labels, "source_ids": [], "language_count": len(langs), "source": source})
            count["+".join(langs)] += 1
        report[source] = dict(count.most_common())
    schema = pq.read_schema(a.data / "monolingual.parquet")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), a.output, compression="zstd")
    report["rows"] = len(rows); report["commit"] = COMMIT
    a.output.with_suffix(".json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
