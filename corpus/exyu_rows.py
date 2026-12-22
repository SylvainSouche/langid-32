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

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("ci", "corpus", "src")]
from classla_shared import normalise, sentences
from exyu_dictionary import COUNTRY, LANGUAGES, speaker_sides
from langid32.common.word_lists import fits

KEY = re.compile(r"[^\W_]+")


def key(text: str) -> bytes:
    """Same sentence, case and punctuation aside. e/ije stays a difference."""
    return hashlib.blake2b(" ".join(KEY.findall(text.lower())).encode(), digest_size=8).digest()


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
    p.add_argument("--words", type=Path, help="word lists, default <folder>/words.json")
    p.add_argument("--varied", type=Path, help="folder of exyu_varied.py: hr, bs, sr.parquet")
    p.add_argument("--more", nargs="*", default=[], help="lang=Parquet: further sentences labelled with that language")
    p.add_argument("--our-clear-words", type=int, default=2,
                   help="listed words needed to call one of our labelled sentences clear; 1 is enough when the label "
                        "itself is the second evidence")
    p.add_argument("--repeat-our-clear", type=int, default=1, help="times each of them is seen per epoch")
    p.add_argument("--outside", nargs="+", type=Path, required=True, help="Parquet or text files of test sentences")
    p.add_argument("--clear", type=int, default=100_000, help="rows per language")
    p.add_argument("--own", type=int, default=100_000, help="rows per language")
    p.add_argument("--seed", type=int, default=20261221)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    words = {w: frozenset(v.split("+")) for w, v in json.loads((a.words or a.folder / "words.json").read_text()).items()}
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
        ours = {"hr": list(d.text[[list(x) == ["hr"] for x in d.languages]]), "bs": list(d.text[d.source == "oos:bos_Latn"]),
                "sr": list(d.text[d.source == "oos:srp_Latn"])}
        for spec in a.more:
            l, path = spec.split("=", 1); more = pd.read_parquet(path)
            ours[l] += more["text" if "text" in more else "sentence"].tolist()
        for l, texts in ours.items():
            for t in texts:
                t = normalise(t); left, n = fits(t, words)
                if l not in left: report[f"dropped: our {l} row ruled out"] += 1; continue
                add(key(t), t, "our clear" if left == {l} and n >= a.our_clear_words else "our own", {l}, left, t)
    if a.varied:
        # The same number of sentences per genre and topic in each language, after the word lists.
        cells = {l: collections.defaultdict(list) for l in LANGUAGES}
        for l in LANGUAGES:
            d = pd.read_parquet(a.varied / f"{l}.parquet", columns=["text", "genre", "topic", "site"])
            found = [fits(t, words)[0] for t in d["text"]]
            # A national domain is not a language (Croat sites in Bosnia): a site with more
            # sentences ruled out than clearly in its language is left out whole.
            balance = collections.Counter()
            for site, left in zip(d["site"], found):
                balance[site] += (l not in left) - (left == {l})
            for t, genre, topic, site, left in zip(d["text"], d["genre"], d["topic"], d["site"], found):
                k = key(t)
                if balance[site] > 0: report[f"dropped: varied {l} site mostly another language"] += 1
                elif l not in left: report[f"dropped: varied {l} ruled out"] += 1
                elif k not in taken and k not in blocked: cells[l][genre, topic].append((k, t, left))
        for cell in sorted(set.intersection(*(set(c) for c in cells.values()))):
            n = min(len(cells[l][cell]) for l in LANGUAGES)
            report["varied: genre x topic cells"] += 1
            for l in LANGUAGES:
                for k, t, left in rng.sample(cells[l][cell], n):
                    add(k, t, "varied clear" if left == {l} else "varied own", {l}, left, t)
    want = {(kind, l): getattr(a, kind) for kind in ("clear", "own") for l in LANGUAGES}
    for k, t, f, kind, valid, left in pool:
        if want[kind, valid] > 0 and k not in taken and k not in blocked:
            want[kind, valid] -= 1
            add(k, t, kind, {valid}, frozenset(left.split("+")), f)
    out += [r for r in out if r[1] == "our clear" and r[2] == "train"] * (a.repeat_our_clear - 1)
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
