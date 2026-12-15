#!/usr/bin/env python3
"""Split the training rows into N non-overlapping client partitions for federated training.

Federated rule: a client (one CI cell, one Flower SuperNode) reads only its own partition and
keeps no copy of any other. So the split is done once, here, and each partition is its own file:
a client downloads ``partition-<i>.parquet`` and nothing else (never the whole dataset filtered).

Rows are assigned by a hash of their id (BLAKE2b, stable across runs and machines), which gives
every partition every language, mixed rows aside: only single-language rows (and name-only rows)
are partitioned; each client builds its own mixes from its own rows, as central training does.
Validation and test rows are never partitioned: they stay with the server (validation) and the
final evaluation (test).

    .venv/bin/python training/make_fl_partitions.py --data runs/r6/training-data-45k \
        --partitions 256 --output runs/fl/partitions
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from langid32.common.prepared import load_prepared


def partition_of(row_id: str, partitions: int) -> int:
    digest = hashlib.blake2b(row_id.encode("utf-8"), digest_size=8, person=b"langid32-fl").digest()
    return int.from_bytes(digest, "big") % partitions


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--partitions", type=int, default=256)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest, classes, splits = load_prepared(args.data)
    train = splits["train"]
    del splits
    rows = train.take(np.flatnonzero(train.language_counts <= 1))
    owner = np.fromiter((partition_of(i, args.partitions) for i in rows.ids), dtype=np.int64, count=len(rows))
    args.output.mkdir(parents=True, exist_ok=True)
    sizes = []
    for part in range(args.partitions):
        index = np.flatnonzero(owner == part)
        table = pa.table({
            "id": [rows.ids[i] for i in index],
            "text": [rows.texts[i] for i in index],
            "labels": pa.array([rows.labels[i].tolist() for i in index], type=pa.list_(pa.int8())),
            "source": [rows.sources[i] for i in index]})
        pq.write_table(table, args.output / f"partition-{part:03d}.parquet", compression="zstd")
        sizes.append(len(index))
    source_manifest = (args.data / "dataset-manifest.json").read_bytes()
    (args.output / "partitions.json").write_text(json.dumps({
        "partitions": args.partitions, "classes": classes, "rows": len(rows),
        "rows_per_partition": {"min": min(sizes), "max": max(sizes), "mean": sum(sizes) / len(sizes)},
        "assignment": "blake2b(row id, digest 8, person 'langid32-fl') mod partitions",
        "builder": manifest.get("builder", {}),
        "source_manifest_sha256": hashlib.sha256(source_manifest).hexdigest(),
        "rule": "a client reads only its own partition file; validation and test are not partitioned"},
        indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"partitions": args.partitions, "rows": len(rows), "min": min(sizes), "max": max(sizes)}))


if __name__ == "__main__":
    main()
