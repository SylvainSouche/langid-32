#!/usr/bin/env python3
"""Corrects and completes the word lists of exyu_dictionary.py (words.json -> words-2.json).

1. Spelling pairs. Serbian writes e where Croatian and Bosnian write je or ije (ovde/ovdje, reka/rijeka),
   and evro- where Croatian writes euro-. A pair counts when each side of it prefers its own form at least
   20 times in the parliaments. The e form then fits Serbian only and the (i)je form Croatian and Bosnian,
   unless Bosnian speakers and the Bosnian dictionary do use the e form (at least a fifth as often). The
   first lists allowed such words in Bosnian because its parliament is too small to rule out a rare word.
2. Wiktionary. A form tagged for one or two of the languages is added when our counts confirm each
   language it leaves out: at least 5 times rarer, with 5 or more occurrences expected.
Proper names stay out, except names of countries and peoples and names with both spellings (Nemacka/Njemacka).
An earlier finding is never loosened: only a word that was still allowed in Bosnian can change.
Bosnian evidence: Bosniak-party speeches, and the entries of Rjecnik bosanskog jezika (Institut za jezik,
Sarajevo) and the Bosnian prose in Sag69/bosnian-dataset (MIT).
"""
import argparse, collections, json, pickle, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from exyu_dictionary import LANGUAGES, TOPIC, WORD, count_words, lexicon


# Countries and peoples whose names differ between the standards; no other proper name comes from Wiktionary.
COUNTRIES = re.compile(r"^(?:špan|španj|rumun|grčk|mađar|a[vf]ganistan|holand|nizozem|švajcar|švicar|poljs|belorus|bjelorus|kip[ar]r"
                       r"|češk|slovač|sloven|a[lt]žir|izrael|libij|tunis|cipar|norve|dansk|finsk|irsk|škot|engles|francu|itali|talij)")


# Tagged Croatian for one word, but also a form of the Bosnian and Serbian one (kvalitet, arhitekta).
SHARED_FORMS = {"kvalitete", "arhitekata"}


def ijekavian(w: str):
    """Possible (i)jekavian spellings of an ekavian word: one e becomes je or ije, le/ne lje/nje."""
    for m in re.finditer("e", w):
        i = m.start()
        for r in ("je", "ije"):
            yield w[:i] + r + w[i + 1:]


def euro(w: str):
    if w.startswith("evro"): yield "euro" + w[4:]


def dictionary_text(path: Path):
    n, seen = collections.Counter(), set()
    for line in path.open(encoding="utf-8"):
        r = json.loads(line)
        if r["type"] == "dictionary" or (r["type"] == "literary" and "translation" not in r["source"] and "glossary" not in r["source"]):
            if r["output"] not in seen:                     # the same passage serves several prompts
                seen.add(r["output"]); n.update(WORD.findall(r["output"].lower()))
    return n


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--folder", type=Path, required=True)
    p.add_argument("--bosnian", type=Path, required=True, help="ultimate_bosnian_dataset.jsonl")
    a = p.parse_args()
    cache = a.folder / "counts-2.pkl"
    if cache.exists():
        counts, lex = pickle.loads(cache.read_bytes())
    else:
        with ProcessPoolExecutor(3) as ex:
            counts = {l: ex.submit(count_words, a.folder, l) for l in LANGUAGES}
            lex = {l: ex.submit(lexicon, a.folder / f"{l}Lex_v1.3.gz") for l in ("hr", "sr")}
            counts = {l: {w: k for w, (k, _) in f.result().items()} for l, f in counts.items()}
            lex = {l: f.result() for l, f in lex.items()}
        cache.write_bytes(pickle.dumps((counts, lex)))
    book = dictionary_text(a.bosnian)
    bs = collections.Counter(counts["bs"]); bs.update(book)
    n = {"hr": collections.Counter(counts["hr"]), "bs": bs, "sr": collections.Counter(counts["sr"])}
    total = {l: sum(c.values()) for l, c in n.items()}
    old = json.loads((a.folder / "words.json").read_text()); new, report, log = dict(old), collections.Counter(), {}

    def put(w, fits, why):
        fits = "+".join(l for l in LANGUAGES if l in fits)
        if new.get(w) != fits:
            report[f"{why}: {'changed ' + old[w] if w in old else 'added'} -> {fits}"] += 1
            log[w] = (old.get(w), fits, why); new[w] = fits

    names = lex["hr"][1] | lex["sr"][1]
    paired = set()
    for w in list(n["sr"]):
        if len(w) < 3 or n["sr"][w] < 10: continue
        for make, bosnian_takes_second in ((ijekavian, True), (euro, False)):
            for t in make(w):
                if n["hr"][t] < 10 or n["sr"][w] < 20 * n["sr"][t] or n["hr"][t] < 20 * n["hr"][w]: continue
                if w in names and t not in names: continue          # Omera is not ekavian for omjera
                paired |= {w, t}
                first, second = n["bs"][w], n["bs"][t]
                if bosnian_takes_second:
                    both = first * 5 >= second and first >= 3
                    put(w, {"sr", "bs"} if both and old.get(w) != "sr" else {"sr"}, "e / (i)je")
                    if old.get(t) != "hr" and (second * 5 >= first or first < 10): put(t, {"hr", "bs"}, "e / (i)je")
                elif first + second >= 10:
                    put(w, {"sr", "bs"} if first * 5 >= second else {"sr"}, "evro / euro")
                    put(t, {"hr", "bs"} if second * 5 >= first else {"hr"}, "evro / euro")
    rate = lambda w, l: n[l][w] / total[l]
    for w, tag in json.loads((a.folder / "wiktionary-words.json").read_text()).items():
        fits = set(tag.split("+"))
        if w in new or w in paired or w in SHARED_FORMS or len(w) < 3 or TOPIC.search(w): continue
        if fits == {"bs"} or (w in names and not COUNTRIES.search(w)): report["wiktionary: name, or Bosnian only"] += 1; continue
        top = max(rate(w, l) for l in fits)
        if max(n[l][w] for l in fits) < 10: report["wiktionary: too rare"] += 1; continue
        out = {l for l in set(LANGUAGES) - fits if top * total[l] >= 5 and rate(w, l) * 5 <= top}
        if out and out != {"bs"}: put(w, set(LANGUAGES) - out, "wiktionary")
        else: report["wiktionary: not confirmed"] += 1
    (a.folder / "words-2.json").write_text(json.dumps(dict(sorted(new.items())), ensure_ascii=False, indent=0))
    (a.folder / "words-2-changes.json").write_text(json.dumps(log, ensure_ascii=False, indent=0))
    print(json.dumps({"words before": len(old), "after": len(new), **collections.Counter(new.values()), "Bosnian dictionary words read": sum(book.values()),
                      **dict(sorted(report.items()))}, indent=1))


if __name__ == "__main__":
    main()
