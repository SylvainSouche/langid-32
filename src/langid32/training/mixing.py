"""Build multi-language excerpts whose target marks every included language as present."""
from __future__ import annotations

import hashlib
import random
from collections import defaultdict


def is_mixable(text: str, min_chars: int, max_chars: int, max_utf8_bytes: int) -> bool:
    """Only short, complete sentences are mixed so up to five fit the byte model's window."""
    return min_chars <= len(text) <= max_chars and len(text.encode("utf-8")) <= max_utf8_bytes


def per_anchor_counts(per_anchor_total: int, shares: dict[int, float]) -> dict[int, int]:
    """Split a per-anchor-language mixture count across 2..5-language cardinalities."""
    return {cardinality: max(1, round(per_anchor_total * share))
            for cardinality, share in sorted(shares.items())}


def make_mixtures(pools: dict[str, list[dict]], languages: list[str],
                  counts: dict[int, int], rng: random.Random, *,
                  split: str, seed_tag: str) -> list[dict]:
    """Return mixture rows; each anchor language gets counts[k] excerpts with k languages.

    Rows in ``pools`` need ``text`` and ``id``. Sentences are drawn without replacement
    per language until the pool is exhausted, then the pool is reused in the same order.
    """
    missing = [language for language in languages if not pools.get(language)]
    if missing:
        raise ValueError(split + " split has no mixable sentences for: " + ", ".join(missing))
    shuffled = {}
    for language in languages:
        values = list(pools[language])
        rng.shuffle(values)
        shuffled[language] = values
    cursors: dict[str, int] = defaultdict(int)
    rows = []
    for cardinality, per_anchor in sorted(counts.items()):
        for anchor in languages:
            others = [language for language in languages if language != anchor]
            for _ in range(per_anchor):
                chosen = [anchor] + rng.sample(others, cardinality - 1)
                rng.shuffle(chosen)
                texts, source_ids = [], []
                for language in chosen:
                    pool = shuffled[language]
                    row = pool[cursors[language] % len(pool)]
                    cursors[language] += 1
                    texts.append(row["text"])
                    source_ids.append(str(row["id"]))
                digest = hashlib.sha256(
                    (seed_tag + "\0" + split + "\0" + "\0".join(source_ids)).encode("utf-8")
                ).hexdigest()
                rows.append({
                    "id": digest, "text": " ".join(texts), "split": split,
                    "languages": sorted(chosen),
                    "labels": [int(language in chosen) for language in languages],
                    "source_ids": source_ids, "language_count": cardinality,
                    "source": "mix",
                })
    return rows
