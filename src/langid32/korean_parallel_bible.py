"""Pinned adapter metadata and parser for the Korean Parallel Bible corpus."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterator

REPOSITORY = "jungyeul/korean-parallel-corpora"
REVISION = "a1fb53dc5216f3a2d07d973456d8921ed23c88c6"
KOREAN_PATH = "bible/bible-all.kr.txt"
ENGLISH_PATH = "bible/bible-all.en.txt"
KOREAN_URL = f"https://raw.githubusercontent.com/{REPOSITORY}/{REVISION}/{KOREAN_PATH}"
ENGLISH_URL = f"https://raw.githubusercontent.com/{REPOSITORY}/{REVISION}/{ENGLISH_PATH}"
LICENCE = "CC-BY-SA-3.0"
CITATION = "Park, Hong & Cha (2016), Korean Language Resources for Everyone, PACLIC 30"
_LINE = re.compile(r"^\*\s+(\S+)\s{2,}(.*)$")


def iter_korean_verses(path: Path) -> Iterator[tuple[str, str]]:
    """Yield (verse_key, Korean text); reject malformed or duplicate keys."""
    seen: set[str] = set()
    with path.open("r", encoding="utf-8-sig", newline=None) as stream:
        for line_number, raw in enumerate(stream, 1):
            line = raw.rstrip("\r\n")
            if not line.strip():
                continue
            match = _LINE.match(line)
            if not match:
                raise ValueError(f"{path}:{line_number}: malformed verse row")
            key, text = match.groups()
            text = text.strip()
            if not text:
                raise ValueError(f"{path}:{line_number}: empty Korean verse {key}")
            if key in seen:
                raise ValueError(f"{path}:{line_number}: duplicate verse key {key}")
            seen.add(key)
            yield key, text
