#!/usr/bin/env python3
"""Varied Croatian, Bosnian or Serbian sentences from CLASSLA-web 2.0 (CC0), by genre and topic.

Reads one corpus on stdin and keeps, for each genre x topic, up to --cell sentences: at most 2 per page
and --site per site in a cell, chosen by hash, so a rerun gives the same ones. Only sites of the
national domain (.hr, .ba, .rs) count: the corpora assign generic domains by a classifier, and those
hold many machine-translated shops. exyu_rows.py --varied then takes the same number per cell in
each language, so that neither genre nor topic tells the language.
"""
import argparse, collections, hashlib, heapq, json, sys, zlib
from multiprocessing import Pool
from threading import BoundedSemaphore
from pathlib import Path
import pyarrow as pa, pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
from classla_shared import batches, sentences

TLD = {"hr": "hr", "bs": "ba", "sr": "rs"}
CYRILLIC_TLD = {"sr": "срб"}


def rank(s: str) -> int:
    return int.from_bytes(hashlib.blake2b(s.encode(), digest_size=8).digest(), "big")


def pages(job):
    lines, language, every, without = job
    out, count = [], collections.Counter()
    for line in lines:
        # A cheap choice of pages before the costly parsing of the text.
        if zlib.crc32(line[:60]) % every:
            continue
        r = json.loads(line); count["pages read"] += 1
        if r.get("tld") not in (TLD[language], CYRILLIC_TLD.get(language)):
            count["generic domain"] += 1; continue
        if r["genre"] in ("Other", "Mix") or r["topic"] == "Mix":
            count["mixed genre or topic"] += 1; continue
        if r["genre"] in without:
            count["genre left out"] += 1; continue
        found = sorted((rank(s), s) for s in set(sentences(r["text"])))[:2]
        out += [(k, s, r["genre"], r["topic"], r["domain"]) for k, s in found]
    return out, count


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--language", choices=TLD, required=True)
    p.add_argument("--every", type=int, default=1, help="read one page in N")
    p.add_argument("--cell", type=int, default=2000)
    p.add_argument("--site", type=int, default=40)
    p.add_argument("--without", nargs="*", default=[], help="genres to leave out")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    cells = collections.defaultdict(lambda: collections.defaultdict(list))      # cell -> site -> the lowest ranks
    count = collections.Counter()
    room = BoundedSemaphore(3 * a.workers)          # the pool would otherwise read the whole stream into memory

    def jobs():
        for b in batches(sys.stdin.buffer, 1000):
            room.acquire()
            yield b, a.language, a.every, a.without

    with Pool(a.workers) as pool:
        for found, c in pool.imap_unordered(pages, jobs()):
            room.release()
            count.update(c)
            for k, s, genre, topic, site in found:
                heap = cells[genre, topic][site]
                if len(heap) < a.site: heapq.heappush(heap, (-k, s))
                elif -k > heap[0][0]: heapq.heapreplace(heap, (-k, s))
    rows, seen = [], set()
    for (genre, topic), sites in sorted(cells.items()):
        for k, s, site in sorted((-k, s, site) for site, heap in sites.items() for k, s in heap)[:a.cell]:
            if s not in seen:
                seen.add(s); rows.append((s, a.language, genre, topic, site))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table(dict(zip(("text", "language", "genre", "topic", "site"), map(list, zip(*rows))))), a.output, compression="zstd")
    print(json.dumps({"language": a.language, **count, "rows": len(rows), "sites": len({r[4] for r in rows}), "cells": len(cells),
                      "by genre": dict(collections.Counter(r[2] for r in rows).most_common())}))


if __name__ == "__main__":
    main()
