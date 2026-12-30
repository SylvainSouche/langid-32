"""Cut a text into pieces of one language each: text -> [(piece, language, score)].

    from langid32.segment import split_languages
    split_languages("Il m'a dit: see you tomorrow at the office.", "a2-int8.safetensors", "b2-int8.onnx")

The pieces put end to end give the text back exactly. How it works:
1. The text is cut into sentences and lines. The next steps look for changes of language inside each one.
2. The model scores a few words around each word (pairs of characters in Chinese and Japanese).
3. The most likely sequence of languages is found (Viterbi). Changing language has a cost, lower after punctuation or when
   the script changes. Each change is then moved by a few words when both sides fit their language better.
4. When the sentence read whole seems to be in one language, a piece in another language is kept only if both models agree.
5. The model, or a second one (`namer`), reads each piece whole, which gives its language and score. Neighbours in the
   same language are joined, and a piece with words but no language joins one of its neighbours.
The language is None when nothing scores 0.5, for example for a list of numbers.
"""
from __future__ import annotations

import functools, os, re, sys, unicodedata

import numpy as np

from langid32.runtime import CONFIDENCE, LanguageIdentifier, load

_CJK = "\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff"
_WORD = re.compile(rf"[{_CJK}]{{1,2}}[。、！？」』，；：]*|[^\s{_CJK}]+")
_STRONG = re.compile(r"[.!?…:;。！？：；][\"'»”’)\]」』]*$")
_END = re.compile(r"[.!?…。！？][\"'»”’)\]」』]*$")
_WEAK_END, _WEAK_START = re.compile(r"[,)\]\"»”’、，」』–—-]$"), re.compile(r"^[(\[\"«„“‘「『–—-]")

SIZES = (3, 7)          # words read around each word
COST = (8.0, 5.0, 3.0)  # of a change: inside a sentence, at a comma, bracket or quote, at the end of a sentence
FLOOR = 0.001           # lowest score counted, so that one word cannot decide alone
REACH, CONTEXT = 3, 2   # how far a change can move, words read on each side
WORDS = 1.0             # weight of the words read one by one


def words(text: str) -> list[tuple[int, int]]:
    return [m.span() for m in _WORD.finditer(text)]


def _script(word: str) -> str:
    """Latin, Greek, Cyrillic, Arabic...; Chinese characters and kana count as one. Empty for numbers and signs."""
    for c in word:
        if c.isalpha():
            return "CJK" if re.match(f"[{_CJK}]", c) else unicodedata.name(c, "").split(" ")[0]
    return ""


def breaks(text: str, spans) -> np.ndarray:
    """Before each word: 0 inside a sentence, 1 at weak punctuation, 2 at the end of a sentence, a new line or a change
    of script."""
    kind = np.zeros(len(spans), dtype=int)
    for i in range(1, len(spans)):
        before, word = text[slice(*spans[i - 1])], text[slice(*spans[i])]
        if _STRONG.search(before) or "\n" in text[spans[i - 1][1]:spans[i][0]] \
                or (_script(before) and _script(word) and _script(before) != _script(word)):
            kind[i] = 2
        elif _WEAK_END.search(before) or _WEAK_START.search(word):
            kind[i] = 1
    return kind


def evidence(text: str, spans, kind, model, sizes=SIZES, floor=FLOOR) -> np.ndarray:
    """Log score of every language around every word, (words, languages). Windows stop at strong punctuation."""
    n, starts = len(spans), np.flatnonzero(kind == 2)
    windows = []
    for size in sizes:
        for i in range(n):
            low = max([0, *starts[starts <= i]]); high = min([n, *starts[starts > i]])
            a = max(low, min(i - size // 2, high - size)); b = min(high, a + size)
            windows.append((a, b))
    unique = sorted(set(windows))
    scores = dict(zip(unique, model.scores([text[spans[a][0]:spans[b - 1][1]] for a, b in unique])))
    return np.log(np.clip([scores[w] for w in windows], floor, 1.0)).reshape(len(sizes), n, -1)


def best_path(log_scores: np.ndarray, kind, cost=COST) -> np.ndarray:
    n, m = log_scores.shape
    total, back = log_scores[0].copy(), np.zeros((n, m), dtype=int)
    for i in range(1, n):
        top = int(total.argmax()); change = total[top] - cost[kind[i]]
        back[i] = np.where(change > total, top, np.arange(m))
        total = np.maximum(total, change) + log_scores[i]
    path = np.empty(n, dtype=int); path[-1] = int(total.argmax())
    for i in range(n - 1, 0, -1):
        path[i - 1] = back[i][path[i]]
    return path


def _sentences(text: str, spans) -> list[tuple[int, int]]:
    """Sentences and lines, as word numbers. One without letters goes with the sentence before it."""
    starts = [0] + [i for i in range(1, len(spans)) if _END.search(text[slice(*spans[i - 1])])
                    or "\n" in text[spans[i - 1][1]:spans[i][0]]]
    found = []
    for a, b in zip(starts, [*starts[1:], len(spans)]):
        if found and not any(c.isalpha() for c in text[spans[a][0]:spans[b - 1][1]]):
            found[-1] = (found[-1][0], b)
        else:
            found.append((a, b))
    return found


def _main_language(model, sentence: str) -> str | None:
    """The language of a sentence that seems to have only one, else None."""
    if len(sentence.encode()) > 500:       # B2 reads 512 bytes
        return None
    scores = model.scores([sentence])[0]
    low, high = np.sort(scores)[-2:]
    return model.classes[int(scores.argmax())] if high >= SURE and low <= OTHER else None


def _confirmed(text, spans, cuts, main, model, namer) -> list[int]:
    """The cuts around the pieces in another language than the main one, when both models agree on them."""
    foreign = []
    for a, b in zip(cuts, cuts[1:]):
        piece = text[spans[a][0]:spans[b - 1][1]]
        language, score = _name(namer, piece)
        foreign.append(language not in (None, main) and score >= AGREED and _name(model, piece)[0] == language)
    return [c for k, c in enumerate(cuts[1:-1], 1) if foreign[k - 1] or foreign[k]]


def _adjust(text, spans, kind, path, model, cost=COST, floor=FLOOR):
    """Where each language starts, as word numbers. Only the two languages of a change are compared, word by word and
    pair by pair, and for the CONTEXT words on each side of the change."""
    cuts = [0, *(np.flatnonzero(np.diff(path)) + 1), len(path)]
    part = lambda a, b: text[spans[a][0]:spans[b - 1][1]]
    for k in range(1, len(cuts) - 1):
        cut, left, right = cuts[k], path[cuts[k] - 1], path[cuts[k]]
        if kind[cut] == 2:
            continue
        low, high = max(cuts[k - 1] + 1, cut - REACH), min(cuts[k + 1] - 1, cut + REACH)
        places = np.arange(low, high + 1)
        sides = [part(max(cuts[k - 1], p - CONTEXT), p) for p in places] + [part(p, min(cuts[k + 1], p + CONTEXT)) for p in places]
        single = [part(i, i + 1) for i in range(low, high)]
        s = np.log(np.clip(model.scores(sides + single), floor, 1.0))
        n = len(places)
        fit = s[:n, left] + s[n:2 * n, right] - np.array([cost[kind[p]] for p in places])
        lean = s[2 * n:, left] - s[2 * n:, right]                 # of the words that can change side
        fit = fit + WORDS * np.concatenate([[0.0], np.cumsum(lean)])
        cuts[k] = int(places[(fit - np.abs(places - cut) * 1e-3).argmax()])
    return cuts


SURE, OTHER = 0.9, 0.1    # a sentence seems to be in one language when its score reaches SURE and no other passes OTHER
AGREED = 0.9              # a piece in another language is then kept when both models agree and the score reaches AGREED


def _name(model, piece: str) -> tuple[str | None, float]:
    lines = [line for line in piece.splitlines() if any(c.isalpha() for c in line)]   # dates and numbers aside
    piece = "\n".join(lines) or piece
    scores, presence = model.scores_and_presence([piece])
    top = int(scores[0].argmax()); score = float(scores[0][top])
    if score < CONFIDENCE:
        for k, cluster in enumerate(model.clusters):
            if presence[0][k] >= CONFIDENCE:
                return cluster["name"], float(presence[0][k])
        return None, score
    return model.classes[top], score


FALLBACK = 0.99         # score from which the first model names a piece that the second cannot


def _pieces(text, spans, cuts, finder, model):
    ends = [0, *(spans[c][0] for c in cuts[1:-1]), len(text)]
    known = {}
    def name(a, b):
        if (a, b) not in known:
            known[a, b] = _name(model, text[a:b])
            if known[a, b][0] is None and finder is not model:
                language, score = _name(finder, text[a:b])
                if language not in (None, "other") and score >= FALLBACK and any(c.isalpha() for c in text[a:b]):
                    known[a, b] = language, score
        return known[a, b]
    while True:
        named = [name(a, b) for a, b in zip(ends, ends[1:])]
        same = [k for k in range(1, len(named)) if named[k][0] == named[k - 1][0]]
        if not same and len(named) > 1:
            # A piece with words but no language goes to the neighbour that scores higher with it; one at a time.
            for k, (language, _) in enumerate(named):
                if language is None and any(c.isalpha() for c in text[ends[k]:ends[k + 1]]):
                    sides = [(name(ends[c - 1], ends[c + 1]), c) for c in (k, k + 1) if 0 < c < len(named)]
                    (language, _), cut = max(sides, key=lambda x: (x[0][0] is not None, x[0][1]))
                    if language is not None:
                        same = [cut]
                        break
        if not same:
            return [(text[a:b], language, score) for a, b, (language, score) in zip(ends, ends[1:], named)]
        ends = [e for k, e in enumerate(ends) if k not in same]


@functools.lru_cache(maxsize=2)
def _model(path: str) -> LanguageIdentifier:
    return load(path, threads=1)


def split_languages(text: str, model: LanguageIdentifier | str | None = None,
                    namer: LanguageIdentifier | str | None = None) -> list[tuple[str, str | None, float]]:
    """The text cut into pieces of one language, in order. model: a loaded model or its file; by default the file
    named by the environment variable LANGID32_MODEL. namer: a second model that names the pieces, such as B2 when the
    fast A2 finds them. Best results: A2 as model, B2 as namer."""
    if model is None:
        model = os.environ.get("LANGID32_MODEL")
        if not model:
            raise ValueError("give a model file, or set LANGID32_MODEL")
    if not hasattr(model, "scores"):
        model = _model(str(model))
    namer = model if namer is None else namer if hasattr(namer, "scores") else _model(str(namer))
    spans = words(text)
    if not spans:
        return [(text, None, 0.0)] if text else []
    kind, cuts = breaks(text, spans), [0]
    for a, b in _sentences(text, spans):
        if cuts[-1] != a:
            cuts.append(a)
        if b - a > 1:
            inner = kind[a:b].copy()
            inner[0] = 0
            path = best_path(evidence(text, spans[a:b], inner, model).mean(0), inner)
            found = _adjust(text, spans[a:b], inner, path, model)
            main = _main_language(namer, text[spans[a][0]:spans[b - 1][1]]) if len(found) > 2 else None
            cuts += [a + c for c in (_confirmed(text, spans[a:b], found, main, model, namer) if main else found[1:-1])]
    return _pieces(text, spans, [*cuts, len(spans)], model, namer)


if __name__ == "__main__":
    for piece, language, score in split_languages(" ".join(sys.argv[1:]) or sys.stdin.read()):
        print(f"{language or '-':8s} {score:.2f}  {piece.strip()}")
