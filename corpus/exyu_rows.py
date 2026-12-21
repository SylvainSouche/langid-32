#!/usr/bin/env python3
"""Training rows of the Croatian / Bosnian / Serbian labeller: three independent labels per sentence.

1 = valid, 0 = ruled out by a listed word (exyu_dictionary.py), -1 = unknown, not trained.
  clear       2 or more listed words leave one language: 1 for it, 0 for the others
  own         a parliament's sentence its own language fits: 1 for it, 0 for those ruled out, -1 else
  identical   the same sentence (case and punctuation aside) in several parliaments, or on 2 to 199 sites
              of several countries (ci/classla_shared.py extract): 1 for each, 0 or -1 for the rest
A language where a sentence was not found is unknown, never absent. In Bosnia the own language is that of
the speaker's party side. Sentences ruled out for a language they were found in are dropped, as are
sentences of the tests (--outside). 5% of the sitting days are kept for validation.
"""
import argparse, collections, gzip, hashlib, json, random, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd, pyarrow as pa, pyarrow.parquet as pq

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("ci", "corpus")]
from classla_shared import normalise, sentences
from exyu_dictionary import COUNTRY, LANGUAGES, WORD, speaker_sides

KEY = re.compile(r"[^\W_]+")
ALL = frozenset(LANGUAGES)


def key(text: str) -> bytes:
    """Same sentence, case and punctuation aside. e/ije stays a difference."""
    return hashlib.blake2b(" ".join(KEY.findall(text.lower())).encode(), digest_size=8).digest()


def fits(text: str, words: dict[str, frozenset]) -> tuple[frozenset, int]:
    left, n = ALL, 0
    for w in WORD.findall(text.lower()):
        if w in words:
            left &= words[w]; n += 1
    return left, n


def labels(valid, left) -> list[int]:
    return [1 if l in valid else 0 if l not in left else -1 for l in LANGUAGES]


def read_country(folder: Path, language: str, words):
    sides = speaker_sides(json.loads((folder / "BA-persons.json").read_text())) if language == "bs" else None
    seen, rows = set(), []
    for b in pq.ParquetFile(folder / f"{COUNTRY[language]}.parquet").iter_batches(columns=["file", "speaker", "text"], batch_size=100_000):
        for f, who, t in zip(*(c.to_pylist() for c in b.columns)):
            k = key(t)
            if k in seen: continue
            seen.add(k)
            left, n = fits(t, words)
            own = language if sides is None else sides.get(who)
            if len(left) == 1 and n >= 2 and (own is None or own in left):
                kind, valid = "clear", left
            elif own in left:
                kind, valid = "own", {own}
            else:
                kind, valid = "", ()          # kept for the search of identical sentences only
            rows.append((k, t, f, kind, "+".join(sorted(valid)), "+".join(sorted(left))))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--folder", type=Path, required=True)
    p.add_argument("--web", type=Path, help="shared-sentences.jsonl.gz of ci/classla_shared.py extract")
    p.add_argument("--labelled", type=Path, help="prepared training folder: add its hr, bs and sr training sentences")
    p.add_argument("--outside", nargs="+", type=Path, required=True, help="Parquet or text files of test sentences")
    p.add_argument("--clear", type=int, default=100_000, help="rows per language")
    p.add_argument("--own", type=int, default=100_000, help="rows per language")
    p.add_argument("--seed", type=int, default=20261221)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    words = {w: frozenset(v.split("+")) for w, v in json.loads((a.folder / "words.json").read_text()).items()}
    blocked = set()
    for f in a.outside:
        for t in (pd.read_parquet(f).text if f.suffix == ".parquet" else f.read_text(encoding="utf-8").splitlines()):
            t = normalise(t); blocked.add(key(t)); blocked.update(map(key, sentences(t)))
    with ProcessPoolExecutor(3) as ex:
        parts = dict(zip(LANGUAGES, ex.map(read_country, [a.folder] * 3, LANGUAGES, [words] * 3)))
    found = collections.defaultdict(set)
    for l, rows in parts.items():
        for r in rows: found[r[0]].add(l)
    out, taken, report = [], set(), collections.Counter()

    def add(k, text, kind, valid, left, day):
        if k in blocked: report["dropped: in a test"] += 1; return
        if k in taken: return
        taken.add(k)
        split = "validation" if int(hashlib.sha256(day.encode()).hexdigest(), 16) % 20 == 0 else "train"
        out.append((text, kind, split, *labels(valid, left)))
        report[f"{kind}: {'+'.join(l for l in LANGUAGES if l in valid)}"] += 1

    for l, rows in parts.items():
        for k, t, f, *_, left in rows:
            if len(found[k]) > 1 and k not in taken:
                left = frozenset(left.split("+")) if left else frozenset()
                if found[k] <= left: add(k, t, "identical", found[k], left, f)
                else: report["dropped: identical but ruled out"] += 1; taken.add(k)
    if a.web:
        for line in gzip.open(a.web, "rt", encoding="utf-8"):
            r = json.loads(line); t = r["text"]; left, _ = fits(t, words)
            valid = {"hr"} | {l for l in ("bs", "sr") if 2 <= r["sites"][l] <= 199}
            if valid <= left: add(key(t), t, "web identical", valid, left, t)
            else: report["dropped: web identical but ruled out"] += 1
    rng = random.Random(a.seed)
    pool = [r for l in LANGUAGES for r in parts[l] if r[3] and len(found[r[0]]) == 1]
    rng.shuffle(pool)
    if a.labelled:
        d = pd.read_parquet(a.labelled / "monolingual.parquet", columns=["text", "split", "languages", "source"])
        d = d[d.split == "train"]
        for l, m in {"hr": [list(x) == ["hr"] for x in d.languages], "bs": d.source == "oos:bos_Latn", "sr": d.source == "oos:srp_Latn"}.items():
            for t in d.text[m]:
                t = normalise(t); left, n = fits(t, words)
                if l not in left: report[f"dropped: our {l} row ruled out"] += 1; continue
                add(key(t), t, "our clear" if left == {l} and n >= 2 else "our own", {l}, left, t)
    want = {(kind, l): getattr(a, kind) for kind in ("clear", "own") for l in LANGUAGES}
    for k, t, f, kind, valid, left in pool:
        if want[kind, valid] > 0 and k not in taken and k not in blocked:
            want[kind, valid] -= 1
            add(k, t, kind, {valid}, frozenset(left.split("+")), f)
    rng.shuffle(out)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    table = pa.table({n: list(c) for n, c in zip(("text", "kind", "split", *LANGUAGES), zip(*out))})
    pq.write_table(table, a.output, compression="zstd")
    known = {l: dict(collections.Counter(r[3 + i] for r in out)) for i, l in enumerate(LANGUAGES)}
    info = {"rows": len(out), "splits": dict(collections.Counter(r[2] for r in out)), "labels": known, **dict(sorted(report.items()))}
    a.output.with_suffix(".json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
