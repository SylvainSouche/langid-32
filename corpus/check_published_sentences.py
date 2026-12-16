#!/usr/bin/env python3
"""Find sentences in another of our languages among the published rows and inside web passages.

A sentence cut from a document takes the document's language, so an English title ends up filed as
Norwegian. This runs [acquisition.whole_sentence_check] (four detectors must agree) on every
published row, and on every sentence of the longer rows, which are cut into sentences to even out
text lengths. It writes normalized hashes, never text:

    {"<language>": {"rows": {hash: other language}, "sentences": {hash: other language}}}
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.out_of_scope import normalized_hash, split_sentences  # noqa: E402
from langid32.common.settings import load_config  # noqa: E402
from langid32.corpus.language_check import whole_sentence_check_from_config  # noqa: E402


def found_in(check, texts: list[str], language: str, size: int = 4096) -> dict[str, str]:
    found = {}
    for start in range(0, len(texts), size):
        part = texts[start:start + size]
        found.update({normalized_hash(t): other for t, other in zip(part, check.check(part, language)) if other})
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True, help="Folder with one Parquet per language")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config = load_config(args.config)
    check = whole_sentence_check_from_config(config)
    if check is None:
        raise SystemExit("[acquisition.whole_sentence_check] is disabled")
    result = {}
    for language in config["project"]["languages"]:
        texts = pq.read_table(args.data / f"{language}.parquet", columns=["sentence"]).column("sentence").to_pylist()
        pieces = sorted({s for t in texts for parts in [split_sentences(t)] if len(parts) > 1 for s in parts})
        result[language] = {"rows": found_in(check, texts, language), "sentences": found_in(check, pieces, language)}
        counts = {kind: f"{len(v)} of {n} {dict(Counter(v.values()).most_common(4))}"
                  for (kind, v), n in zip(result[language].items(), (len(texts), len(pieces)))}
        print(language, counts, flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
