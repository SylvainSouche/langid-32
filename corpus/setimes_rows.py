#!/usr/bin/env python3
"""Training rows valid in several of Bosnian, Croatian and Serbian, from SETimes (OPUS v2, CC BY-SA).

SETimes holds the same news articles translated into Bosnian, Croatian and Serbian. When two
translations of a sentence are identical, the sentence is valid in both languages. The third
language is absent when its translation of that sentence is known and differs, and not trained
(-1) when it is not known. Agency bylines ("... za Southeast European Times iz ...") and texts
that are not sentences are left out, as are sentences of held-out rows and outside tests.
Croatian is ours (hr); Bosnian and Serbian are "other", so a row is labelled hr and/or other.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, re, sys
from pathlib import Path
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.out_of_scope import normalized_hash as H, split_sentences

PAIRS = (("bs", "hr"), ("bs", "sr"), ("hr", "sr"))
BYLINE = re.compile(r"Southeast European Times|SETimes|\d{2}/\d{2}/\d{2}")
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def is_sentence(s: str) -> bool:
    words = re.findall(r"[^\W\d_]+", s)
    return len(s) >= 20 and len(words) >= 3 and not BYLINE.search(s) and "http" not in s \
        and sum(c.isalpha() or c == " " for c in s) >= .8 * len(s) and not re.search("[\u0400-\u04FF]", s)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", type=Path, required=True, help="unpacked OPUS moses files: <a>-<b>/SETIMES.<a>-<b>.<a>")
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--outside", nargs="*", type=Path, default=[])
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    known = collections.defaultdict(lambda: collections.defaultdict(set))   # sentence -> language -> {same, differs}
    for x, y in PAIRS:
        X = (a.raw / f"{x}-{y}/SETIMES.{x}-{y}.{x}").read_text(encoding="utf-8").splitlines()
        Y = (a.raw / f"{x}-{y}/SETIMES.{x}-{y}.{y}").read_text(encoding="utf-8").splitlines()
        for s, t in zip(map(norm, X), map(norm, Y)):
            same = s == t
            known[s][x].add(True); known[t][y].add(True)
            known[s][y].add(same); known[t][x].add(same)
    order = json.load(open(a.data / "dataset-manifest.json"))["language_order"]
    hr, other = order.index("hr"), order.index("other")
    ours = pd.read_parquet(a.data / "monolingual.parquet", columns=["text", "split"])
    seen = {H(t) for t in ours.text}
    held = list(ours.text[ours.split != "train"])
    for f in a.outside:
        held += list((pd.read_pickle(f) if f.suffix == ".pkl" else pd.read_parquet(f)).text)
    blocked = {H(s) for t in held for s in [t, *split_sentences(t)]}
    rows, count = [], collections.Counter()
    for s, langs in known.items():
        valid = {l for l, v in langs.items() if v == {True}}
        if len(valid) < 2: continue
        if not is_sentence(s): count["not a sentence or a byline"] += 1; continue
        h = H(s)
        if h in blocked: count["in a test"] += 1; continue
        if h in seen: count["already a row"] += 1; continue
        seen.add(h)
        absent = {l for l, v in langs.items() if v == {False}}
        labels = [0] * len(order)
        labels[hr] = 1 if "hr" in valid else 0 if "hr" in absent else -1
        labels[other] = 1 if valid & {"bs", "sr"} else 0
        key = "+".join(sorted(valid)) + ("" if valid | absent == {"bs", "hr", "sr"} else " (third unknown)")
        count[key] += 1
        digest = hashlib.sha256(s.encode()).hexdigest()[:24]
        oos = [c for c in ("bos_Latn", "srp_Latn") if {"bos_Latn": "bs", "srp_Latn": "sr"}[c] in valid]
        # oos:<codes>: (bos_Latn+srp_Latn when valid in both) tells the hr/bs/sr cluster and the
        # neighbour outputs which out-of-scope languages the sentence is valid in.
        rows.append({"id": f"oos:{'+'.join(oos)}:setimes-{digest}" if oos else f"setimes:{digest}", "text": s, "split": "train",
                     "languages": (["hr"] if "hr" in valid else []) + [f"oos:{c}" for c in ("bos_Latn", "srp_Latn") if {"bos_Latn": "bs", "srp_Latn": "sr"}[c] in valid],
                     "labels": labels, "source_ids": [], "language_count": sum(v == 1 for v in labels),
                     "source": f"oos:{'+'.join(oos)}" if oos else "setimes"})
    schema = pq.read_schema(a.data / "monolingual.parquet")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), a.output, compression="zstd")
    report = {"rows": len(rows), **dict(count.most_common())}
    a.output.with_suffix(".json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
