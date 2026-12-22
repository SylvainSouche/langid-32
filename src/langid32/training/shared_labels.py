"""Sentences valid in several of Croatian, Bosnian and Serbian get all their labels ([training.shared_labels]).

A word list (config/word-lists/hr-bs-sr.json) says which of the languages each telling word fits. A sentence
fits the languages that all its words allow; without a telling word it fits them all.

Applied to the prepared single-language rows:
  - training and validation rows of the three languages are labelled with every language they fit. Croatian is
    ours (hr); Bosnian and Serbian are "other", named in the id and the source (oos:bos_Latn+srp_Latn);
  - a training row whose own label is ruled out (a Serbian text on a Bosnian site) is dropped; a validation row
    keeps its label;
  - copies without diacritics or with names inserted cannot be read by the list: they take the labels of the
    sentence they come from, or are dropped when it is not there;
  - test rows and mixes are never touched.
Sentences found in several of the countries can be added to training (setting `sentences`).
"""
from __future__ import annotations

import hashlib
import unicodedata
from collections import Counter
from pathlib import Path

from langid32.common.out_of_scope import OTHER, normalized_hash
from langid32.common.word_lists import LANGUAGES, fits, load_words

CODES = {"bs": "bos_Latn", "sr": "srp_Latn"}
COPIES = ("diacritics_stripped", "names_injected")


def enabled(cfg: dict) -> bool:
    return bool(cfg["training"].get("shared_labels", {}).get("enabled"))


def labelled(row: dict, left, hr: int, other: int) -> dict:
    """The row with the languages of ``left`` as its labels."""
    codes = [CODES[language] for language in ("bs", "sr") if language in left]
    marks = "+".join(codes)
    base = row["id"].split(":", 2)[2] if row["id"].startswith("oos:") else row["id"]
    labels = [0] * len(row["labels"])
    labels[hr], labels[other] = int("hr" in left), int(bool(codes))
    return {**row, "id": f"oos:{marks}:{base}" if codes else base, "labels": labels,
            "languages": (["hr"] if "hr" in left else []) + [f"oos:{code}" for code in codes],
            "language_count": sum(labels), "source": f"oos:{marks}" if codes else row["source"]}


def relabel(rows: list[dict], classes: list[str], words: dict[str, frozenset]) -> tuple[list[dict], dict]:
    """(rows with their new labels, counts for the manifest). Rows of other languages come back unchanged."""
    if OTHER not in classes or "hr" not in classes:
        raise ValueError("training.shared_labels needs Croatian and the out-of-scope set (Bosnian and Serbian are \"other\")")
    hr, other = classes.index("hr"), classes.index(OTHER)
    own_code = {f"oos:{code}": language for language, code in CODES.items()}
    family = lambda i: i.split("+", 1)[0]                   # a sentence cut out of a row carries its id  # noqa: E731
    out, copies, origins, counts = [], [], {}, Counter()
    for row in rows:
        own = "hr" if row["labels"][hr] == 1 else own_code.get(row["source"])
        if own is None or row["split"] == "test":
            out.append(row)
        elif row["source"] in COPIES:
            copies.append(row)
        else:
            left, _ = fits(unicodedata.normalize("NFC", row["text"]), words)
            if own in left:
                origins[row["id"]] = left
                counts[f"{own} {row['split']}: " + "+".join(x for x in LANGUAGES if x in left)] += 1
                out.append(labelled(row, left, hr, other))
            else:
                origins[row["id"]] = None
                counts[f"{own} {row['split']}: ruled out"] += 1
                if row["split"] == "validation":
                    out.append(row)
    families = {family(i): left for i, left in origins.items()}
    for row in copies:
        origin = row["source_ids"][0]
        left = origins[origin] if origin in origins else families.get(family(origin))
        counts[f"copies {row['split']}: " + ("relabelled" if left else "origin unknown or ruled out")] += 1
        if left:
            out.append(labelled(row, left, hr, other))
        elif row["split"] == "validation":
            out.append(row)
    return out, dict(sorted(counts.items()))


def added(path: str | Path, rows: list[dict], classes: list[str], words: dict[str, frozenset]) -> tuple[list[dict], dict]:
    """Training rows from a Parquet of sentences (text, languages: "hr+sr") found in several countries.

    Left out: a sentence that is a row already, whatever its split, and one the list rules out where it was found."""
    import pyarrow.parquet as pq
    hr, other = classes.index("hr"), classes.index(OTHER)
    seen, out, counts = {normalized_hash(r["text"]) for r in rows}, [], Counter()
    for given in pq.read_table(path, columns=["text", "languages"]).to_pylist():
        mark, left = normalized_hash(given["text"]), fits(given["text"], words)[0]
        if mark in seen:
            counts["added sentences: already a row"] += 1
        elif not set(given["languages"].split("+")) <= left:
            counts["added sentences: ruled out where found"] += 1
        else:
            seen.add(mark)
            counts["added sentences: " + "+".join(x for x in LANGUAGES if x in left)] += 1
            row = {"id": "shared-" + hashlib.sha256(given["text"].encode()).hexdigest()[:24], "text": given["text"],
                   "split": "train", "languages": [], "labels": [0] * len(classes), "source_ids": [],
                   "language_count": 0, "source": "shared_sentences"}
            out.append(labelled(row, left, hr, other))
    return out, dict(sorted(counts.items()))


def apply(rows: list[dict], classes: list[str], section: dict) -> tuple[list[dict], dict]:
    """Every step of [training.shared_labels] on the single-language rows, and the counts."""
    words = load_words(section["words"])
    out, counts = relabel(rows, classes, words)
    if section.get("sentences"):
        more, found = added(section["sentences"], rows, classes, words)
        out, counts = out + more, {**counts, **found}
    return out, counts


def model_settings(cfg: dict) -> dict:
    """What a model needs to learn these labels: settings of langid32-train, for options not given to it."""
    section = cfg["training"]["shared_labels"]
    return {"out_of_scope_output": "neighbours", "neighbour_codes": list(section["neighbour_outputs"]), "clusters": list(section["clusters"]),
            "shared_leans": True}

