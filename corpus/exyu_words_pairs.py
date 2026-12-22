#!/usr/bin/env python3
"""Adds word pairs of different roots from published lists (words-3.json -> words-4.json).

Spelling rules cannot find glazba / muzika or Rumunjska / Rumunija. Published lists of the differences
between the standards name such words; they are only used to know that a word is a matter of language and
not of topic. Which languages it fits is decided by the national websites (exyu_web_counts.py).
Sources, all CC BY-SA, as raw wiki text in --lists:
  hrwb.txt  hr.wikibooks.org, Osnovni razlikovni rjecnik hrvatskog jezika i srpskog jezika
  en.txt    en.wikipedia.org, Comparison of Serbo-Croatian standard varieties (vocabulary tables)
  sh.txt    sh.wikipedia.org, Usporedba srpskohrvatskih standardnih varijanti
  and the Wiktionary forms tagged for one or two of the languages (wiktionary-words.json).
Each word is taken in all its forms (hrLex, srLex), less the forms shared with an unlisted word (stavka).
Bosnian and Montenegrin are ruled out when the form is at least 5 times rarer on their sites, which carry
some Croatian and Serbian text; Croatian and Serbian when it is at least 10 times rarer (neko, osnovu are
only less common in Croatian). At least twice as many occurrences must be expected, and the parliament must
not contradict it with 3 or more occurrences. The names and adjectives of countries (COUNTRIES) are taken
from the lexicons in all forms. Every other listed word is checked again too, since
the step before could only open it to Bosnian. No published list vouches for it, so a language must use it at
least 20 times less, as in the first lists, and place adjectives (zadarski) are left alone. Names stay out, except countries and the few cities of the Wikipedia tables. A form is dropped when the counts rule out the language its source gives it to, or
when only Bosnian would be ruled out. Listed words can lose a language here but never gain one. Croatian
words found on .ba at less than a fifth of their Croatian rate stay Croatian only.
"""
import argparse, collections, gzip, json, pickle, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exyu_dictionary import TOPIC
from exyu_words_complete import COUNTRIES

ORDER, THREE, FEWER = ("hr", "bs", "sr", "me"), ("hr", "bs", "sr"), {"hr": 10, "bs": 5, "sr": 10, "me": 5}
PLACE = re.compile(r"^(?:banj|opatij|distrikt)")                    # Banja Luka, Opatija, Brcko distrikt
ADJECTIVE = re.compile(r"[sčšć]k(?:[iaoeu]|o[gmj]|oga|om[eu]|i[mh]|ima)$")
STRICT = {l: 20 for l in ORDER}
ONE = re.compile(r"[^\W\d_]{2,}")


def wikibooks(text):
    """(word, language) from lines '*Serbian, words – Croatian, words'; phrases are skipped."""
    text = text[text.index("==A=="):]
    for line in re.findall(r"^\*(.*)$", text, re.M):
        sides = re.split(r"\s[–-]+\s*|\s*[–-]+\s", re.sub(r"\([^)]*\)|'{2,}", " ", line))
        if len(sides) != 2 or ":" in line: continue
        sr, hr = ({re.sub(r"\s+se$", "", x.strip().lower()) for x in re.split(r"[,;/]", s)} for s in sides)
        for words, l in ((sr - hr, "sr"), (hr - sr, "hr")):
            yield from ((w, l) for w in words if ONE.fullmatch(w))


def tables(text, english=False):
    """(word, None) from every one-word cell or line of the wiki tables; the English column is skipped."""
    for table in re.findall(r"^\{\|.*?^\|\}", text, re.M | re.S):
        table = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|'{2,}", "", table, flags=re.S)
        if english: table = re.sub(r"^\|-.*\n\|(?:[^|\n]*(?:\|\||\n))|^!.*$", "|-\n|", table, flags=re.M)
        for cell in re.split(r"\|\||\n[|!]-?|<br ?/?>|\n|/|,", table):
            w = re.sub(r"\([^)]*\)|^[^|]*\|", "", cell).strip().lower()
            if ONE.fullmatch(w): yield w, None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--folder", type=Path, required=True, help="words-3.json, counts-2.pkl, lexicons, wiktionary-words.json")
    p.add_argument("--web", type=Path, required=True)
    p.add_argument("--lists", type=Path, required=True)
    a = p.parse_args()
    web = {l: pickle.loads((a.web / f"{f}.pkl").read_bytes()) for l, f in zip(ORDER, ("hr", "bs", "sr", "cnr"))}
    size = {l: sum(v[0] for v in c.values()) for l, c in web.items()}
    parliament, lex = pickle.loads((a.folder / "counts-2.pkl").read_bytes())
    psize = {l: sum(c.values()) for l, c in parliament.items()}
    montenegrin = set((a.web / "montenegrin-dictionary.txt").read_text().split())
    rate = lambda w, l: web[l].get(w, (0, 0))[0] / size[l]
    prate = lambda w, l: parliament[l].get(w, 0) / psize[l]
    old = {w: frozenset(v.split("+")) for w, v in json.loads((a.folder / "words-3.json").read_text()).items()}

    read = lambda f: (a.lists / f).read_text(encoding="utf-8")
    en = read("en.txt"); en = en[en.index("== Vocabulary =="):en.index("== Miscellanea ==")]
    lemmas = collections.defaultdict(lambda: [set(), set()])            # word -> languages given, sources
    for source, items in (("wikibooks", wikibooks(read("hrwb.txt"))), ("wikipedia", tables(en, True)), ("wikipedia", tables(read("sh.txt")))):
        for w, l in items: lemmas[w][0].add(l); lemmas[w][1].add(source)
    # The usual headword of each form, by web frequency; forms of the listed headwords only.
    heads = collections.defaultdict(collections.Counter)
    for l in ("hr", "sr"):
        with gzip.open(a.folder / f"{l}Lex_v1.3.gz", "rt", encoding="utf-8") as f:
            for line in f:
                q = line.rstrip("\n").split("\t")
                if len(q) >= 8: heads[q[0].lower()][q[1].lower()] += float(q[7]) + 1e-9
    todo = {}                                                           # form -> languages given, source, headword
    for form, h in heads.items():
        head = h.most_common(1)[0][0]
        if any(k >= .2 * h.total() and x not in lemmas for x, k in h.items()): continue
        if head in lemmas: todo[form] = (lemmas[head][0] - {None}, "+".join(sorted(lemmas[head][1])), head)
    for w, (given, source) in lemmas.items():
        if w not in heads: todo[w] = (given - {None}, "+".join(sorted(source)), w)
    for form in heads:                                                  # Rumunjskoj, under rumunjski
        if COUNTRIES.search(form): todo.setdefault(form, (set(), "country", form))
    names = lex["hr"][1] | lex["sr"][1]
    for w, tag in json.loads((a.folder / "wiktionary-words.json").read_text()).items():
        if w not in todo and tag != "bs" and (w not in names or COUNTRIES.search(w)): todo[w] = (set(tag.split("+")), "wiktionary", w)

    for w in old: todo.setdefault(w, (set(), "listed", w))
    new, log, report = dict(old), {}, collections.Counter()
    for w, (given, source, head) in sorted(todo.items()):
        if len(w) < 3 or TOPIC.search(w) or PLACE.search(w): continue
        # A name by the lexicon of its own language, as in exyu_words_web.py.
        known = [lex[l][1] for l in ("hr", "sr") if l in given] or [lex["hr"][1], lex["sr"][1]]
        if any(w in n for n in known) and w not in old and "wikipedia" not in source and not COUNTRIES.search(w): report["name"] += 1; continue
        if source == "listed" and ADJECTIVE.search(w): continue
        fewer = STRICT if source == "listed" else FEWER
        top = max(THREE, key=lambda l: rate(w, l))
        if web[top].get(w, (0, 0))[1] < 10: report["too rare"] += 1; continue
        ptop = max(prate(w, l) for l in THREE)
        out = {l for l in THREE if rate(w, top) * size[l] >= (10 if source == "listed" else 2 * fewer[l]) and rate(w, l) * fewer[l] <= rate(w, top) and (parliament[l].get(w, 0) < 3 or prate(w, l) * fewer[l] <= ptop)}
        fits = set(THREE) - out
        if len(given) == 3 or (given and not given & fits) or (source == "wiktionary" and not given <= fits): report["counts contradict the source"] += 1; continue
        if w in old:
            fits &= old[w]
            if not fits or fits == old[w] - {"me"}: report["listed already"] += 1; continue
            fits |= old[w] & {"me"} if w in montenegrin or not rate(w, "me") * fewer["me"] <= max(rate(w, l) for l in fits) else set()
        else:
            if not out or out == {"bs"}: report["no language, or only Bosnian, ruled out"] += 1; continue
            best = max(rate(w, l) for l in fits)
            if w in montenegrin or best * size["me"] < 10 or rate(w, "me") * fewer["me"] > best: fits.add("me")
        show = lambda f: "+".join(l for l in ORDER if l in f) or None
        new[w] = frozenset(fits); log[w] = (show(old.get(w, ())), show(fits), source, head)
        report[f"{show(old.get(w, ())) or 'new'} -> {show(fits)}"] += 1
    show = {w: "+".join(l for l in ORDER if l in f) for w, f in sorted(new.items())}
    (a.folder / "words-4.json").write_text(json.dumps(show, ensure_ascii=False, indent=0))
    (a.folder / "words-4-changes.json").write_text(json.dumps(log, ensure_ascii=False, indent=0))
    print(json.dumps({"headwords in the lists": len(lemmas), "forms considered": len(todo), "before": len(old), "after": len(new),
                      "by group": collections.Counter(show.values()), "changes": dict(report.most_common())}, indent=1))


if __name__ == "__main__":
    main()
