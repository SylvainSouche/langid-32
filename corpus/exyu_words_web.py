#!/usr/bin/env python3
"""Checks the word lists on national websites and adds Montenegrin (words-2.json -> words-3.json).

Inputs: word counts of the four national domains in CLASSLA-web 2.0 (exyu_web_counts.py, CC0), the
parliament counts and lexicons cached by exyu_words_complete.py, and the Montenegrin dictionary's words.
A language "rarely uses" a word when it is at least 5 times rarer there than on the sites of the
languages the word fits, although 10 or more occurrences were expected.

1. English words are removed: at least 5 times more frequent in English text than in any of the parliaments
   and websites, and absent from the Bosnian and Montenegrin dictionaries.
2. A word closed to Bosnian is opened to it unless .ba sites rarely use it. Closures between Croatian and
   Serbian stay: two sources already agree on them.
3. Gaps. An unlisted common word is added when .hr or .ba or .rs sites make at least 10 times less use of it,
   and that country's parliament does not contradict it. Frequency alone would add topics (kanton, dzamija),
   so the word must have a counterpart: a spelling one or two letters away, of similar frequency, that the
   left-out language prefers (djelimicno / djelomicno). Names and national institutions stay out.
   Pairs in e / je, ije and evro / euro follow the rule of exyu_words_complete.py, on the websites. The names
   of the months are added from the standards themselves: sijecanj is Croatian, januar the three others'.
4. Montenegrin. A listed word fits it if its dictionary has the word, or unless .me sites rarely use it.
   Words of its dictionary or with s/z acute that the other three hardly use (sjutra) fit Montenegrin only,
   again when a more common counterpart exists (sutra), which place names lack.
"""
import argparse, collections, json, pickle, re, sys
from pathlib import Path
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exyu_dictionary import TOPIC, WORD
from exyu_words_complete import dictionary_text, euro, ijekavian

ORDER, FEWER = ("hr", "bs", "sr", "me"), 5
# Croatian months, less the forms with another common meaning (svibanj has none; lipa, trava, rujna do).
CROATIAN_MONTHS = ("siječanj siječnja siječnju veljača veljače veljači veljaču ožujak ožujka ožujku travanj travnja travnju svibanj svibnja svibnju "
                   "lipanj lipnja lipnju srpanj srpnja srpnju kolovoz kolovoza kolovozu listopad listopada listopadu studenoga prosinac prosinca prosincu").split()
OTHER_MONTHS = ("januar januara januaru februar februara februaru septembar septembra septembru oktobar oktobra oktobru "
                "novembar novembra novembru decembar decembra decembru").split()


PLACE = re.compile(r"[sčš]k(?:[iaoeu]|o[gmj]|oga|om[eu]|i[mh]|ima)$")      # zenicki, paski: two letters are not enough


def cuts(w):
    """The word with none, one or two letters removed: words sharing a cut are close in spelling."""
    one = {w[:i] + w[i + 1:] for i in range(len(w))}
    return {w} | one | ({x[:i] + x[i + 1:] for x in one for i in range(len(x))} if len(w) >= 7 else set())


def close(a, b):
    """Edit distance of at most 1; 2 from seven letters on, with the same first letter."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        last, row = row, [i]
        for j, y in enumerate(b, 1): row.append(min(last[j] + 1, row[-1] + 1, last[j - 1] + (x != y)))
    two = min(len(a), len(b)) >= 7 and a[0] == b[0] and not PLACE.search(a) and not PLACE.search(b)
    return row[-1] <= (2 if two else 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--folder", type=Path, required=True, help="words-2.json and counts-2.pkl")
    p.add_argument("--web", type=Path, required=True, help="hr.pkl bs.pkl sr.pkl cnr.pkl montenegrin-dictionary.txt")
    p.add_argument("--bosnian", type=Path, required=True)
    p.add_argument("--english", type=Path, required=True, help="parquet with a sentence column")
    a = p.parse_args()
    web = {l: pickle.loads((a.web / f"{f}.pkl").read_bytes()) for l, f in zip(ORDER, ("hr", "bs", "sr", "cnr"))}
    size = {l: sum(v[0] for v in c.values()) for l, c in web.items()}
    parliament, lex = pickle.loads((a.folder / "counts-2.pkl").read_bytes())
    psize = {l: sum(c.values()) for l, c in parliament.items()}
    names = lex["hr"][1] | lex["sr"][1]
    montenegrin = set((a.web / "montenegrin-dictionary.txt").read_text().split())
    bosnian = dictionary_text(a.bosnian)
    english = collections.Counter(w for t in pq.read_table(a.english, columns=["sentence"])["sentence"].to_pylist() for w in WORD.findall(t.lower()))
    esize = english.total()
    count = lambda w, l: web[l].get(w, (0, 0))[0]
    rate = lambda w, l: count(w, l) / size[l]
    prate = lambda w, l: parliament[l].get(w, 0) / psize[l]

    def rare(w, l, fits, fewer=FEWER):
        """True, False, or None when the word is too rare everywhere to tell."""
        top = max(rate(w, x) for x in fits if x != l)
        return None if top * size[l] < 10 else rate(w, l) * fewer <= top

    old = {w: frozenset(v.split("+")) for w, v in json.loads((a.folder / "words-2.json").read_text()).items()}
    new, log, report, pairs = {}, {}, collections.Counter(), {}

    def note(w, why, fits):
        log[w] = ("+".join(l for l in ORDER if l in old.get(w, ())) or None, "+".join(l for l in ORDER if l in fits) or None, why)
        report[why] += 1

    for w, fits in old.items():
        e = english[w] / esize
        if english[w] >= 2 and w not in montenegrin and not bosnian[w] and e >= FEWER * max(max(rate(w, l) for l in ORDER), max(prate(w, l) for l in parliament)):
            note(w, "1. English word removed", ()); continue
        if "bs" not in fits and rare(w, "bs", fits) is False and web["bs"][w][1] >= 10:
            fits = fits | {"bs"}; note(w, "2. opened to Bosnian", fits)
        new[w] = fits
    three, found = ("hr", "bs", "sr"), {}
    # The spelling pairs of exyu_words_complete.py, now also from the websites: each side prefers its own form.
    for w, (k, sites) in web["sr"].items():
        if len(w) < 4 or k < 20 or sites < 10 or TOPIC.search(w): continue
        for make, second in ((ijekavian, {"hr", "bs"}), (euro, {"hr"})):
            for t in make(w):
                # A name by the lexicon of its own language: hrLex knows deca and cena only as surnames.
                if count(t, "hr") < 20 or web["hr"][t][1] < 10 or w in lex["sr"][1] or t in lex["hr"][1]: continue
                prefers = lambda f, n: f(w, "sr") >= n * f(t, "sr") and f(t, "hr") >= n * f(w, "hr")
                if not prefers(rate, 20) and not (min(parliament["sr"].get(w, 0), parliament["hr"].get(t, 0)) >= 10 and prefers(prate, 20) and prefers(rate, FEWER)): continue
                first = {"sr"} if make is ijekavian else {"bs", "sr"}
                if make is ijekavian and rate(w, "bs") * FEWER > rate(t, "bs"): continue      # Bosnian uses both
                for x, fits in ((w, first), (t, second)):
                    if x not in new: new[x] = frozenset(fits); pairs[x] = t if x == w else w; note(x, "3. e / (i)je pair on websites", fits)
    for w in set().union(*(web[l] for l in three)):
        if w in new or w in old or len(w) < 5 or w in names or TOPIC.search(w) or max(web[l].get(w, (0, 0))[1] for l in three) < 50: continue
        out = {l for l in three if rare(w, l, three, 10) and prate(w, l) * FEWER <= max(prate(w, x) for x in three if x != l)}
        if out and out != {"bs"} and max(lex["hr"][0][w], lex["sr"][0][w]) > 0: found[w] = frozenset(three) - out
    near = collections.defaultdict(set)
    for w in {*found, *(w for w in old if len(w) >= 5)}:
        for c in cuts(w): near[c].add(w)
    top = lambda w: max(rate(w, l) for l in three)
    for w, fits in found.items():
        for v in set().union(*(near[c] for c in cuts(w))) - {w}:
            other = found.get(v) or old[v]
            if not other & fits <= {"bs"} or not (set(three) - fits) <= other: continue
            if close(w, v) and top(v) * FEWER >= top(w) and top(w) * FEWER >= top(v):
                new[w] = fits; pairs[w] = v; note(w, "3. gap filled", fits); break
    for months, fits in ((CROATIAN_MONTHS, {"hr"}), (OTHER_MONTHS, {"bs", "sr"})):
        for w in months:
            if new.get(w) != fits: new[w] = frozenset(fits); note(w, "3. month", fits)
    for w, fits in list(new.items()):
        if w in montenegrin or not rare(w, "me", fits): new[w] = fits | {"me"}
    common = collections.defaultdict(set)
    alone = [w for w, (k, sites) in web["me"].items() if w not in new and w not in names and len(w) >= 5 and k >= 20 and sites >= 5
             and (w in montenegrin or re.search("[śź]", w)) and not TOPIC.search(w)
             and all(rate(w, l) * 20 <= rate(w, "me") and prate(w, l) * 20 <= rate(w, "me") for l in three)]
    wanted = {c: w for w in alone for c in cuts(w)}
    for v in web["me"]:
        if top(v) > 0 and len(v) >= 4:
            for c in cuts(v) & wanted.keys(): common[c].add(v)
    for w in alone:
        v = next((v for c in cuts(w) for v in common[c] if v != w and rate(v, "me") >= rate(w, "me") / 2 and top(v) >= rate(w, "me") and close(w, v)), None)
        if v: new[w] = frozenset({"me"}); pairs[w] = v; note(w, "4. Montenegrin only", new[w])
    show = {w: "+".join(l for l in ORDER if l in f) for w, f in sorted(new.items())}
    (a.folder / "words-3.json").write_text(json.dumps(show, ensure_ascii=False, indent=0))
    (a.folder / "words-3-changes.json").write_text(json.dumps({w: [*v, pairs.get(w)] for w, v in log.items()}, ensure_ascii=False, indent=0))
    print(json.dumps({"web words": size, "before": len(old), "after": len(new), "by group": collections.Counter(show.values()), "changes": report}, indent=1))


if __name__ == "__main__":
    main()
