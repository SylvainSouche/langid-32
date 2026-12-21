#!/usr/bin/env python3
"""Candidate training rows valid in Croatian and in Bosnian or Serbian, from CLASSLA-web 2.0 (CC0).

Input: the sentences of ci/classla_shared.py extract, each found on 2 to 199 sites in the Croatian
web corpus and on 2 to 199 sites in the Bosnian or the Serbian one. Being found is not enough: a
Serbian text can be copied to several Croatian sites. A sentence is therefore dropped when it holds
a clue of a single language: a word, a pair of words, or a word beginning or ending that is at least
ten times more frequent in our training sentences of that language than in those of each other one.

Labels: Croatian (hr) and "other" are 1; the source names the out-of-scope languages it is valid in.
A language in which it was found on one site only, or not at all, is not named: absence from a web
corpus is no evidence. Sentences of held-out rows and outside tests are left out.
"""
from __future__ import annotations
import argparse, collections, gzip, hashlib, json, re, sys
from pathlib import Path
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.out_of_scope import normalized_hash as H, split_sentences

W = re.compile(r"\w+", re.U)
CODES = {"bs": "bos_Latn", "sr": "srp_Latn"}
LEVELS = ("words", "pairs", "endings")


def features(text: str, level: str) -> set[str]:
    w = [x.lower() for x in W.findall(text)]
    if level == "words":
        return set(w)
    if level == "pairs":
        return {a + " " + b for a, b in zip(["<s>"] + w, w + ["</s>"])}
    return {x[-k:] + "$" for x in w if len(x) > 3 for k in (3, 4)} | {"^" + x[:4] for x in w if len(x) > 4}


def clues(rows: dict[str, list[str]]) -> dict[str, dict[str, str]]:
    """level -> feature -> the one language it points to."""
    n = {l: len(t) for l, t in rows.items()}
    out = {}
    for level in LEVELS:
        count = {l: collections.Counter() for l in rows}
        for l, texts in rows.items():
            for t in texts:
                count[l].update(features(t, level))
        rate = lambda l, f: (count[l][f] + .5) / n[l]
        out[level] = {f: l for l in rows for f, c in count[l].items()
                      if c >= 5 and all(rate(l, f) >= 10 * rate(o, f) for o in rows if o != l)}
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sentences", type=Path, required=True)
    p.add_argument("--data", type=Path, required=True, help="training data folder: clues, held-out rows, schema")
    p.add_argument("--outside", nargs="*", type=Path, default=[])
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    order = json.load(open(a.data / "dataset-manifest.json"))["language_order"]
    hr, other = order.index("hr"), order.index("other")
    ours = pd.read_parquet(a.data / "monolingual.parquet", columns=["text", "split", "languages", "source"])
    train = ours[ours.split == "train"]
    single = {"hr": list(train.text[[list(l) == ["hr"] for l in train.languages]]),
              **{l: list(train.text[train.source == f"oos:{c}"]) for l, c in CODES.items()}}
    found_clues = clues(single)
    seen = set(map(H, ours.text))
    held = list(ours.text[ours.split != "train"])
    for f in a.outside:
        held += list((pd.read_pickle(f) if f.suffix == ".pkl" else pd.read_parquet(f)).text)
    blocked = {H(s) for t in held for s in [t, *split_sentences(t)]}
    rows, dropped, count = [], [], collections.Counter()
    with gzip.open(a.sentences, "rt", encoding="utf-8") as stream:
        for line in stream:
            item = json.loads(line)
            s = item["text"]
            valid = [l for l in CODES if 2 <= item["sites"][l] <= 199]
            hit = [(lv, f, found_clues[lv][f]) for lv in LEVELS for f in features(s, lv) if f in found_clues[lv]]
            h = H(s)
            if h in blocked: count["dropped: in a test"] += 1; continue
            if h in seen: count["dropped: already a row"] += 1; continue
            seen.add(h)
            if hit:
                count["dropped: clue of " + "/".join(sorted({l for _, _, l in hit}))] += 1
                dropped.append({"text": s, "valid": "+".join(["hr", *valid]), "clues": json.dumps(hit, ensure_ascii=False)})
                continue
            count["kept: " + "+".join(["hr", *valid])] += 1
            oos = "+".join(CODES[l] for l in valid)
            labels = [0] * len(order)
            labels[hr] = labels[other] = 1
            rows.append({"id": f"oos:{oos}:classla-{hashlib.sha256(s.encode()).hexdigest()[:24]}", "text": s,
                         "split": "train", "languages": ["hr"] + [f"oos:{CODES[l]}" for l in valid], "labels": labels,
                         "source_ids": [], "language_count": 2, "source": f"oos:{oos}"})
    a.output.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=pq.read_schema(a.data / "monolingual.parquet")), a.output, compression="zstd")
    pd.DataFrame(dropped, columns=["text", "valid", "clues"]).to_parquet(a.output.with_name(a.output.stem + "-dropped.parquet"), index=False)
    report = {"training sentences read for clues": {l: len(t) for l, t in single.items()},
              "clues": {lv: len(c) for lv, c in found_clues.items()}, "rows": len(rows), **dict(sorted(count.items()))}
    a.output.with_suffix(".json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
