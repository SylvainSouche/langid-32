#!/usr/bin/env python3
"""Sentences shared by the Croatian, Bosnian, Serbian and Montenegrin web corpora of CLASSLA-web 2.0.

CLASSLA-web 2.0 (CLARIN.SI, http://hdl.handle.net/11356/2079, CC0) holds one corpus per country,
crawled from its national domain in 2024, each deduplicated on its own. A sentence found in two of
them was written, on independent sites, in both countries: a candidate sentence valid in both
languages. Run on GitHub only: the corpora are tens of gigabytes and never come to the Mac.

  hash       read one corpus (JSON lines on stdin), split into sentences and keep, per sentence,
             an 8-byte hash, how often it occurs and on how many sites. Every sentence whose hash
             ends in 000 (one in 1,000, the same ones in every corpus) is also kept as text, for
             reading samples.
  intersect  count the sentences shared by each pair and group of corpora, by number of sites, and
             look up our own Croatian, Bosnian and Serbian test sentences in each corpus.
  extract    read the Croatian corpus again and keep the text of the sentences found on 2 to 199
             sites in it and on 2 to 199 sites in the Bosnian or the Serbian corpus. A match on a
             single site is mostly a copy; one on 200 sites or more is site furniture.

Sentences: split at . ! ? … before a capital letter or a digit; kept when 20 to 400 characters,
three words or more, mostly letters, no link or address. Cyrillic is transliterated to Latin first,
so a Serbian sentence in Cyrillic matches its Latin form. Logs and summary.json hold counts only;
texts and per-row results go to a folder that the workflow encrypts.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

CYRILLIC = dict(zip(
    "абвгдђежзијклљмнњопрстћуфхцчџшАБВГДЂЕЖЗИЈКЛЉМНЊОПРСТЋУФХЦЧЏШ",
    ["a", "b", "v", "g", "d", "đ", "e", "ž", "z", "i", "j", "k", "l", "lj", "m", "n", "nj", "o", "p", "r",
     "s", "t", "ć", "u", "f", "h", "c", "č", "dž", "š",
     "A", "B", "V", "G", "D", "Đ", "E", "Ž", "Z", "I", "J", "K", "L", "Lj", "M", "N", "Nj", "O", "P", "R",
     "S", "T", "Ć", "U", "F", "H", "C", "Č", "Dž", "Š"]))
TABLE = str.maketrans(CYRILLIC)
SPLIT = re.compile(r"(?<=[.!?…])\s+(?=[\"„“«(]?[A-ZČĆŽŠĐА-ЯЂЈЉЊЋЏ0-9])")
WORD = re.compile(r"[^\W\d_]{2,}")
BAD = re.compile(r"https?:|www\.|@|\.(?:com|hr|ba|rs|me)\b", re.I)
SAMPLE = 1000
COUNT_MAX = np.iinfo(np.uint16).max


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip().translate(TABLE)


def keep(s: str) -> bool:
    if not 20 <= len(s) <= 400 or BAD.search(s) or len(WORD.findall(s)) < 3:
        return False
    return sum(c.isalpha() or c == " " for c in s) >= .75 * len(s)


def sentence_hash(s: str) -> int:
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "little")


def sentences(text: str) -> list[str]:
    out = []
    for paragraph in text.split("\n"):
        for s in SPLIT.split(paragraph):
            s = normalise(s)
            if keep(s):
                out.append(s)
    return out


def work(lines: list[bytes]):
    hashes, sites, sample, stats = [], [], [], Counter()
    for line in lines:
        try:
            doc = json.loads(line)
            text, domain = doc["text"], doc.get("domain") or ""
        except (ValueError, KeyError, TypeError):
            stats["unreadable lines"] += 1
            continue
        stats["documents"] += 1
        stats[f"script {doc.get('script', '?')}"] += 1
        site = int.from_bytes(hashlib.blake2b(domain.encode(), digest_size=4).digest(), "little")
        for s in sentences(text):
            h = sentence_hash(s)
            hashes.append(h)
            sites.append(site)
            if h % SAMPLE == 0:
                sample.append({"hash": h, "text": s, "domain": domain, "genre": doc.get("genre"),
                               "script": doc.get("script")})
    stats["sentences"] += len(hashes)
    return np.array(hashes, dtype=np.uint64), np.array(sites, dtype=np.uint32), sample, stats


def batches(stream, size=2000):
    batch = []
    for line in stream:
        if line.strip():
            batch.append(line)
            if len(batch) == size:
                yield batch
                batch = []
    if batch:
        yield batch


def run_hash(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    Path(args.private).mkdir(parents=True, exist_ok=True)
    hashes, sites, stats = [], [], Counter()
    seen_sample = {}
    with Pool(args.workers) as pool:
        for n, (h, s, sample, st) in enumerate(pool.imap(work, batches(sys.stdin.buffer), chunksize=4)):
            hashes.append(h)
            sites.append(s)
            stats.update(st)
            for item in sample:
                seen_sample.setdefault(item["hash"], item)
            if n % 500 == 0:
                print(json.dumps({"corpus": args.lang, "documents": stats["documents"], "sentences": stats["sentences"]}),
                      flush=True)
    h = np.concatenate(hashes) if hashes else np.zeros(0, np.uint64)
    s = np.concatenate(sites) if sites else np.zeros(0, np.uint32)
    del hashes, sites
    order = np.lexsort((s, h))
    h, s = h[order], s[order]
    del order
    first = np.r_[True, h[1:] != h[:-1]]
    unique = h[first]
    starts = np.flatnonzero(first)
    count = np.diff(np.r_[starts, len(h)])
    new_site = first | np.r_[True, s[1:] != s[:-1]]
    site_count = np.add.reduceat(new_site.astype(np.int64), starts) if len(h) else np.zeros(0, np.int64)
    np.save(out / f"{args.lang}-hash.npy", unique)
    np.save(out / f"{args.lang}-count.npy", np.minimum(count, COUNT_MAX).astype(np.uint16))
    np.save(out / f"{args.lang}-sites.npy", np.minimum(site_count, COUNT_MAX).astype(np.uint16))
    with gzip.open(Path(args.private) / f"{args.lang}-sample.jsonl.gz", "wt", encoding="utf-8") as f:
        for item in seen_sample.values():
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    summary = {"corpus": args.lang, **stats, "distinct sentences": int(len(unique)),
               "sentences on 2+ sites": int((site_count >= 2).sum()), "sample sentences": len(seen_sample)}
    (out / f"{args.lang}-stats.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


SITE_BANDS = [(1, 1), (2, 4), (5, 19), (20, 199), (200, COUNT_MAX)]
band_name = lambda lo, hi: f"{lo}" if lo == hi else (f"{lo}+" if hi == COUNT_MAX else f"{lo}-{hi}")


def run_intersect(args):
    d, out = Path(args.dir), Path(args.out)
    Path(args.private).mkdir(parents=True, exist_ok=True)
    corpora = {}
    for lang in args.corpora:
        corpora[lang] = {k: np.load(d / f"{lang}-{k}.npy") for k in ("hash", "count", "sites")}
    summary = {"corpora": {l: json.loads((d / f"{l}-stats.json").read_text()) for l in args.corpora}, "pairs": {}}
    langs = list(corpora)
    pair_index = {}
    for i, a in enumerate(langs):
        for b in langs[i + 1:]:
            _, ia, ib = np.intersect1d(corpora[a]["hash"], corpora[b]["hash"], assume_unique=True, return_indices=True)
            pair_index[a, b] = (ia, ib)
            sa, sb = corpora[a]["sites"][ia].astype(int), corpora[b]["sites"][ib].astype(int)
            least = np.minimum(sa, sb)
            bands = {band_name(lo, hi): int(((least >= lo) & (least <= hi)).sum()) for lo, hi in SITE_BANDS}
            summary["pairs"][f"{a}+{b}"] = {
                "shared distinct sentences": int(len(ia)),
                f"share of {a} distinct sentences": round(len(ia) / max(1, len(corpora[a]["hash"])), 6),
                f"share of {b} distinct sentences": round(len(ib) / max(1, len(corpora[b]["hash"])), 6),
                "by sites in the corpus where it is rarer": bands,
                "on 2-199 sites in both": int(((least >= 2) & (np.maximum(sa, sb) < 200)).sum()),
            }
    # Sentences in three or four corpora
    every = None
    for lang in langs:
        every = corpora[lang]["hash"] if every is None else np.intersect1d(every, corpora[lang]["hash"], assume_unique=True)
    summary["in all corpora"] = int(len(every))
    # Samples: the same 1-in-1,000 sentences in every corpus, with where else they occur
    samples = []
    for lang in langs:
        path = Path(args.samples) / f"{lang}-sample.jsonl.gz"
        if not path.exists():
            continue
        for line in gzip.open(path, "rt", encoding="utf-8"):
            item = json.loads(line)
            h = np.uint64(item["hash"])
            found = {}
            for other in langs:
                c = corpora[other]
                k = np.searchsorted(c["hash"], h)
                if k < len(c["hash"]) and c["hash"][k] == h:
                    found[other] = {"count": int(c["count"][k]), "sites": int(c["sites"][k])}
            if len(found) > 1 and min(found) == lang:          # each shared sentence once
                samples.append({"text": item["text"], "first_seen_in": lang, "domain": item["domain"],
                                "genre": item["genre"], "corpora": found})
    with gzip.open(Path(args.private) / "shared-sample.jsonl.gz", "wt", encoding="utf-8") as f:
        for item in samples:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    summary["shared sample sentences"] = len(samples)
    summary["shared sample by corpora"] = dict(Counter("+".join(sorted(s["corpora"])) for s in samples).most_common())
    # Our test sentences
    if args.tests:
        import pandas as pd
        rows = pd.read_parquet(args.tests)
        found_rows, tally = [], {}
        for row_id, text, label in zip(rows["id"], rows["text"], rows["label"]):
            parts = sentences(text) or [normalise(text)]
            hs = np.array([sentence_hash(s) for s in parts], dtype=np.uint64)
            whole = np.uint64(sentence_hash(normalise(text)))
            item = {"id": row_id, "label": label, "sentences": len(parts)}
            for lang in langs:
                c = corpora[lang]["hash"]
                k = np.searchsorted(c, hs)
                hit = (k < len(c)) & (c[np.minimum(k, len(c) - 1)] == hs)
                kw = np.searchsorted(c, whole)
                item[f"{lang}_sentences_found"] = int(hit.sum())
                item[f"{lang}_sites"] = int(corpora[lang]["sites"][np.minimum(k, len(c) - 1)][hit].max()) if hit.any() else 0
                item[f"{lang}_whole"] = bool(kw < len(c) and c[min(kw, len(c) - 1)] == whole)
            found_rows.append(item)
        table = pd.DataFrame(found_rows)
        table.to_parquet(Path(args.private) / "test-lookup.parquet", index=False)
        for label, group in table.groupby("label"):
            tally[label] = {"rows": len(group), **{
                f"a sentence found in {lang}": round(float((group[f"{lang}_sentences_found"] > 0).mean()), 4)
                for lang in langs}, **{
                f"every sentence found in {lang}": round(float((group[f"{lang}_sentences_found"] == group["sentences"]).mean()), 4)
                for lang in langs}}
        summary["our test rows"] = tally
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


WANTED = np.zeros(0, np.uint64)


def set_wanted(values):
    global WANTED
    WANTED = values


def is_wanted(h: int) -> bool:
    k = int(np.searchsorted(WANTED, np.uint64(h)))
    return k < len(WANTED) and int(WANTED[k]) == h


def pick(lines: list[bytes]):
    found = {}
    documents = 0
    for line in lines:
        try:
            doc = json.loads(line)
            text = doc["text"]
        except (ValueError, KeyError, TypeError):
            continue
        documents += 1
        for s in sentences(text):
            h = sentence_hash(s)
            if h not in found and is_wanted(h):
                found[h] = {"hash": h, "text": s, "domain": doc.get("domain"), "genre": doc.get("genre")}
    return documents, found


def run_extract(args):
    d, out = Path(args.dir), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    Path(args.private).mkdir(parents=True, exist_ok=True)
    load = lambda lang, what: np.load(d / f"{lang}-{what}.npy")
    between = lambda x: (x >= args.min_sites) & (x <= args.max_sites)
    base = load(args.base, "hash")[between(load(args.base, "sites"))]
    chosen = [np.intersect1d(base, load(o, "hash")[between(load(o, "sites"))], assume_unique=True) for o in args.others]
    set_wanted(np.unique(np.concatenate(chosen)))
    sites = {}
    for lang in [args.base, *args.others, *args.also]:       # number of sites of each wanted sentence, 0 when absent
        h, n = load(lang, "hash"), load(lang, "sites")
        k = np.minimum(np.searchsorted(h, WANTED), len(h) - 1)
        sites[lang] = np.where(h[k] == WANTED, n[k], 0).astype(int)
        del h, n
    print(json.dumps({"wanted": len(WANTED)}), flush=True)
    found, documents = {}, 0
    with Pool(args.workers, initializer=set_wanted, initargs=(WANTED,)) as pool:
        for n, (count, part) in enumerate(pool.imap(pick, batches(sys.stdin.buffer), chunksize=4)):
            documents += count
            for h, item in part.items():
                found.setdefault(h, item)
            if n % 500 == 0:
                print(json.dumps({"documents": documents, "found": len(found)}), flush=True)
    with gzip.open(Path(args.private) / "shared-sentences.jsonl.gz", "wt", encoding="utf-8") as f:
        for i, h in enumerate(WANTED.tolist()):
            if h in found:
                f.write(json.dumps({**found[h], "sites": {l: int(v[i]) for l, v in sites.items()}}, ensure_ascii=False) + "\n")
    summary = {"documents": documents, "wanted": len(WANTED), "found": len(found),
               **{f"{args.base}+{o}": len(c) for o, c in zip(args.others, chosen)},
               "in every one of them": int(len(set.intersection(*[set(c.tolist()) for c in chosen])))}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))
    if len(found) != len(WANTED):
        sys.exit(f"{len(WANTED) - len(found)} wanted sentences not found: the stream was cut short")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    h = sub.add_parser("hash")
    h.add_argument("--lang", required=True)
    h.add_argument("--out", required=True, help="folder for the hash files and counts (no text)")
    h.add_argument("--private", required=True, help="folder for the sample texts (to be encrypted)")
    h.add_argument("--workers", type=int, default=4)
    i = sub.add_parser("intersect")
    i.add_argument("--corpora", nargs="+", required=True)
    i.add_argument("--dir", required=True, help="folder with every corpus's hash files")
    i.add_argument("--samples", required=True, help="folder with every corpus's sample texts")
    i.add_argument("--private", required=True, help="folder for texts and per-row results (to be encrypted)")
    i.add_argument("--tests", help="Parquet of id, text, label (hr, bs, sr)")
    i.add_argument("--out", required=True)
    e = sub.add_parser("extract")
    e.add_argument("--base", default="hr", help="corpus read on stdin")
    e.add_argument("--others", nargs="+", default=["bs", "sr"])
    e.add_argument("--also", nargs="*", default=[], help="corpora whose site counts are only recorded")
    e.add_argument("--dir", required=True, help="folder with every corpus's hash files")
    e.add_argument("--min-sites", type=int, default=2)
    e.add_argument("--max-sites", type=int, default=199)
    e.add_argument("--private", required=True, help="folder for the sentences (to be encrypted)")
    e.add_argument("--out", required=True)
    e.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    {"hash": run_hash, "intersect": run_intersect, "extract": run_extract}[args.mode](args)


if __name__ == "__main__":
    main()
