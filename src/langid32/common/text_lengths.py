"""Text length on one scale for all languages (config/text-lengths.toml).

A length in English-equivalent characters is the number of characters divided by the language's
factor: how much longer or shorter its translation of the same sentences is than the English one.
"""
from __future__ import annotations

import tomllib
from bisect import bisect_right
from pathlib import Path

from langid32.common.settings import REPO_ROOT

DEFAULT = REPO_ROOT / "config" / "text-lengths.toml"


def load_lengths(path: Path | None = None) -> dict:
    settings = tomllib.loads(Path(path or DEFAULT).read_text(encoding="utf-8"))
    bands = settings["bands"]
    edges, shares, joined = bands["edges"], bands["shares"], bands["joined"]
    if edges != sorted(set(edges)) or len(shares) != len(edges) - 1 or len(joined) != len(shares):
        raise ValueError("text-lengths: edges must increase, with one share and one joined part per band")
    if abs(sum(shares) - 1) > 1e-9 or min(shares) <= 0 or not all(0 <= j <= 1 for j in joined):
        raise ValueError("text-lengths: shares must be positive and sum to 1, joined parts lie in [0, 1]")
    if any(not 0.1 < value < 3 for table in settings["factors"].values() for value in table.values()):
        raise ValueError("text-lengths: implausible factor")
    return settings


def factor(settings: dict, code: str, near=()) -> float:
    """The factor of a language: its own, that of its closest in-scope relative in the same
    script, or the median of its script. Codes are ours (fr) or FineWeb-2's (bre_Latn)."""
    tables = settings["factors"]
    if code in tables["in_scope"]:
        return float(tables["in_scope"][code])
    if code in tables["out_of_scope"]:
        return float(tables["out_of_scope"][code])
    script = code.rpartition("_")[2]
    other_scripts = {"bg": "Cyrl", "ru": "Cyrl", "el": "Grek", "ar": "Arab", "zh": "Hani", "ja": "Jpan", "ko": "Hang"}
    for language in near:
        if other_scripts.get(language, "Latn") == script:
            return float(tables["in_scope"][language])
    return float(tables["script"].get(script, 1.0))


def band_of(length: float, edges: list[float]) -> int:
    """Index of the band, -1 when shorter than the first edge, len(edges) - 1 when past the last."""
    if length == edges[-1]:
        return len(edges) - 2
    return bisect_right(edges, length) - 1
