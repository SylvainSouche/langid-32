#!/usr/bin/env python3
"""Emit the FIFO JQL worker matrix and source-profile runtime settings."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from langid32.settings import load_config

# Operational partitioning, intentionally independent of the source-policy TOML.
LOGICAL_SHARDS = 256
MAX_PARALLEL_WORKERS = 20
MATRIX_CELLS = 96
RESERVED_WATCHDOG_CELLS = 4


def main() -> None:
    config = load_config()
    jql = config["jql"]
    max_seconds = int(jql["max_seconds"])
    shard_batch_rows = int(jql["shard_batch_rows"])
    job_timeout = int(jql["job_timeout_minutes"])
    work_budget = job_timeout - int(jql["upload_buffer_minutes"])
    python_version = jql["python_version"]
    short_retention = int(jql["short_artifact_retention_days"])
    retention = int(config["execution"]["artifact_retention_days"])
    matrix = {"include": [{"index": i} for i in range(MATRIX_CELLS)]}
    output = os.environ.get("GITHUB_OUTPUT")
    if not output:
        raise SystemExit("GITHUB_OUTPUT is required")
    with open(output, "a", encoding="utf-8") as stream:
        stream.write("matrix=" + json.dumps(matrix, separators=(",", ":")) + chr(10))
        stream.write(f"logical_shards={LOGICAL_SHARDS}" + chr(10))
        stream.write(f"max_parallel={MAX_PARALLEL_WORKERS}" + chr(10))
        stream.write(f"max_seconds={max_seconds}" + chr(10))
        stream.write(f"shard_batch_rows={shard_batch_rows}" + chr(10))
        stream.write(f"job_timeout_minutes={job_timeout}" + chr(10))
        stream.write(f"work_budget_minutes={work_budget}" + chr(10))
        stream.write(f"python_version={python_version}" + chr(10))
        stream.write(f"short_retention_days={short_retention}" + chr(10))
        stream.write(f"retention_days={retention}" + chr(10))
    print(json.dumps({
        "logical_shards": LOGICAL_SHARDS,
        "max_parallel_workers": MAX_PARALLEL_WORKERS,
        "matrix_cells": MATRIX_CELLS,
        "reserved_watchdog_cells": RESERVED_WATCHDOG_CELLS,
        "max_seconds": max_seconds,
        "shard_batch_rows": shard_batch_rows,
        "job_timeout_minutes": job_timeout,
        "work_budget_minutes": work_budget,
        "python_version": python_version,
        "short_retention_days": short_retention,
        "retention_days": retention,
        "matrix": matrix,
    }))


if __name__ == "__main__":
    main()
