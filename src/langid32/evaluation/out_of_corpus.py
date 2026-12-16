"""Shared pieces for out-of-corpus tests: sentence splitting, corpus overlap, summaries."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

# Sentence ends: Latin/Cyrillic/Greek/Arabic punctuation followed by space, or CJK/Devanagari
# full stops (no space needed). Thai has no sentence punctuation; its lines stay whole.
_SENTENCE_END = re.compile(r"(?<=[.!?…;؟۔])\s+|(?<=[。！？।])")
_WHITESPACE = re.compile(r"\s+")


def normalize(text: str) -> str:
    return _WHITESPACE.sub(" ", unicodedata.normalize("NFKC", text)).strip().casefold()


def text_hash(text: str) -> str:
    return hashlib.sha256(normalize(text).encode("utf-8")).hexdigest()


def corpus_hashes(corpus_dir: Path) -> set[str]:
    """Hashes of every corpus sentence, to drop test sentences the models may have seen.

    Reads corpus files (column `sentence`) and prepared training files (column `text`)."""
    hashes = set()
    for path in sorted(corpus_dir.glob("*.parquet")):
        file = pq.ParquetFile(path)
        column = "sentence" if "sentence" in file.schema_arrow.names else "text"
        for batch in file.iter_batches(columns=[column], batch_size=65536):
            hashes.update(text_hash(s) for s in batch.column(0).to_pylist() if s)
    return hashes


def paragraphs(plain_text: str) -> list[str]:
    """Body paragraphs of a MediaWiki plain-text extract, without headings."""
    result = []
    for line in plain_text.splitlines():
        line = line.strip()
        if not line or line.startswith("=") or len(line.split()) < 3 and len(line) < 40:
            continue
        result.append(line)
    return result


def sentences(paragraph: str, minimum_characters: int) -> list[str]:
    parts = (part.strip() for part in _SENTENCE_END.split(paragraph))
    return [part for part in parts if len(part) >= minimum_characters]


def summarize(scores: np.ndarray, thresholds: np.ndarray, classes: list[str],
              expected: str | None) -> dict:
    """Detection summary for texts in one language.

    ``expected`` is the in-scope label, or None for an out-of-scope language.
    """
    detected = scores >= thresholds
    n = int(len(scores))
    none = int((~detected.any(1)).sum())
    others = Counter()
    for row in detected:
        for j in np.flatnonzero(row):
            if classes[j] != expected and not (expected is None and classes[j] == "other"):
                others[classes[j]] += 1
    result = {"texts": n, "no_language_detected": none / n if n else None,
              "detected_instead": {k: v / n for k, v in others.most_common(5)}}
    if expected is None:
        # Rejected = none of the 34 detected; "other" (out of scope) is the right answer.
        in_scope = [j for j, c in enumerate(classes) if c != "other"]
        result["rejection_rate"] = float((~detected[:, in_scope].any(1)).mean()) if n else None
        if "other" in classes:
            result["other_detected"] = float(detected[:, classes.index("other")].mean()) if n else None
        return result
    j = classes.index(expected)
    other = detected.copy()
    other[:, j] = False
    result["detection_rate"] = float(detected[:, j].mean()) if n else None
    result["exact_match"] = float((detected[:, j] & ~other.any(1)).mean()) if n else None
    result["wrong_language_rate"] = float(other.any(1).mean()) if n else None
    return result


def markdown_table(report: dict) -> str:
    """One row per test language, one column group per model."""
    models = report["models"]
    lines = ["| Language | Scope | Sentences | " + " | ".join(
        f"{m.upper()} detected / wrong / none" for m in models) + " |",
        "|---|---|---:|" + "---|" * len(models)]
    for language, item in report["languages"].items():
        cells = []
        for m in models:
            s = item["sentences"].get(m)
            if s is None or not s["texts"]:
                cells.append("—")
            elif item["scope"] == "in":
                cells.append(f"{s['detection_rate']:.0%} / {s['wrong_language_rate']:.0%} / {s['no_language_detected']:.0%}")
            else:
                top = ", ".join(f"{k} {v:.0%}" for k, v in list(s["detected_instead"].items())[:2])
                cells.append(f"rejected {s['rejection_rate']:.0%}" + (f"; {top}" if top else ""))
        lines.append(f"| {language} | {item['scope']} | {item['sentence_count']} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
