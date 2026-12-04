#!/usr/bin/env python3
"""Find full names and phone numbers in the langid-32 parquet files.

This scanner is also executed by the dedicated full-corpus GitHub Actions audit.

Only the standard library and pyarrow. First names alone are not reported.

Full names (Latin, Greek, Cyrillic scripts):
  1. Per language, learn which words are "proper-noun-like": words that,
     when they are not the first word of a sentence, are capitalized at
     least 90% of the time in that language's own corpus.
  2. A full name candidate is 2-3 such words in a row (particles like
     "de", "van", "von" allowed between them).
  3. The first word must be a given name: in that language's corpus it is
     followed by at least --min-surnames different surnames.
  4. Names found in many rows are usually public (politicians, places,
     brands); private people appear once or twice. By default only names
     seen in at most --max-rows rows are reported.
  Plus, for every script incl. Arabic and CJK: "my name is X Y" phrases.

Phone numbers: a phone keyword followed by a number, an international
+CC number, or a typical national grouping (06 12 34 56 78, 98 80 11 22,
012-3456-7890, ...) that is not a date, time, price or decimal.

Usage:
  python3 scripts/pii_scan.py out/languages -o pii_hits.csv
  python3 scripts/pii_scan.py out/languages --only fineweb2 --max-rows 1
"""
import argparse
import collections
import csv
import glob
import os
import re
import sys

import pyarrow.parquet as pq

WORD = re.compile(r"[^\W\d_][^\W\d_'’.-]*(?:[-'’][^\W\d_]+)*", re.UNICODE)
SENT_START = re.compile(r"(^|[.!?…:;\"«»„“(]\s*|\s[-–—]\s)$")
PARTICLES = {"de", "da", "di", "do", "dos", "das", "del", "della", "van", "von",
             "der", "den", "ter", "le", "la", "du", "af", "zu", "bin", "ibn",
             "mac", "ó", "ní", "nic", "mc", "y", "e"}
# Capitalized words that start names of things, not people.
NOT_PERSON = {"saint", "sankt", "san", "santa", "st", "new", "nueva", "nouvelle",
              "rue", "via", "avenue", "street", "university", "universität",
              "université", "universidad", "hotel", "club", "fc", "bank",
              "europe", "european", "united", "republic", "national"}

INTRO = re.compile(
    r"(?i)(?<!\w)(my name is|je m.appelle|ich heiße|ich heisse|mi chiamo|me llamo|"
    r"nazywam się|меня зовут|jag heter|mitt namn är|jeg heter|mitt navn er|"
    r"mijn naam is|ik heet|nimeni on|minun nimeni on|benim adım|adım|jmenuji se|"
    r"volám sa|zovem se|ime mi je|казвам се|με λένε|ονομάζομαι|o meu nome é|"
    r"chamo-me|eu me chamo|numele meu este|mă numesc|a nevem|mano vardas|"
    r"mani sauc|mu nimi on|minu nimi on|ég heiti|is mise|jisimni|ismi|"
    r"اسمي|我叫|我的名字是|私の名前は|僕の名前は|저는|제 이름은)\s+"
    r"([^\s,.!?;:]+)\s+([^\s,.!?;:]+)")

PHONE_KW = (r"(?:tel|tél|tlf|telefon\w*|telephone|phone|ph|mob|mobil\w*|gsm|cell|"
            r"handy|fax|whatsapp|puh|puhelin|sími|τηλ\w*|телефон\w*|тел|"
            r"☎|📞|电话|電話|전화|هاتف|جوال)")
PHONE_PATTERNS = [
    ("phone_kw", re.compile(r"(?i)(?<!\w)" + PHONE_KW + r"\.?\s*(?:nr\.?|no\.?|n°|:|\.)?\s*"
                            r"(\+?\(?\d[\d \t().\-/]{5,}\d)")),
    ("phone_intl", re.compile(r"(?<![\w+])(\+|00)(?:[1-9]\d{0,2})[ \t.\-]?\(?\d{1,4}\)?"
                              r"(?:[ \t.\-]?\d{2,4}){2,4}(?![\d.,])")),
    ("phone_grouped", re.compile(
        r"(?<![\d.,:/\-])(?:"
        r"0\d(?:[ .]\d{2}){4}"                 # FR 06 12 34 56 78
        r"|\d{2}(?: \d{2}){3}"                 # NO/DK 98 80 11 22
        r"|0\d{2,4}[ /\-]\d{3,4}[ \-]?\d{3,4}"  # DE/IT/ES 030 1234567, 0171-1234567
        r"|01\d-?\d{3,4}-?\d{4}"               # KR 010-1234-5678
        r"|1[3-9]\d{9}"                        # CN mobile
        r"|0[1-9]\d{8,9}"                      # 0612345678
        r")(?![\d.,:/\-]|\s?(?:€|eur|kr|zł|kč|ft|lei|лв|руб|%|km|kg|m²|ha))", re.I)),
]
DATE_LIKE = re.compile(r"^\d{1,4}([ ./-])\d{1,2}\1\d{2,4}$")


def load(path, only):
    for f in sorted(glob.glob(os.path.join(path, "*.parquet"))):
        t = pq.read_table(f, columns=["id", "lang", "sentence", "source"])
        for r in t.to_pylist():
            if not only or r["source"] in only:
                yield r


def is_cased(word):
    return word[:1].isupper() and word[:1] != word[:1].lower()


def name_candidates(sentence):
    """Yield (start, end, [words]) for runs of capitalized words."""
    toks = [(m.start(), m.end(), m.group()) for m in WORD.finditer(sentence)]
    i = 0
    while i < len(toks):
        if not is_cased(toks[i][2]):
            i += 1
            continue
        run = [toks[i]]
        j = i + 1
        while j < len(toks):
            gap = sentence[run[-1][1]:toks[j][0]]
            if gap not in (" ", " "):
                break
            w = toks[j][2]
            if is_cased(w):
                run.append(toks[j])
            elif w.lower() in PARTICLES and j + 1 < len(toks) and is_cased(toks[j + 1][2]):
                run.append(toks[j])
            else:
                break
            j += 1
        if len(run) >= 2:
            yield run
        i = j if j > i + 1 else i + 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", help="folder with <lang>.parquet files")
    ap.add_argument("-o", "--out", default="pii_hits.csv")
    ap.add_argument("--only", nargs="*", help="only these sources, e.g. fineweb2")
    ap.add_argument("--max-rows", type=int, default=2,
                    help="report a full name only if it occurs in at most N rows (default 2)")
    ap.add_argument("--min-surnames", type=int, default=5,
                    help="a first word counts as a given name if it is followed by at least N "
                         "different surnames in that language's corpus (default 5)")
    ap.add_argument("--min-cap", type=float, default=0.9,
                    help="share of mid-sentence occurrences a word must be capitalized")
    a = ap.parse_args()

    rows = list(load(a.path, set(a.only or [])))
    print(f"{len(rows)} rows", file=sys.stderr)

    # Pass 1: per-language capitalization statistics (mid-sentence only).
    cap = collections.defaultdict(collections.Counter)
    low = collections.defaultdict(collections.Counter)
    for r in rows:
        s, lang = r["sentence"], r["lang"]
        for m in WORD.finditer(s):
            w = m.group()
            if SENT_START.search(s[:m.start()]):
                continue
            (cap if is_cased(w) else low)[lang][w.lower()] += 1

    def proper(lang, w):
        k = w.lower()
        if k in NOT_PERSON or len(k) < 2 or w.isupper():
            return False
        c, l = cap[lang][k], low[lang][k]
        return c > 0 and c / (c + l) >= a.min_cap

    # Pass 2: learn given names. A given name is followed by many different
    # surnames ("Anna Berg", "Anna Lind", ...); "Palm Beach" or "Original-Bild"
    # are not. Names from "my name is X" phrases count too.
    successors = collections.defaultdict(set)
    for r in rows:
        s, lang = r["sentence"], r["lang"]
        for run in name_candidates(s):
            ws = [w for _, _, w in run if w.lower() not in PARTICLES]
            for x, y in zip(ws, ws[1:]):
                if proper(lang, x) and proper(lang, y):
                    successors[(lang, x.lower())].add(y.lower())
        m = INTRO.search(s)
        if m:
            successors[(lang, m.group(2).lower())].update(range(a.min_surnames))

    def given(lang, w):
        return len(successors.get((lang, w.lower()), ())) >= a.min_surnames

    # Pass 3: candidates.
    hits = []
    name_rows = collections.defaultdict(set)
    for r in rows:
        s, lang = r["sentence"], r["lang"]
        for run in name_candidates(s):
            words = [w for _, _, w in run]
            core = [w for w in words if w.lower() not in PARTICLES]
            # Start at the first given name ("Today John Smith", "Minister Anna Berg").
            while core and not given(lang, core[0]):
                core = core[1:]
            if len(core) < 2 or len(core) > 4 or not all(proper(lang, w) for w in core):
                continue
            name = " ".join(core)
            name_rows[(lang, name)].add(r["id"])
            hits.append(("full_name", r, name, s.find(core[0])))
        m = INTRO.search(s)
        if m:
            second = m.group(3)
            # "my name is Anna and ..." is a first name only.
            if second[:1].isupper() or not second[:1].isalpha() or lang in ("ar", "zh", "ja", "ko"):
                hits.append(("intro", r, f"{m.group(2)} {second}", m.start()))
        for kind, p in PHONE_PATTERNS:
            for pm in p.finditer(s):
                num = pm.group(pm.lastindex or 0) if kind == "phone_kw" else pm.group()
                digits = re.sub(r"\D", "", num)
                if not 7 <= len(digits) <= 15 or DATE_LIKE.match(num.strip()):
                    continue
                hits.append((kind, r, num.strip(), pm.start()))
                break

    n = 0
    seen = set()
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["kind", "id", "lang", "source", "match", "rows_with_match", "context"])
        for kind, r, match, pos in hits:
            freq = len(name_rows.get((r["lang"], match), ())) if kind == "full_name" else ""
            if kind == "full_name" and freq > a.max_rows:
                continue
            key = (kind, r["id"], match)
            if key in seen:
                continue
            seen.add(key)
            s = r["sentence"]
            ctx = s[max(0, pos - 80):pos + len(match) + 80].replace("\n", " ")
            wr.writerow([kind, r["id"], r["lang"], r["source"], match, freq, ctx])
            n += 1
    print(f"{n} hits -> {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
