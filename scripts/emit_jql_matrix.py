#!/usr/bin/env python3
"""Emit the JQL worker matrix and all runtime settings from the selected TOML."""
from __future__ import annotations
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from langid32.settings import load_config

def main() -> None:
    config = load_config()
    jql = config["jql"]
    cells = int(jql["matrix_cells"])
    parallel = int(jql["max_parallel_workers"])
    watchdogs = int(jql["reserved_watchdog_cells"])
    shards = int(jql["logical_shards"])
    timeout = int(jql["job_timeout_minutes"])
    upload_buffer = int(jql["upload_buffer_minutes"])
    budget = timeout - upload_buffer
    values = {
        "matrix_cells": cells, "max_parallel_workers": parallel, "max_parallel": parallel,
        "reserved_watchdog_cells": watchdogs, "reserved_watchdog_start": cells-watchdogs,
        "logical_shards": shards, "queue_batch_size": int(jql["queue_batch_size"]),
        "queue_lease_minutes": int(jql["queue_lease_minutes"]),
        "queue_cas_retries": int(jql["queue_cas_retries"]),
        "queue_max_attempts": int(jql["queue_max_attempts"]),
        "batch_work_budget_minutes": int(jql["batch_work_budget_minutes"]),
        "batch_start_reserve_seconds": int(jql["batch_start_reserve_seconds"]),
        "max_seconds": int(jql["max_seconds"]),
        "shard_batch_rows": int(jql["shard_batch_rows"]),
        "job_timeout_minutes": timeout, "work_budget_minutes": budget,
        "worker_torch_threads": int(jql["cpu_torch_threads"]),
        "python_version": str(jql["python_version"]),
        "short_retention_days": int(jql["short_artifact_retention_days"]),
        "retention_days": int(config["execution"]["artifact_retention_days"]),
    }
    if cells < 1 or not 1 <= parallel <= cells or not 0 <= watchdogs < cells:
        raise SystemExit("Invalid JQL matrix, concurrency or watchdog configuration")
    if shards < 1 or values["queue_batch_size"] < 1:
        raise SystemExit("JQL shard and queue batch sizes must be positive")
    if values["queue_lease_minutes"]*60 <= values["batch_work_budget_minutes"]*60:
        raise SystemExit("JQL queue lease must exceed the batch work budget")
    if values["queue_cas_retries"] < 1 or values["queue_max_attempts"] < 1:
        raise SystemExit("JQL queue retry limits must be positive")
    if values["batch_work_budget_minutes"] < 1 or values["batch_start_reserve_seconds"] < 0:
        raise SystemExit("Invalid JQL batch time budget")
    if timeout <= upload_buffer or budget < values["batch_work_budget_minutes"]:
        raise SystemExit("JQL worker budget cannot fit one complete batch")
    if values["worker_torch_threads"] < 1 or values["max_seconds"] < 1:
        raise SystemExit("JQL inference thread count and scoring limit must be positive")
    values["matrix"] = {"include": [{"index": i} for i in range(cells)]}
    output = os.environ.get("GITHUB_OUTPUT")
    if not output:
        raise SystemExit("GITHUB_OUTPUT is required")
    with open(output, "a", encoding="utf-8") as stream:
        for key, value in values.items():
            stream.write(f"{key}={json.dumps(value, separators=(',', ':')) if key == 'matrix' else value}\n")
    print(json.dumps(values, sort_keys=True))
if __name__ == "__main__":
    main()
