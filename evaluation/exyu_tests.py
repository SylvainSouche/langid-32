#!/usr/bin/env python3
"""Test sentences for the Croatian / Bosnian / Serbian labeller, from SETimes (OPUS v2) and FLORES+.

  shared      identical translations in two or three languages: each is valid
  respelled   translations whose only differences are the spelling or the word the standards prescribe
              (predsjednik/predsednik, europski/evropski, kolovoza/augusta): the other language is wrong.
              Pairs with another change are left out: kazao/rekao is a choice of the translator, and both
              are valid in both languages
  own         any sentence, for its own language only: a different translation proves nothing
SETimes is cut in two halves, work and sealed; sentences tied by a translation fall in the same half.
"""
import collections, hashlib, json, random, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
from classla_shared import normalise

LANGUAGES = ("hr", "bs", "sr")
TOKEN = re.compile(r"\w+")
BYLINE = re.compile(r"Southeast European Times|SETimes|\d{2}/\d{2}/\d{2}")
# Croatian and Bosnian stems of one word, as each standard prescribes
HR_BS = [p.split("/") for p in (
    "europ/evrop što/šta tko/ko netko/neko nitko/niko točn/tačn točk/tačk milijun/milion tisuć/hiljad tjedan/sedmic "
    "tjedn/sedmic sustav/sistem povijes/histori zrak/vazduh rumunj/rumun siječnj/januar veljač/februar ožujk/mart "
    "travnj/april svibnj/maj lipnj/jun srpnj/jul kolovoz/august rujn/septemb listopad/oktob studen/novemb "
    "prosin/decemb tijekom/tokom neovisn/nezavisn glazb/muzi kazališt/pozorišt nogomet/fudbal").split()]


def prescribed(p: str, q: str, x: str, y: str) -> bool:
    if y == "sr":
        jat = {p[:m.start()] + "e" + p[m.end():] for m in re.finditer("ije|je", p)} | {re.sub("ije|je", "e", p)}
        return q in jat - {p} or (p.startswith("europ") and q == "evrop" + p[5:]) or (p, q) == ("također", "takođe")
    return any(p.startswith(a) and q.startswith(b) and abs((len(p) - len(a)) - (len(q) - len(b))) <= 2 for a, b in HR_BS)


def usable(s: str) -> bool:
    return len(s) >= 20 and len(re.findall(r"[^\W\d_]+", s)) >= 4 and not BYLINE.search(s) \
        and sum(c.isalpha() or c == " " for c in s) >= .8 * len(s)


def setimes(raw: Path, half: str, own_rows: int = 3000) -> list[dict]:
    parent = {}
    def root(s):
        while parent.setdefault(s, s) != s:
            parent[s] = parent[parent[s]]; s = parent[s]
        return s
    known, respelled = collections.defaultdict(lambda: collections.defaultdict(set)), []
    for x, y in (("hr", "bs"), ("hr", "sr"), ("bs", "sr")):
        name = "-".join(sorted((x, y)))
        X, Y = ((raw / name / f"SETIMES.{name}.{l}").read_text(encoding="utf-8").splitlines() for l in (x, y))
        for s, t in zip(map(normalise, X), map(normalise, Y)):
            a, b = root(s), root(t); parent[max(a, b)] = min(a, b)
            known[s][x].add(True); known[t][y].add(True); known[s][y].add(s == t); known[t][x].add(s == t)
            p, q = TOKEN.findall(s.lower()), TOKEN.findall(t.lower())
            if usable(s) and len(p) == len(q) and p != q and all(prescribed(u, v, x, y) for u, v in zip(p, q) if u != v):
                respelled += [(s, x, y), (t, y, x)]
    mine = lambda s: ("work", "sealed")[hashlib.sha256(root(s).encode()).digest()[0] % 2] == half
    rows = [{"set": "respelled", "text": s, "valid": o, "wrong": w} for s, o, w in sorted(set(respelled))
            if mine(s) and True not in known[s][w]]
    own = collections.defaultdict(list)
    for s in sorted(known):
        if not usable(s) or not mine(s): continue
        valid = [l for l in LANGUAGES if True in known[s][l]]
        if len(valid) > 1 and all(known[s][l] == {True} for l in valid):
            rows.append({"set": "shared", "text": s, "valid": "+".join(valid), "wrong": ""})
        if len(valid) == 1:
            own[valid[0]].append(s)
    rng = random.Random(20261221)
    for l in LANGUAGES:
        rows += [{"set": "own SETimes", "text": s, "valid": l, "wrong": ""} for s in rng.sample(own[l], min(own_rows, len(own[l])))]
    return rows


def flores(folder: Path) -> list[dict]:
    return [{"set": "own FLORES+", "text": normalise(json.loads(line)["text"]), "valid": l, "wrong": ""}
            for l, f in (("hr", "hrv_Latn"), ("bs", "bos_Latn"), ("sr", "srp_Cyrl"))
            for line in (folder / f"{f}.jsonl").read_text(encoding="utf-8").splitlines()]
