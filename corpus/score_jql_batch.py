#!/usr/bin/env python3
"""Score one FIFO batch of deterministic JQL Parquet shards with one model load."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shards-dir", type=Path, required=True)
    parser.add_argument("--shard-ids", required=True, help="Comma-separated deterministic shard indices")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--worker-tag", required=True)
    parser.add_argument("--claim-token", required=True)
    parser.add_argument("--max-seconds", type=int, required=True)
    parser.add_argument("--torch-threads", type=int, required=True)
    parser.add_argument("--work-budget-seconds", type=int, required=True)
    parser.add_argument("--watchdog-reference", type=float, required=True)
    parser.add_argument("--watchdog-fraction", type=float, required=True)
    parser.add_argument("--watchdog-window-seconds", type=int, required=True)
    parser.add_argument("--watchdog-consecutive-windows", type=int, required=True)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="cpu")
    args = parser.parse_args()

    shard_ids = [int(value) for value in args.shard_ids.split(",") if value.strip()]
    if not shard_ids or len(shard_ids) != len(set(shard_ids)):
        raise SystemExit("Shard batch must contain unique shard indices")
    shard_paths = [args.shards_dir / f"shard-{index:02d}.parquet" for index in shard_ids]
    if any(not path.is_file() for path in shard_paths):
        raise SystemExit("One or more claimed JQL shard files are missing")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    batch_tag = f"batch-{min(shard_ids):03d}-{max(shard_ids):03d}-worker-{args.worker_tag}"
    work = args.output_dir / "_work" / batch_tag
    batch_output = args.output_dir / "_staging" / batch_tag
    work.mkdir(parents=True, exist_ok=True)
    batch_output.mkdir(parents=True, exist_ok=True)
    batch_input = work / "batch-input.parquet"
    batch_ratings = work / "batch-ratings.csv"
    batch_manifest = batch_ratings.with_suffix(batch_ratings.suffix + ".manifest.json")
    slow_log = work / "slow-sentences.jsonl"

    tables = [pq.read_table(path, columns=["id", "lang", "sentence"]) for path in shard_paths]
    combined = pa.concat_tables(tables, promote_options="default")
    if combined.num_rows != sum(table.num_rows for table in tables):
        raise SystemExit("Combined JQL batch row count mismatch")
    pq.write_table(combined, batch_input, compression="zstd", use_dictionary=True)
    expected_ids = set()
    for table in tables:
        expected_ids.update(str(value) for value in table.column("id").to_pylist())
    if len(expected_ids) != combined.num_rows:
        raise SystemExit("Duplicate IDs found across claimed JQL shards")

    scorer = Path(__file__).resolve().with_name("score_jql_parquet.py")
    started = time.monotonic()
    invocation = 0
    status = 1
    try:
        while time.monotonic() - started < args.work_budget_seconds:
            invocation += 1
            remaining = int(args.work_budget_seconds - (time.monotonic() - started))
            if remaining <= 90:
                break
            command = [
                sys.executable, str(scorer),
                "--input", str(batch_input),
                "--output", str(batch_ratings),
                "--device", args.device,
                "--config", str(args.config),
                "--max-seconds", str(args.max_seconds),
                "--torch-threads", str(args.torch_threads),
                "--max-runtime-seconds", str(remaining - 60),
                "--slow-shard-reference-rows-per-second", str(args.watchdog_reference),
                "--slow-shard-min-fraction", str(args.watchdog_fraction),
                "--slow-shard-window-seconds", str(args.watchdog_window_seconds),
                "--slow-shard-consecutive-windows", str(args.watchdog_consecutive_windows),
                "--resume",
            ]
            print(f"JQL_BATCH_SCORER_INVOCATION={invocation} shards={shard_ids}", flush=True)
            status = subprocess.run(command, check=False).returncode
            if status == 0:
                break
            if status == 75:
                continue
            if status == 77:
                print("JQL_BATCH_WATCHDOG_ABORT", flush=True)
                return 77
            print(f"JQL_BATCH_SCORER_FAILED exit={status}", flush=True)
            return status
        if status != 0:
            print("JQL_BATCH_WORK_BUDGET_EXHAUSTED", flush=True)
            return 76

        manifest = json.loads(batch_manifest.read_text(encoding="utf-8"))
        ratings_by_id = {}
        with batch_ratings.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != ["id", "language", "ratings"]:
                raise SystemExit("Combined JQL ratings CSV has an unexpected schema")
            for row in reader:
                row_id = str(row["id"])
                if not row_id or row_id in ratings_by_id:
                    raise SystemExit(f"Duplicate or empty combined rating ID: {row_id!r}")
                ratings_by_id[row_id] = row
        if set(ratings_by_id) != expected_ids:
            raise SystemExit(
                f"Combined batch coverage mismatch: missing={len(expected_ids-set(ratings_by_id))}, "
                f"extra={len(set(ratings_by_id)-expected_ids)}"
            )

        for shard_id, shard_path, table in zip(shard_ids, shard_paths, tables):
            shard_ids_set = {str(value) for value in table.column("id").to_pylist()}
            output_csv = batch_output / f"shard-{shard_id:02d}.csv"
            temporary = output_csv.with_suffix(".csv.tmp")
            with temporary.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=["id", "language", "ratings"])
                writer.writeheader()
                for row_id in table.column("id").to_pylist():
                    key = str(row_id)
                    if key not in shard_ids_set:
                        raise SystemExit(f"Shard {shard_id} internal ID mismatch")
                    writer.writerow(ratings_by_id[key])
            temporary.replace(output_csv)
            shard_manifest = dict(manifest)
            shard_manifest.update({
                "shard_index": shard_id,
                "claim_token": args.claim_token,
                "input_file": shard_path.name,
                "input_sha256": sha256(shard_path),
                "input_rows": table.num_rows,
                "scored_rows": table.num_rows,
            })
            manifest_path = output_csv.with_suffix(output_csv.suffix + ".manifest.json")
            manifest_tmp = manifest_path.with_suffix(manifest_path.suffix + ".tmp")
            manifest_tmp.write_text(json.dumps(shard_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            manifest_tmp.replace(manifest_path)

        if slow_log.is_file() and slow_log.stat().st_size:
            shutil.copy2(slow_log, batch_output / f"slow-sentences-{batch_tag}.jsonl")
        print(json.dumps({
            "event": "JQL_BATCH_COMPLETE",
            "shards": shard_ids,
            "rows": combined.num_rows,
            "scored_rows": len(ratings_by_id),
            "model_loads": invocation,
            "elapsed_seconds": round(time.monotonic() - started, 2),
        }, sort_keys=True), flush=True)
        return 0
    finally:
        batch_input.unlink(missing_ok=True)
        if status == 0:
            batch_ratings.unlink(missing_ok=True)
            batch_manifest.unlink(missing_ok=True)
            slow_log.unlink(missing_ok=True)
            try:
                work.rmdir()
                work.parent.rmdir()
            except OSError:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
