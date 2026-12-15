"""Find sentences in plain French, Spanish... filed under a related out-of-scope language.

Web pages about a regional language are often written in the national one ("Le francoprovençal est
une langue parlée en France"). Language identifiers react to the topic and confirm the wrong label,
so this check compares word use instead. Two word profiles are built:

  plain     the in-scope language, from our published sentences, plus the sentences below that
            turn out to be plain
  variety   the out-of-scope language, from its own collected sentences

Each sentence gets the probability that it follows the plain profile; the profiles are rebuilt with
these probabilities, a few times over (expectation-maximisation on word counts). A topic word such as
"francoprovençal" loses its weight because it is also used in plain sentences.

It needs no dictionary and no classifier. It cannot separate languages that share nearly all their
words (Croatian and Bosnian): the pairs it may be used on are listed in config/out-of-scope.toml.
"""
from __future__ import annotations

import math
import re
from collections import Counter

# A word, with an elided article kept apart: "l'arpitan" -> "l'", "arpitan".
_WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*'?")
PASSES = 12
SMOOTHING = 0.1
MAX_WORD_WEIGHT = 6.0        # one word alone never decides a sentence
MIN_SHARE, MAX_SHARE = 0.005, 0.5


def words(text: str) -> list[str]:
    """Lower-cased words; capitalised ones after the first are left out, as they are mostly names."""
    found = _WORD.findall(text.replace("’", "'"))
    return [w.lower() for i, w in enumerate(found) if i == 0 or not w[0].isupper() or w.endswith("'")]


def word_counts(sentences) -> Counter:
    counts: Counter = Counter()
    for sentence in sentences:
        counts.update(words(sentence))
    return counts


def plain_probabilities(sentences: list[str], reference: Counter) -> list[float]:
    """For each sentence, the probability that it is in the language of `reference`."""
    if not reference:
        raise ValueError("empty reference profile")
    tokens = [words(s) for s in sentences]
    vocabulary = set(reference).union(*tokens) if tokens else set(reference)
    size, reference_total = len(vocabulary), sum(reference.values())
    used = {w for sentence in tokens for w in sentence}

    def known(sentence):
        return sum(reference[w] >= 2 for w in sentence) / len(sentence) if sentence else 0.0
    # Start from the sentences whose words are nearly all known.
    probabilities = [0.9 if known(sentence) >= 0.95 else 0.02 for sentence in tokens]
    for _ in range(PASSES):
        plain, variety = Counter(), Counter()
        for sentence, p in zip(tokens, probabilities):
            for w in sentence:
                plain[w] += p
                variety[w] += 1 - p
        plain_total, variety_total = sum(plain.values()), sum(variety.values())
        share = min(max(sum(probabilities) / max(len(probabilities), 1), MIN_SHARE), MAX_SHARE)
        weight = {}
        for w in used:
            published = (reference[w] + SMOOTHING) / (reference_total + SMOOTHING * size)
            found = (plain[w] + SMOOTHING * size * published) / (plain_total + SMOOTHING * size)
            other = (variety[w] + SMOOTHING) / (variety_total + SMOOTHING * size)
            value = math.log((published + found) / 2 / other)
            weight[w] = max(-MAX_WORD_WEIGHT, min(MAX_WORD_WEIGHT, value))
        prior = math.log(share / (1 - share))
        scores = (prior + sum(weight[w] for w in sentence) for sentence in tokens)
        probabilities = [1 / (1 + math.exp(-max(-30.0, min(30.0, score)))) for score in scores]
    return probabilities


def plain_language(sentences: list[str], references: dict[str, Counter], min_probability: float,
                   min_words: int) -> list[str | None]:
    """For each sentence, the in-scope language it is plainly written in, or None."""
    best: list[tuple[float, str] | None] = [None] * len(sentences)
    long_enough = [len(words(s)) >= min_words for s in sentences]
    for language, reference in references.items():
        for i, p in enumerate(plain_probabilities(sentences, reference)):
            if long_enough[i] and p >= min_probability and (best[i] is None or p > best[i][0]):
                best[i] = (p, language)
    return [found[1] if found else None for found in best]
