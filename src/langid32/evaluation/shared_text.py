"""Accept a second right answer on test sentences valid in Croatian and in Bosnian or Serbian.

"Dobar dan" is Croatian, so in scope, and Bosnian and Serbian, so out of scope ("other"). The test files it under
one language only. Where the word list (config/word-lists/) finds that a sentence fits both sides, the cell of the
side it is not filed under becomes -1, not scored: naming it is neither required nor an error. The language the
sentence is filed under is still required. Which cells change depends on the text alone, never on a model's answers.

A mix, or a copy with names inserted or without diacritics, follows the sentences it is made of. The prepared
dataset is not modified.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from langid32.common.out_of_scope import OTHER
from langid32.common.prepared import Rows
from langid32.common.word_lists import fits, load_words

NEIGHBOURS = {"oos:bos_Latn": "bs", "oos:srp_Latn": "sr", "oos-heldout:bos_Latn": "bs", "oos-heldout:srp_Latn": "sr"}
FILES = ["monolingual.parquet"] + [f"multilingual_{k}.parquet" for k in (2, 3, 4, 5)]


def second_answer(text: str, own: str, words: dict[str, frozenset]) -> str | None:
    """The other side ("other" or "hr") that a sentence filed under `own` (hr, bs, sr) also fits."""
    left, _ = fits(text, words)
    if own not in left:
        return None
    if own == "hr":
        return OTHER if left & {"bs", "sr"} else None
    return "hr" if "hr" in left else None


def accept_shared(rows: Rows, classes: list[str], parts: dict[str, list[str]], words: dict[str, frozenset]) -> Rows:
    """The rows with -1 where a second answer is right. parts: {id of a mix or copy: ids of its sentences}."""
    if "hr" not in classes or OTHER not in classes:
        return rows
    hr, labels = classes.index("hr"), rows.labels.copy()
    second = {}
    for i, source in enumerate(rows.sources):
        if rows.ids[i] in parts:
            continue
        own = "hr" if labels[i, hr] == 1 else NEIGHBOURS.get(source)
        found = second_answer(rows.texts[i], own, words) if own else None
        if found:
            second[rows.ids[i]] = found
    for i, name in enumerate(rows.ids):
        for sentence in parts.get(name, [name]):
            if sentence in second:
                column = classes.index(second[sentence])
                if labels[i, column] == 0:
                    labels[i, column] = -1
    return Rows(rows.texts, labels, rows.ids, rows.sources)


def read_parts(data: Path, split: str) -> dict[str, list[str]]:
    """{id of a mix or copy: ids of its sentences} of a prepared dataset."""
    import pyarrow.parquet as pq
    found = {}
    for name in FILES:
        path = data / name
        if "source_ids" in pq.ParquetFile(path).schema_arrow.names:
            table = pq.read_table(path, columns=["id", "source_ids"], filters=[("split", "=", split)])
            found.update((i, s) for i, s in zip(table["id"].to_pylist(), table["source_ids"].to_pylist()) if s and s != [i])
    return found


def scored_rows(rows: Rows, classes: list[str], data: Path, split: str, evaluation_cfg: dict) -> Rows:
    """The rows of `split` as [evaluation].shared_words says to score them; unchanged without that setting."""
    path = evaluation_cfg.get("shared_words")
    return accept_shared(rows, classes, read_parts(data, split), load_words(path)) if path else rows
