#!/usr/bin/env python3
"""Words that rule out Croatian, Bosnian or Serbian, from their parliaments and the hrLex/srLex lexicons.

A word is listed with the languages it fits ("bs+sr" for uslov). A language is ruled out when the word is
at least 20 times rarer in its parliament than in the one where it is most frequent, although 10 or more
occurrences were expected; between Croatian and Serbian, the web frequencies of hrLex and srLex (CC BY-SA
4.0) must agree. Bosnian is counted on speeches of Bosniak-party members only: the transcripts keep each
speaker's language. Names and words of national institutions are left out, and so are words whose only
finding is that they are rarer in Bosnia: that corpus is 18 times smaller.
"""
import argparse, collections, gzip, json, re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pyarrow.parquet as pq

WORD = re.compile(r"[^\W\d_]+")
TOPIC = re.compile(r"^(?:hrvat|srb|srp|bosn|bosan|bošnj|herceg|crnog|zagreb|beograd|sarajev|kun[aeiou]?m?a?$|dinar|entitet"
                   r"|sabor|vojvod|kosov|republik|konvertibiln)")
SIDES = {"hr": ("HDZ", "HSP", "HSS", "HNS", "NHI"), "sr": ("SNSD", "SDS", "PDP", "DNS", "SRS", "SP"),
         "bs": ("SDA", "SBB", "SBIH", "BPS", "ASDA", "A_SDA", "NIP")}
LANGUAGES, COUNTRY = ("hr", "bs", "sr"), {"hr": "HR", "bs": "BA", "sr": "RS"}


def speaker_sides(persons: dict) -> dict[str, str | None]:
    """Bosnian speakers -> hr, bs or sr by party; None when unknown or of several sides."""
    out = {}
    for who, refs in persons.items():
        names = [r.get("ref", "").split(".", 1)[-1].upper().lstrip("#") for r in refs]
        sides = [l for l, group in SIDES.items() if any(n == g or n.startswith(g + "_") for n in names for g in group)]
        out[who] = sides[0] if len(sides) == 1 else None
    return out


def count_words(folder: Path, language: str):
    sides = speaker_sides(json.loads((folder / "BA-persons.json").read_text())) if language == "bs" else None
    n, files = collections.Counter(), collections.defaultdict(set)
    for b in pq.ParquetFile(folder / f"{COUNTRY[language]}.parquet").iter_batches(columns=["file", "speaker", "text"], batch_size=100_000):
        for f, who, t in zip(*(c.to_pylist() for c in b.columns)):
            if sides is not None and sides.get(who) != "bs":
                continue
            for w in WORD.findall(t.lower()):
                n[w] += 1
                if len(files[w]) < 20:
                    files[w].add(f)
    return {w: (k, len(files[w])) for w, k in n.items()}


def lexicon(path: Path):
    """Word -> web frequency per 1,000 words, and the words that are mostly proper names."""
    n, proper = collections.Counter(), collections.Counter()
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) >= 8:
                n[p[0].lower()] += float(p[7])
                if p[4] == "PROPN":
                    proper[p[0].lower()] += float(p[7]) + 1e-9
    return n, {w for w, v in proper.items() if v >= .5 * n[w]}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--folder", type=Path, required=True, help="output of exyu_parliaments.py, with hrLex_v1.3.gz and srLex_v1.3.gz")
    a = p.parse_args()
    with ProcessPoolExecutor(5) as ex:
        counts = {l: ex.submit(count_words, a.folder, l) for l in LANGUAGES}
        lex = {l: ex.submit(lexicon, a.folder / f"{l}Lex_v1.3.gz") for l in ("hr", "sr")}
        counts = {l: f.result() for l, f in counts.items()}
        lex = {l: f.result() for l, f in lex.items()}
    web, names = {l: v[0] for l, v in lex.items()}, lex["hr"][1] | lex["sr"][1]
    total = {l: sum(k for k, _ in v.values()) for l, v in counts.items()}
    words, skipped = {}, collections.Counter()
    for w in sorted(set().union(*counts.values())):
        rate = {l: counts[l].get(w, (0, 0))[0] / total[l] for l in LANGUAGES}
        top = max(rate, key=rate.get)
        if len(w) < 2 or counts[top].get(w, (0, 0))[1] < 20:
            continue
        if w in names or TOPIC.search(w):
            skipped["name or topic"] += 1; continue
        out = set()
        for l in LANGUAGES:
            if l == top or rate[top] * total[l] < 10 or rate[l] * 20 > rate[top]:
                continue
            if l != "bs":
                there, here = web["hr" if l == "sr" else "sr"][w], web[l][w]
                if not (there >= .001 and there >= 5 * here):
                    skipped["web lexicons do not agree"] += 1; continue
            out.add(l)
        if out == {"bs"}:
            skipped["only rarer in Bosnia"] += 1
        elif out:
            words[w] = "+".join(l for l in LANGUAGES if l not in out)
    (a.folder / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=0))
    print(json.dumps({"words read": total, "listed": len(words), **collections.Counter(words.values()), "left out": skipped}, indent=1))


if __name__ == "__main__":
    main()
