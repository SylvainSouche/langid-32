"""Give every language the same spread of text lengths (config/text-lengths.toml).

Round 14 taught that a long text is one of our languages: no out-of-scope training row had more
than 300 characters, against 24% of the others, so long Bosnian was read as Croatian. Here each
language's rows are drawn again, band by band, in English-equivalent characters:

  natural  a row as it was found;
  trimmed  a passage longer than the last band, ended at a sentence;
  cut      one sentence of a web passage;
  joined   several sentences of one source, at a rate that is the same in every language;
  excerpt  a run of words of a longer row, only when a short band has nothing else left.

The number of rows of a language does not change. Within a band the sources share the places
evenly as far as their material goes, so a length does not point to a source either.
"""
from __future__ import annotations

import random
from collections import Counter

from langid32.common.out_of_scope import normalized_hash, split_sentences
from langid32.common.text_lengths import band_of

PASSAGE_SENTENCES = 2
JOINED_USES = 3                  # a sentence is in this many joined texts at most
CUT = "+cut"


def glue(parts: list[str]) -> str:
    """Sentences as one text; no space after Chinese or Japanese punctuation."""
    text = parts[0]
    for part in parts[1:]:
        text += part if text[-1] in "。！？" else " " + part
    return text


def spread(wanted: int, available: dict[str, int]) -> dict[str, int]:
    """Share `wanted` places between sources as evenly as their stock allows."""
    given = dict.fromkeys(available, 0)
    left = min(wanted, sum(available.values()))
    while left:
        open_ = sorted((s for s in available if given[s] < available[s]), key=lambda s: (given[s], s))
        step = max(1, left // len(open_))
        for source in open_:
            take = min(step, available[source] - given[source], left)
            given[source] += take
            left -= take
            if not left:
                break
    return given


def _child(row: dict, text: str, made: str, number: int, ids: list[str] | None = None) -> dict:
    # The id keeps its start ("oos:bos_Latn:..."): training reads the language of "other" rows there.
    return dict(row, id=f"{row['id']}+{made}{number}", text=text, made=made, source_ids=ids or [row["id"]])


def _trim(sentences: list[str], low: float, high: float, rng: random.Random) -> str | None:
    """The first sentences of a passage, for a total length in [low, high] (characters)."""
    fits = [k for k in range(1, len(sentences) + 1) if low <= len(glue(sentences[:k])) <= high]
    return glue(sentences[:rng.choice(fits)]) if fits else None


def _join(pool: list[dict], low: float, high: float, rng: random.Random) -> list[dict] | None:
    """Take sentences from the end of `pool` until their total length is in [low, high]."""
    goal = rng.uniform(low, high)
    taken, length, skipped = [], 0, []
    while pool and length < goal and len(skipped) < 25:
        row = pool.pop()
        if length + len(row["text"]) + 1 > high:
            skipped.append(row)
            if length >= low:
                break
            continue
        taken.append(row)
        length += len(row["text"]) + 1
    pool.extend(reversed(skipped))
    if len(taken) >= PASSAGE_SENTENCES and low <= len(glue([r["text"] for r in taken])) <= high:
        return taken
    pool[:0] = reversed(taken)            # back to the other end, or the same try would repeat
    return None


def shape(rows: list[dict], settings: dict, unit: float, places: list[int], rng: random.Random,
          bad_sentences: frozenset[str] | set[str] = frozenset()) -> tuple[list[dict], dict]:
    """Draw `places[b]` texts for each band b from one language's rows.

    rows: dicts with id, text and origin (the source). unit: the language's factor.
    bad_sentences: normalized hashes of sentences found to be in another language; passages
    holding one are still used whole, but the sentence is never cut out or joined.
    Returns the texts, each with `made` and `band`, and a report of counts.
    """
    edges = settings["bands"]["edges"]
    joined_part = settings["bands"]["joined"]
    bands = len(places)
    size = lambda text: band_of(len(text) / unit, edges)
    limits = [(edges[b] * unit, edges[b + 1] * unit) for b in range(bands)]
    order = sorted(rows, key=lambda r: r["id"])
    rng.shuffle(order)
    natural: list[dict[str, list[dict]]] = [{} for _ in range(bands)]
    passages, sentences = [], {}                 # sentences: the stock that joined texts are made of
    for row in order:
        found = split_sentences(row["text"])
        band = size(row["text"])
        if band >= bands - 2 and len(found) >= PASSAGE_SENTENCES:
            passages.append((row, found))
        if 0 <= band < bands:
            natural[band].setdefault(row["origin"], []).append(dict(row, made="natural"))
            if band < bands - 2 and len(found) == 1:
                sentences.setdefault(row["origin"], []).append(row)
    # Passages beyond the last band end at a sentence inside it.
    low, high = limits[-1]
    for row, found in passages:
        if size(row["text"]) >= bands:
            text = _trim(found, low, high, rng)
            if text:
                natural[-1].setdefault(row["origin"], []).append(_child(row, text, "trimmed", 0))
    out, used = [], set()

    def place(chosen, band):
        for row in chosen:
            used.add(row.get("source_ids", [row["id"]])[0])
            out.append(dict(row, band=band))

    def draw(stock: dict[str, list[dict]], wanted: int) -> list[dict]:
        given = spread(wanted, {s: len(r) for s, r in stock.items()})
        return [stock[s].pop() for s in sorted(given) for _ in range(given[s])]

    # 1. Long bands as found; the passages left over are cut into sentences.
    wanted_joined = [round(places[b] * joined_part[b]) for b in range(bands)]
    for b in (bands - 1, bands - 2):
        place(draw(natural[b], places[b] - wanted_joined[b]), b)
    for row, found in passages:
        if row["id"] in used:
            continue
        for number, text in enumerate(found):
            b = size(text)
            if 0 <= b < bands - 2 and normalized_hash(text) not in bad_sentences:
                piece = _child(row, text, "cut", number)
                natural[b].setdefault(row["origin"] + CUT, []).append(piece)
                sentences.setdefault(row["origin"], []).append(piece)
    for stock in natural:
        for values in stock.values():
            rng.shuffle(values)
    for b in range(bands - 2):
        place(draw(natural[b], places[b] - wanted_joined[b]), b)

    # 2. Joined sentences: their share of a band, plus what the band still misses.
    pools = {source: values for source, values in sorted(sentences.items())}
    for values in pools.values():
        rng.shuffle(values)
    stock = {source: list(values) for source, values in pools.items()}
    refills = Counter()
    have = Counter(row["band"] for row in out)
    number = 0
    for b in range(bands - 1, 2, -1):
        empty = set()
        turn = 0
        while have[b] < places[b] and len(empty) < len(pools):
            names = [s for s in pools if s not in empty]
            source = names[turn % len(names)]
            turn += 1
            taken = None
            for _ in range(4):
                taken = taken or _join(pools[source], *limits[b], rng)
            if not taken:
                if refills[source] < JOINED_USES - 1 and len(stock[source]) >= 10:
                    refills[source] += 1           # the sentences again, in other company
                    pools[source] = rng.sample(stock[source], len(stock[source]))
                else:
                    empty.add(source)
                continue
            number += 1
            out.append(dict(_child(taken[0], glue([r["text"] for r in taken]), "joined", number,
                                   [i for r in taken for i in r.get("source_ids", [r["id"]])]), band=b))
            have[b] += 1
    # 3. Whatever is still missing: rows as found, then excerpts of longer rows.
    for b in range(bands):
        extra = draw(natural[b], places[b] - have[b])
        place(extra, b)
        have[b] += len(extra)
        if have[b] < places[b]:
            longer = [r for r in order if len(r["text"]) > limits[b][1] and " " in r["text"]]
            rng.shuffle(longer)
            for row in longer[:places[b] - have[b]]:
                text = excerpt(row["text"], *limits[b], rng)
                if text:
                    number += 1
                    out.append(dict(_child(row, text, "excerpt", number), band=b))
                    have[b] += 1
    report = {"rows": len(out), "wanted": sum(places), "bands": [have[b] for b in range(bands)],
              "made": dict(Counter(r["made"] for r in out)), "sources": len({r["origin"] for r in rows}),
              "largest_source": [round(max(Counter(r["origin"] for r in out if r["band"] == b).values(), default=0)
                                       / max(1, have[b]), 2) for b in range(bands)]}
    return out, report


def excerpt(text: str, low: float, high: float, rng: random.Random) -> str | None:
    """Whole words of a text, for a length in [low, high]."""
    words = text.split()
    goal = rng.uniform(low, high)
    start = rng.randrange(len(words))
    piece = ""
    for word in words[start:]:
        longer = f"{piece} {word}" if piece else word
        if len(longer) > high:
            break
        piece = longer
        if len(piece) >= goal:
            break
    return piece if len(piece) >= low else None


def places_for(total: int, shares: list[float]) -> list[int]:
    """Whole numbers of rows per band that sum to `total`."""
    exact = [total * share for share in shares]
    places = [int(x) for x in exact]
    for b in sorted(range(len(shares)), key=lambda b: places[b] - exact[b])[:total - sum(places)]:
        places[b] += 1
    return places
