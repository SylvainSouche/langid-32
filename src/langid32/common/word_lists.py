"""Word lists of close languages: which languages a sentence can be in (config/word-lists/)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from langid32.common.settings import REPO_ROOT

WORD = re.compile(r"[^\W\d_]+")
LANGUAGES = ("hr", "bs", "sr")


def load_words(path: str | Path) -> dict[str, frozenset]:
    path = Path(path)
    path = path if path.is_absolute() else REPO_ROOT / path
    return {word: frozenset(fits.split("+")) for word, fits in json.loads(path.read_text(encoding="utf-8")).items()}


def fits(text: str, words: dict[str, frozenset], languages=LANGUAGES) -> tuple[frozenset, int]:
    """(languages that every word of the text allows, number of telling words)."""
    left, telling = frozenset(languages), 0
    for word in WORD.findall(text.lower()):
        if word in words:
            left &= words[word]
            telling += 1
    return left, telling
