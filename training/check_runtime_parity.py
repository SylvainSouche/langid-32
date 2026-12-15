#!/usr/bin/env python3
"""Check that an exported model (langid32.runtime) gives PyTorch's scores and decisions.

Scores the same test texts with the PyTorch checkpoint and with the exported file, and reports
the largest score difference, the share of texts with identical detected sets, and speed on
one CPU thread for the runtime.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def test_texts(data: Path, count: int, seed: int = 0) -> list[str]:
    texts = []
    for path in sorted(data.glob("*.parquet")):
        table = pq.read_table(path, columns=["text", "split"]).to_pydict()
        texts += [t for t, s in zip(table["text"], table["split"]) if s == "test"]
    return random.Random(seed).sample(texts, min(count, len(texts)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--exported", required=True, type=Path)
    parser.add_argument("--data", required=True, type=Path, help="prepared training data (test split)")
    parser.add_argument("--count", type=int, default=2000)
    args = parser.parse_args()
    import torch
    torch.set_num_threads(1)
    from langid32.training.inference import LanguageIdentifier as TorchModel
    from langid32.runtime import load

    texts = test_texts(args.data, args.count)
    reference = TorchModel(args.checkpoint, device="cpu")
    exported = load(args.exported)
    assert exported.classes == reference.classes
    want = reference.scores(texts)
    start = time.perf_counter()
    got = exported.scores(texts)
    seconds = time.perf_counter() - start
    same = sum(a.keys() == b.keys() for a, b in zip(reference.detect(texts), exported.detect(texts)))
    report = {"checkpoint": str(args.checkpoint), "exported": str(args.exported),
              "bytes": args.exported.stat().st_size, "texts": len(texts),
              "max_score_difference": float(np.abs(want - got).max()),
              "identical_decisions": same / len(texts),
              "runtime_texts_per_second": round(len(texts) / seconds, 1)}
    print(json.dumps(report))


if __name__ == "__main__":
    main()
