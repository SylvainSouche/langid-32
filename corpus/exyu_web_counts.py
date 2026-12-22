#!/usr/bin/env python3
"""Word counts of one CLASSLA-web 2.0 corpus (CC0) read on stdin: word -> [occurrences, sites].

Only Latin-script pages of the given national domain, each distinct paragraph once, and at most
--site-words words per site, so that no single site sets a word's frequency. Used for Montenegrin, which
has no ParlaMint corpus, and to check on the web what the parliaments say of Bosnian.
"""
import argparse, collections, json, pickle, re, sys, zlib
from multiprocessing import Pool
from pathlib import Path
from threading import BoundedSemaphore

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
from classla_shared import batches

WORD = re.compile(r"[^\W\d_]+")


def read(job):
    lines, tld, every = job
    out, n = collections.defaultdict(list), 0
    for line in lines:
        if zlib.crc32(line[:60]) % every: continue
        r = json.loads(line)
        if r.get("tld") != tld or r.get("script") != "Latin": continue
        n += 1
        out[r["domain"]] += [(zlib.crc32(p.encode()), collections.Counter(WORD.findall(p.lower()))) for p in set(r["text"].split("\n")) if len(p) >= 40]
    return dict(out), n


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tld", required=True)
    p.add_argument("--every", type=int, default=1)
    p.add_argument("--site-words", type=int, default=1_000_000)
    p.add_argument("--skip-sites", type=Path, help="one site per line: mostly in another language")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    skip = set(a.skip_sites.read_text().split()) if a.skip_sites else set()
    seen, used, count, sites, pages = set(), collections.Counter(), collections.Counter(), collections.defaultdict(set), 0
    room = BoundedSemaphore(3 * a.workers)

    def jobs():
        for b in batches(sys.stdin.buffer, 500):
            room.acquire(); yield b, a.tld, a.every

    with Pool(a.workers) as pool:
        for found, n in pool.imap_unordered(read, jobs()):
            room.release(); pages += n
            for site, paragraphs in found.items():
                if site in skip: continue
                for h, c in paragraphs:
                    if h in seen or used[site] >= a.site_words: continue
                    seen.add(h); used[site] += c.total(); count.update(c)
                    for w in c:
                        if len(sites[w]) < 50: sites[w].add(site)
    a.output.write_bytes(pickle.dumps({w: (k, len(sites[w])) for w, k in count.items() if k >= 2}))
    print(json.dumps({"pages": pages, "sites": len(used), "words": count.total(), "distinct": len(count), "largest sites": used.most_common(8)}))


if __name__ == "__main__":
    main()
