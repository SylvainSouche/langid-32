#!/usr/bin/env python3
"""Run the three balanced JQL-Edu regression heads on a langid-32 Parquet sample.

Output CSV columns are exactly: id, language, ratings.
The ratings cell is a JSON object containing the three independent head scores.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time
import platform
import shutil
import threading

try:
    import psutil
except ImportError:  # Optional: /proc remains available on Linux.
    psutil = None
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from langid32.common.settings import load_config

import pandas as pd
import torch
import torch.nn as nn
import huggingface_hub
import transformers
from huggingface_hub import HfApi, hf_hub_download
from transformers import AutoConfig, AutoModel, AutoTokenizer

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_manifest(path: Path, manifest: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


class RegressionHead(nn.Module):
    """Architecture from JQL-AI/JQL-Annotation-Pipeline."""
    def __init__(self, input_dim: int, hidden_dim: int):
        super().__init__()
        self.layer1 = nn.Linear(input_dim, hidden_dim)
        self.relu = nn.ReLU()
        self.layer2 = nn.Linear(hidden_dim, 1)

    def forward(self, x):
        return self.layer2(self.relu(self.layer1(x)))


def load_head(path: str, device: torch.device, dtype: torch.dtype, jql_cfg: dict) -> nn.Module:
    model = RegressionHead(jql_cfg["embedding_dimension"], jql_cfg["head_hidden_dimension"])
    checkpoint = torch.load(path, map_location="cpu", weights_only=False)
    state = checkpoint.get("state_dict", checkpoint)
    # Lightning checkpoints from the upstream project use these unprefixed keys.
    model.load_state_dict(state, strict=True)
    return model.to(device=device, dtype=dtype).eval()


def main():
    process_started = time.monotonic()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, type=Path, help="Input Parquet")
    ap.add_argument("--output", required=True, type=Path, help="Output CSV")
    ap.add_argument("--batch-size", type=int, default=None)
    ap.add_argument("--max-length", type=int, default=None)
    ap.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    ap.add_argument("--max-rows", type=int, default=None, help="Optional smoke-test row limit")
    ap.add_argument("--torch-threads", type=int, default=None, help="CPU intra-op threads")
    ap.add_argument("--max-seconds", type=int, default=None, help="Maximum inference time for this resumable batch")
    ap.add_argument("--max-runtime-seconds", type=int, default=None, help="Hard cap for the complete process invocation, including model loading")
    ap.add_argument("--slow-shard-reference-rows-per-second", type=float, default=None)
    ap.add_argument("--slow-shard-min-fraction", type=float, default=None)
    ap.add_argument("--slow-shard-window-seconds", type=int, default=None)
    ap.add_argument("--slow-shard-consecutive-windows", type=int, default=None)
    ap.add_argument("--resume", action="store_true", help="Append to an existing ratings CSV and skip completed IDs")
    ap.add_argument("--config", type=Path, default=Path(os.environ.get("LANGID32_CONFIG", ROOT / "config/langid32.toml")))
    ap.add_argument("--head-repo", default=None)
    args = ap.parse_args()
    jql_cfg = load_config(args.config)["jql"]
    runtime = {
        "python_version": platform.python_version(),
        "torch_version": torch.__version__,
        "transformers_version": transformers.__version__,
        "huggingface_hub_version": huggingface_hub.__version__,
    }
    if not runtime["python_version"].startswith(str(jql_cfg["python_version"]) + "."):
        raise SystemExit(f"JQL requires Python {jql_cfg['python_version']}, found {runtime['python_version']}")
    if runtime["torch_version"].split("+")[0] != jql_cfg["torch_version"]:
        raise SystemExit(f"JQL requires torch {jql_cfg['torch_version']}, found {runtime['torch_version']}")
    if runtime["transformers_version"] != jql_cfg["transformers_version"]:
        raise SystemExit(f"JQL requires transformers {jql_cfg['transformers_version']}, found {runtime['transformers_version']}")
    if runtime["huggingface_hub_version"] != jql_cfg["huggingface_hub_version"]:
        raise SystemExit(f"JQL requires huggingface_hub {jql_cfg['huggingface_hub_version']}, found {runtime['huggingface_hub_version']}")
    args.batch_size = args.batch_size if args.batch_size is not None else jql_cfg["inference_batch_size"]
    args.max_length = args.max_length if args.max_length is not None else jql_cfg["max_token_length"]
    args.torch_threads = args.torch_threads if args.torch_threads is not None else jql_cfg["cpu_torch_threads"]
    args.max_rows = args.max_rows if args.max_rows is not None else jql_cfg["max_rows"]
    args.max_seconds = args.max_seconds if args.max_seconds is not None else int(jql_cfg["max_seconds"])
    args.slow_shard_reference_rows_per_second = (args.slow_shard_reference_rows_per_second if args.slow_shard_reference_rows_per_second is not None else float(jql_cfg["slow_shard_reference_rows_per_second"]))
    args.slow_shard_min_fraction = args.slow_shard_min_fraction if args.slow_shard_min_fraction is not None else float(jql_cfg["slow_shard_min_fraction"])
    args.slow_shard_window_seconds = args.slow_shard_window_seconds if args.slow_shard_window_seconds is not None else int(jql_cfg["slow_shard_window_seconds"])
    args.slow_shard_consecutive_windows = args.slow_shard_consecutive_windows if args.slow_shard_consecutive_windows is not None else int(jql_cfg["slow_shard_consecutive_windows"])
    args.head_repo = args.head_repo or jql_cfg["head_repository"]
    embedder_id = jql_cfg["embedder_model"]
    head_checkpoints = jql_cfg["head_checkpoints"]
    embedder_revision_requested = str(jql_cfg.get("embedder_revision", "main"))
    head_revision_requested = str(jql_cfg.get("head_repository_revision", "main"))

    if args.batch_size < 1:
        raise SystemExit("--batch-size must be positive")
    if args.torch_threads < 1:
        raise SystemExit("--torch-threads must be positive")
    if args.max_seconds < 1:
        raise SystemExit("--max-seconds must be positive")
    if args.slow_shard_reference_rows_per_second <= 0 or not 0 < args.slow_shard_min_fraction <= 1:
        raise SystemExit("Invalid slow-shard throughput baseline or fraction")
    if args.slow_shard_window_seconds < 1 or args.slow_shard_consecutive_windows < 1:
        raise SystemExit("Slow-shard watchdog window and consecutive-window count must be positive")
    if args.max_runtime_seconds is not None and args.max_runtime_seconds < 1:
        raise SystemExit("--max-runtime-seconds must be positive")
    torch.set_num_threads(args.torch_threads)
    if not args.input.is_file():
        raise SystemExit(f"Input not found: {args.input}")

    if args.device == "auto":
        if torch.cuda.is_available():
            device = torch.device("cuda")
        elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            device = torch.device("mps")
        else:
            device = torch.device("cpu")
    else:
        if args.device == "cuda" and not torch.cuda.is_available():
            raise SystemExit("CUDA requested but unavailable")
        if args.device == "mps" and not (
            getattr(torch.backends, "mps", None) and torch.backends.mps.is_available()
        ):
            raise SystemExit("MPS requested but unavailable")
        device = torch.device(args.device)

    frame = pd.read_parquet(args.input, columns=["id", "lang", "sentence"])
    if args.max_rows:
        frame = frame.head(args.max_rows)
    input_rows = int(len(frame))
    if frame.empty:
        raise SystemExit("Input Parquet contains no rows")
    if frame[["id", "lang", "sentence"]].isna().any().any():
        raise SystemExit("Input contains null id/lang/sentence values")

    # Resolve floating references once, then use only immutable commit SHAs for all downloads.
    api = HfApi()
    embedder_revision = api.model_info(embedder_id, revision=embedder_revision_requested).sha
    head_revision = api.model_info(args.head_repo, revision=head_revision_requested).sha
    if not embedder_revision or not head_revision:
        raise SystemExit("Could not resolve immutable Hugging Face model revisions")

    dtype_map = {"bfloat16": torch.bfloat16, "float32": torch.float32}
    dtype_name = str(jql_cfg["inference_dtype"])
    if dtype_name not in dtype_map:
        raise SystemExit(f"Unsupported configured JQL inference dtype: {dtype_name}")
    dtype = dtype_map[dtype_name]
    tokenizer = AutoTokenizer.from_pretrained(embedder_id, revision=embedder_revision)
    # The Arctic Embed remote implementation otherwise selects an xformers-only
    # memory-efficient attention path. Native PyTorch SDPA works on CPU and MPS.
    config = AutoConfig.from_pretrained(
        embedder_id, trust_remote_code=True, revision=embedder_revision
    )
    config.use_memory_efficient_attention = False
    config.unpad_inputs = False
    embedder = AutoModel.from_pretrained(
        embedder_id,
        config=config,
        trust_remote_code=True,
        revision=embedder_revision,
        torch_dtype=dtype,
        add_pooling_layer=False,
        attn_implementation="sdpa",
    ).to(device).eval()

    heads = {}
    checkpoint_hashes = {}
    for name in jql_cfg["judges"]:
        checkpoint_path = Path(hf_hub_download(
            repo_id=args.head_repo,
            filename=head_checkpoints[name],
            revision=head_revision,
        ))
        checkpoint_hashes[name] = sha256_file(checkpoint_path)
        heads[name] = load_head(str(checkpoint_path), device, dtype, jql_cfg)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = args.output.with_suffix(args.output.suffix + ".manifest.json")
    provenance = {
        "pipeline_source_sha": os.environ.get("LANGID32_SOURCE_SHA", "local"),
        "pipeline_source_run_id": os.environ.get("LANGID32_SOURCE_RUN_ID", "local"),
        "input_file": args.input.name,
        "input_sha256": sha256_file(args.input),
        "models": {
            "embedder_repository": embedder_id,
            "embedder_revision_requested": embedder_revision_requested,
            "embedder_revision_resolved": embedder_revision,
            "head_repository": args.head_repo,
            "head_revision_requested": head_revision_requested,
            "head_revision_resolved": head_revision,
        },
        "head_checkpoint_sha256": checkpoint_hashes,
        "scoring": {
            "judges": list(jql_cfg["judges"]),
            "embedding_dimension": int(jql_cfg["embedding_dimension"]),
            "head_hidden_dimension": int(jql_cfg["head_hidden_dimension"]),
            "max_token_length": args.max_length,
            "inference_batch_size": args.batch_size,
            "dtype": dtype_name,
            "pooling": "CLS",
            "normalization": "L2",
        },
        "runtime": runtime,
    }
    if args.resume and args.output.is_file():
        if not manifest_path.is_file():
            raise SystemExit("Cannot resume ratings without their model/input provenance manifest")
        previous_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for key, value in provenance.items():
            if previous_manifest.get(key) != value:
                raise SystemExit(f"Resume provenance mismatch for {key}")
    completed_ids = set()
    if args.resume and args.output.is_file():
        with args.output.open(encoding="utf-8", newline="") as existing:
            reader = csv.DictReader(existing)
            if reader.fieldnames != ["id", "language", "ratings"]:
                raise SystemExit("Existing ratings CSV has an unexpected schema")
            for row in reader:
                row_id = str(row["id"])
                if not row_id or row_id in completed_ids:
                    raise SystemExit("Existing ratings CSV contains an empty or duplicate ID")
                scores = json.loads(row["ratings"])
                if set(scores) != set(jql_cfg["judges"]):
                    raise SystemExit(f"Existing ratings row {row_id} is incomplete")
                completed_ids.add(row_id)
        frame = frame.loc[~frame["id"].astype(str).isin(completed_ids)].copy()
    if frame.empty:
        manifest = {**provenance, "schema_version": 1, "input_rows": input_rows,
                    "scored_rows": len(completed_ids), "updated_at": datetime.now(timezone.utc).isoformat()}
        write_manifest(manifest_path, manifest)
        print(f"All requested rows already have ratings in {args.output}")
        return 0

    mode = "a" if args.resume and args.output.is_file() else "w"
    with args.output.open(mode, encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["id", "language", "ratings"])
        if mode == "w":
            writer.writeheader()
        texts = frame["sentence"].astype(str).tolist()
        ids = frame["id"].astype(str).tolist()
        languages = frame["lang"].astype(str).tolist()
        batch_started = time.monotonic()
        watchdog_window_started = batch_started
        watchdog_window_rows = 0
        slow_watchdog_windows = 0
        slow_shard_threshold = (
            args.slow_shard_reference_rows_per_second * args.slow_shard_min_fraction
        )
        print(
            "Slow-shard watchdog: "
            f"reference={args.slow_shard_reference_rows_per_second:.2f} rows/s, "
            f"abort_below={slow_shard_threshold:.2f} rows/s for "
            f"{args.slow_shard_consecutive_windows} consecutive "
            f"{args.slow_shard_window_seconds}s windows",
            flush=True,
        )

        # Low-overhead, one-minute host/process telemetry. No sentence text or IDs
        # are logged; this is intended to distinguish CPU starvation, memory
        # pressure, and storage pressure on pathological runners.
        def sample_resources():
            while True:
                time.sleep(60)
                rss_kib = None
                mem_available = None
                process_cpu_seconds = round(time.process_time(), 1)
                if psutil is not None:
                    try:
                        process = psutil.Process()
                        rss_kib = round(process.memory_info().rss / 1024)
                        mem_available = psutil.virtual_memory().available
                        process_cpu_seconds = round(process.cpu_times().user + process.cpu_times().system, 1)
                    except (psutil.Error, OSError):
                        pass
                else:
                    # Linux fallback when psutil is not installed.
                    status = Path("/proc/self/status")
                    if status.is_file():
                        for line in status.read_text().splitlines():
                            if line.startswith("VmRSS:"):
                                rss_kib = int(line.split()[1])
                                break
                    meminfo = Path("/proc/meminfo")
                    if meminfo.is_file():
                        for line in meminfo.read_text().splitlines():
                            if line.startswith("MemAvailable:"):
                                mem_available = int(line.split()[1]) * 1024
                                break
                disk_free = shutil.disk_usage(args.output.parent).free
                sample = {
                    "event": "JQL_RESOURCE_SAMPLE",
                    "elapsed_seconds": round(time.monotonic() - process_started, 1),
                    "process_cpu_seconds": process_cpu_seconds,
                    "process_rss_kib": rss_kib,
                    "system_mem_available_bytes": mem_available,
                    "output_volume_free_bytes": disk_free,
                    "load_average": os.getloadavg() if hasattr(os, "getloadavg") else None,
                }
                print(json.dumps(sample, sort_keys=True), flush=True)

        threading.Thread(target=sample_resources, name="jql-resource-monitor", daemon=True).start()

        slow_sentence_log = args.output.parent / "slow-sentences.jsonl"
        logged_sentence_hashes = set()
        if slow_sentence_log.is_file():
            with slow_sentence_log.open(encoding="utf-8") as existing_log:
                for line in existing_log:
                    try:
                        logged = json.loads(line)
                        logged_sentence_hashes.add(
                            hashlib.sha256(logged["sentence"].encode("utf-8")).hexdigest()
                        )
                    except (json.JSONDecodeError, KeyError, TypeError):
                        raise SystemExit("Existing slow-sentence log is malformed")

        for start in range(0, len(texts), args.batch_size):
            batch_limit_reached = time.monotonic() - batch_started >= args.max_seconds
            runtime_limit_reached = (
                args.max_runtime_seconds is not None
                and time.monotonic() - process_started >= args.max_runtime_seconds
            )
            if batch_limit_reached or runtime_limit_reached:
                stream.flush()
                os.fsync(stream.fileno())
                manifest = {**provenance, "schema_version": 1,
                            "input_rows": input_rows,
                            "scored_rows": len(completed_ids),
                            "updated_at": datetime.now(timezone.utc).isoformat()}
                write_manifest(manifest_path, manifest)
                reason = "invocation runtime budget" if runtime_limit_reached else "inference batch time"
                print(
                    f"{reason} reached; completed {start}/{len(texts)} remaining rows",
                    flush=True,
                )
                raise SystemExit(75)
            batch_texts = texts[start:start + args.batch_size]
            batch_wall_started = time.monotonic()
            batch_cpu_started = time.process_time()
            tokenization_started = time.monotonic()
            tokens = tokenizer(
                batch_texts,
                max_length=args.max_length,
                padding="longest",
                truncation=True,
                return_tensors="pt",
            ).to(device)
            tokenization_seconds = time.monotonic() - tokenization_started
            token_lengths = tokens["attention_mask"].sum(dim=1).detach().cpu().tolist()
            inference_started = time.monotonic()
            with torch.inference_mode():
                output = embedder(**tokens)
                embeddings = torch.nn.functional.normalize(
                    output.last_hidden_state[:, 0], p=2, dim=1
                )
                batch_scores = {
                    name: head(embeddings).squeeze(1).detach().cpu().tolist()
                    for name, head in heads.items()
                }
            inference_seconds = time.monotonic() - inference_started

            for offset, (row_id, lang) in enumerate(zip(
                ids[start:start + len(batch_texts)],
                languages[start:start + len(batch_texts)],
            )):
                ratings = {name: round(float(batch_scores[name][offset]), jql_cfg["score_decimal_places"])
                           for name in jql_cfg["judges"]}
                writer.writerow({
                    "id": row_id,
                    "language": lang,
                    "ratings": json.dumps(ratings, separators=(",", ":")),
                })
            stream.flush()
            os.fsync(stream.fileno())
            completed_ids.update(ids[start:start + len(batch_texts)])
            manifest = {**provenance, "schema_version": 1,
                        "input_rows": input_rows,
                        "scored_rows": len(completed_ids),
                        "updated_at": datetime.now(timezone.utc).isoformat()}
            write_manifest(manifest_path, manifest)
            print(f"Scored {min(start + len(batch_texts), len(texts))}/{len(texts)} remaining rows",
                  flush=True)
            batch_elapsed = time.monotonic() - batch_wall_started
            batch_cpu_seconds = time.process_time() - batch_cpu_started
            batch_rows_per_second = len(batch_texts) / batch_elapsed
            # Preserve exact sentence text for targeted re-inference whenever a
            # batch falls below 10 sentences/s. Deduplicate by sentence content
            # across batches and resumable invocations for this shard.
            if batch_rows_per_second < 10.0:
                with slow_sentence_log.open("a", encoding="utf-8") as sentence_log:
                    for offset, (row_id, lang, sentence) in enumerate(zip(
                        ids[start:start + len(batch_texts)],
                        languages[start:start + len(batch_texts)],
                        batch_texts,
                    )):
                        sentence_hash = hashlib.sha256(sentence.encode("utf-8")).hexdigest()
                        if sentence_hash in logged_sentence_hashes:
                            continue
                        sentence_log.write(json.dumps({
                            "id": row_id,
                            "language": lang,
                            "sentence": sentence,
                            "batch_rows_per_second": round(batch_rows_per_second, 3),
                            "token_length": int(token_lengths[offset]),
                        }, ensure_ascii=False, sort_keys=True) + "\n")
                        logged_sentence_hashes.add(sentence_hash)
                    sentence_log.flush()
                    os.fsync(sentence_log.fileno())
                print(
                    f"SLOW_SENTENCE_LOG: batch_rate={batch_rows_per_second:.3f} "
                    f"sentences/s; unique full sentences saved to {slow_sentence_log}",
                    flush=True,
                )
            print(json.dumps({
                "event": "JQL_BATCH_METRICS",
                "batch_offset": start,
                "batch_rows": len(batch_texts),
                "token_length_min": min(token_lengths),
                "token_length_median": sorted(token_lengths)[len(token_lengths) // 2],
                "token_length_max": max(token_lengths),
                "tokenization_seconds": round(tokenization_seconds, 3),
                "inference_seconds": round(inference_seconds, 3),
                "batch_wall_seconds": round(batch_elapsed, 3),
                "batch_cpu_seconds": round(batch_cpu_seconds, 3),
                "rows_per_second": round(batch_rows_per_second, 3),
            }, sort_keys=True), flush=True)
            watchdog_window_rows += len(batch_texts)
            watchdog_now = time.monotonic()
            watchdog_elapsed = watchdog_now - watchdog_window_started
            if watchdog_elapsed >= args.slow_shard_window_seconds:
                window_rate = watchdog_window_rows / watchdog_elapsed
                if window_rate < slow_shard_threshold:
                    slow_watchdog_windows += 1
                else:
                    slow_watchdog_windows = 0
                print(
                    "SLOW_SHARD_WATCHDOG "
                    f"window_rate={window_rate:.3f} rows/s "
                    f"threshold={slow_shard_threshold:.3f} rows/s "
                    f"consecutive_slow_windows={slow_watchdog_windows}/"
                    f"{args.slow_shard_consecutive_windows}",
                    flush=True,
                )
                watchdog_window_started = watchdog_now
                watchdog_window_rows = 0
                if slow_watchdog_windows >= args.slow_shard_consecutive_windows:
                    print(
                        "SLOW_SHARD_ABORT: throughput remained below "
                        f"{slow_shard_threshold:.3f} rows/s for "
                        f"{args.slow_shard_consecutive_windows} consecutive windows; "
                        "ratings CSV and manifest are durable; replace this runner.",
                        flush=True,
                    )
                    raise SystemExit(77)

    print(f"Wrote {len(completed_ids)} ratings to {args.output}")
    return 0


if __name__ == "__main__":
    main()
