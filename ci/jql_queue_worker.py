#!/usr/bin/env python3
"""Lease individual JQL shards; monitor progress and return slow work for reassignment."""
from __future__ import annotations

import argparse
import base64
import shutil
import json
import os
import platform
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from langid32.common.settings import load_config

API = "https://api.github.com"
QUEUE = ".github/jql-shard-queue.json"
QUEUE_BRANCH = "jql-queue"          # queue updates (over a thousand per run) stay off main
BATCH_SIZE: int
LEASE_SECONDS: int
CAS_RETRIES: int
MAX_ATTEMPTS: int
BATCH_WORK_BUDGET_SECONDS: int
BATCH_START_RESERVE_SECONDS: int
QUEUE_CONTROL_TORCH_THREADS: int
QUEUE_CONTROL_TORCH_INTEROP_THREADS: int


def request(method, path, token, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        API + path, data=data, method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "langid32-jql-batch-fifo",
        },
    )
    for rate_attempt in range(12):
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                raw = response.read()
                return response.status, json.loads(raw) if raw else {}
        except urllib.error.HTTPError as error:
            body = error.read().decode(errors="replace")
            if error.code in (404, 409, 422):
                return error.code, {"message": body}
            retry_after = error.headers.get("Retry-After")
            reset_at = error.headers.get("X-RateLimit-Reset")
            limited = error.code == 429 or (
                error.code == 403 and (
                    retry_after is not None
                    or "secondary rate limit" in body.lower()
                    or "rate limit exceeded" in body.lower()
                )
            )
            # Transient server errors (seen: 502 Bad Gateway ended worker 18 of run
            # 47708645564). Retrying is safe: queue writes carry the file SHA, so a write
            # that did land makes the retry fail with 409 and the caller re-reads the queue.
            if error.code in (500, 502, 503, 504) and rate_attempt < 11:
                delay = min(120.0, 5.0 * (2 ** min(rate_attempt, 5))) * random.uniform(0.85, 1.15)
                print(f"JQL_GITHUB_SERVER_ERROR status={error.code} retry_in={delay:.1f}s", flush=True)
                time.sleep(delay)
                continue
            if limited and rate_attempt < 11:
                if retry_after:
                    delay = float(retry_after)
                elif reset_at and error.headers.get("X-RateLimit-Remaining") == "0":
                    delay = max(5.0, float(reset_at) - time.time() + 2.0)
                else:
                    delay = min(300.0, 30.0 * (2 ** min(rate_attempt, 4)))
                delay = min(600.0, max(5.0, delay)) * random.uniform(0.85, 1.15)
                print(f"JQL_GITHUB_RATE_LIMIT status={error.code} retry_in={delay:.1f}s", flush=True)
                time.sleep(delay)
                continue
            raise RuntimeError(f"GitHub API {error.code}: {body}") from error
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            if rate_attempt >= 11:
                raise
            delay = min(120.0, 5.0 * (2 ** min(rate_attempt, 5))) * random.uniform(0.85, 1.15)
            print(f"JQL_GITHUB_NETWORK_ERROR {type(error).__name__} retry_in={delay:.1f}s", flush=True)
            time.sleep(delay)
    raise RuntimeError(f"GitHub API {method} {path}: retries exhausted")


def get_queue(repo, branch, token):
    status, obj = request("GET", f"/repos/{repo}/contents/{QUEUE}?ref={branch}", token)
    if status == 404:
        return None, None
    if status != 200:
        raise RuntimeError(f"GET JQL queue: HTTP {status}")
    return json.loads(base64.b64decode(obj["content"]).decode()), obj["sha"]


def put_queue(repo, branch, token, state, sha=None, message="JQL batch queue update"):
    payload = {
        "message": message,
        "content": base64.b64encode((json.dumps(state, sort_keys=True, indent=2) + "\n").encode()).decode(),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha
    return request("PUT", f"/repos/{repo}/contents/{QUEUE}", token, payload)


def backoff(attempt):
    delay = min(5.0, 0.25 * (1.16 ** min(attempt, 20)))
    time.sleep(delay * random.uniform(0.65, 1.4))


def mutate(repo, branch, token, run_id, operation):
    for attempt in range(CAS_RETRIES):
        state, sha = get_queue(repo, branch, token)
        if state is None:
            raise RuntimeError("Shared JQL queue disappeared")
        if str(state.get("run_id")) != str(run_id):
            raise RuntimeError(f"JQL queue run mismatch: {state.get('run_id')} != {run_id}")
        changed, result = operation(state)
        if not changed:
            return result
        status, _ = put_queue(repo, branch, token, state, sha, f"Update JQL batch queue {run_id}")
        if status in (200, 201):
            return result
        backoff(attempt)
    raise RuntimeError(f"JQL queue CAS contention persisted after {CAS_RETRIES} retries")


def ensure_branch(repo, branch, token):
    """Create the queue branch from the default branch when it does not exist yet."""
    status, _ = request("GET", f"/repos/{repo}/git/ref/heads/{branch}", token)
    if status == 200:
        return
    if status != 404:
        raise RuntimeError(f"GET queue branch: HTTP {status}")
    _, info = request("GET", f"/repos/{repo}", token)
    _, head = request("GET", f"/repos/{repo}/git/ref/heads/{info['default_branch']}", token)
    status, _ = request("POST", f"/repos/{repo}/git/refs", token,
                        {"ref": f"refs/heads/{branch}", "sha": head["object"]["sha"]})
    if status not in (200, 201, 422):           # 422: created meanwhile
        raise RuntimeError(f"Create queue branch: HTTP {status}")


def initialize(repo, branch, token, run_id, total):
    state = {
        "schema_version": 1,
        "run_id": str(run_id),
        "total_shards": total,
        "batch_size": BATCH_SIZE,
        "lease_seconds": LEASE_SECONDS,
        "batch_work_budget_seconds": BATCH_WORK_BUDGET_SECONDS,
        "max_attempts": MAX_ATTEMPTS,
        "claims": {},
        "completed": {},
        "failed": {},
        "attempts": {},
    }
    for attempt in range(CAS_RETRIES):
        _, sha = get_queue(repo, branch, token)
        status, _ = put_queue(repo, branch, token, state, sha, f"Initialize JQL batch queue {run_id}")
        if status in (200, 201):
            print(f"JQL_QUEUE_INITIALIZED run={run_id} total={total} batch_size={BATCH_SIZE}", flush=True)
            return
        backoff(attempt)
    raise RuntimeError("Could not initialize JQL batch queue")


def claim_batch(repo, branch, token, run_id, owner):
    now = time.time()

    def operation(state):
        claims = state.setdefault("claims", {})
        completed = state.setdefault("completed", {})
        failed = state.setdefault("failed", {})
        attempts = state.setdefault("attempts", {})
        batch = []
        for shard in range(int(state["total_shards"])):
            key = str(shard)
            if key in completed or key in failed:
                continue
            lease = claims.get(key)
            if lease and float(lease.get("expires_at", 0)) > now:
                continue
            attempt = int(attempts.get(key, 0)) + 1
            if attempt > MAX_ATTEMPTS:
                failed[key] = {"reason": "maximum claim attempts exceeded", "failed_at": now}
                continue
            attempts[key] = attempt
            claim_token = uuid.uuid4().hex
            claims[key] = {
                "owner": owner,
                "claim_token": claim_token,
                "claimed_at": now,
                "heartbeat_at": now,
                "expires_at": now + LEASE_SECONDS,
                "attempt": attempt,
            }
            batch.append((shard, attempt, claim_token))
            if len(batch) >= BATCH_SIZE:
                break
        if batch:
            return True, ("claimed", batch, None)
        if len(completed) + len(failed) >= int(state["total_shards"]):
            return False, ("done", [], None)
        expiries = [
            float(lease.get("expires_at", now + 10))
            for key, lease in claims.items()
            if key not in completed and key not in failed
        ]
        return False, ("wait", [], min(expiries, default=now + 10))
    return mutate(repo, branch, token, run_id, operation)


def renew_claim(repo, branch, token, run_id, owner, shard, claim_token):
    now = time.time()

    def operation(state):
        lease = state.setdefault("claims", {}).get(str(shard))
        if (not lease or lease.get("owner") != owner
                or lease.get("claim_token") != claim_token
                or float(lease.get("expires_at", 0)) <= now):
            raise RuntimeError(f"JQL shard {shard} lease ownership/fencing token changed during execution")
        lease["heartbeat_at"] = now
        lease["expires_at"] = now + LEASE_SECONDS
        return True, True

    return mutate(repo, branch, token, run_id, operation)


def finish_batch(repo, branch, token, run_id, owner, outcomes):
    def operation(state):
        claims = state.setdefault("claims", {})
        completed = state.setdefault("completed", {})
        failed = state.setdefault("failed", {})
        attempts = state.setdefault("attempts", {})
        for item in outcomes:
            key = str(item["shard"])
            lease = claims.get(key)
            if (not lease or lease.get("owner") != owner
                    or lease.get("claim_token") != item.get("claim_token")
                    or float(lease.get("expires_at", 0)) <= time.time()):
                raise RuntimeError(f"JQL shard {key} lease ownership/fencing token changed")
        for item in outcomes:
            key = str(item["shard"])
            claims.pop(key, None)
            if item["ok"]:
                completed[key] = {"owner": owner, "claim_token": item["claim_token"], "completed_at": time.time()}
            elif int(attempts.get(key, 0)) >= MAX_ATTEMPTS:
                failed[key] = {"reason": item["reason"], "failed_at": time.time()}
        return True, True
    return mutate(repo, branch, token, run_id, operation)


def hardware():
    info = {
        "cpu_model": platform.processor(),
        "platform": platform.platform(),
        "logical_cpus": os.cpu_count(),
        "cpu_flags": [],
    }
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        content = cpuinfo.read_text(errors="replace")
        model = re.search(r"^model name\s*:\s*(.+)$", content, re.M)
        flags = re.search(r"^flags\s*:\s*(.+)$", content, re.M)
        if model:
            info["cpu_model"] = model.group(1).strip()
        if flags:
            info["cpu_flags"] = flags.group(1).split()
    info["cpu_has_bf16_isa"] = any(
        flag in info["cpu_flags"] for flag in ("avx512_bf16", "amx_bf16")
    )
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init", action="store_true")
    parser.add_argument("--shards-dir", type=Path, default=Path("jql-work/out/jql-shards"))
    parser.add_argument("--output-dir", type=Path, default=Path("jql-worker-results"))
    parser.add_argument("--config", type=Path, default=Path(os.environ.get("LANGID32_CONFIG", "config/langid32.toml")))
    parser.add_argument("--total-shards", type=int)
    parser.add_argument("--max-seconds", type=int)
    parser.add_argument("--torch-threads", type=int)
    parser.add_argument("--job-started-epoch", type=float, default=float(os.environ.get("JQL_JOB_STARTED_EPOCH", str(time.time()))))
    parser.add_argument("--work-budget-minutes", type=int)
    parser.add_argument("--watchdog-reference", type=float, required=False, default=None)
    parser.add_argument("--watchdog-fraction", type=float, required=False, default=None)
    parser.add_argument("--watchdog-window-seconds", type=int, required=False, default=None)
    parser.add_argument("--watchdog-consecutive-windows", type=int, required=False, default=None)
    args = parser.parse_args()
    config = load_config(args.config)
    jql = config["jql"]
    global BATCH_SIZE, LEASE_SECONDS, CAS_RETRIES, MAX_ATTEMPTS
    global BATCH_WORK_BUDGET_SECONDS, BATCH_START_RESERVE_SECONDS
    global QUEUE_CONTROL_TORCH_THREADS, QUEUE_CONTROL_TORCH_INTEROP_THREADS
    BATCH_SIZE = int(jql["queue_batch_size"])
    LEASE_SECONDS = int(jql["queue_lease_minutes"]) * 60
    CAS_RETRIES = int(jql["queue_cas_retries"])
    MAX_ATTEMPTS = int(jql["queue_max_attempts"])
    BATCH_WORK_BUDGET_SECONDS = int(jql["batch_work_budget_minutes"]) * 60
    BATCH_START_RESERVE_SECONDS = int(jql["batch_start_reserve_seconds"])
    QUEUE_CONTROL_TORCH_THREADS = int(jql["queue_control_torch_threads"])
    QUEUE_CONTROL_TORCH_INTEROP_THREADS = int(jql["queue_control_torch_interop_threads"])
    args.total_shards = args.total_shards if args.total_shards is not None else int(jql["logical_shards"])
    args.max_seconds = args.max_seconds if args.max_seconds is not None else int(jql["max_seconds"])
    args.torch_threads = args.torch_threads if args.torch_threads is not None else int(jql["cpu_torch_threads"])
    args.work_budget_minutes = args.work_budget_minutes if args.work_budget_minutes is not None else int(jql["job_timeout_minutes"]) - int(jql["upload_buffer_minutes"])
    args.watchdog_reference = args.watchdog_reference if args.watchdog_reference is not None else float(jql["slow_shard_reference_rows_per_second"])
    args.watchdog_fraction = args.watchdog_fraction if args.watchdog_fraction is not None else float(jql["slow_shard_min_fraction"])
    args.watchdog_window_seconds = args.watchdog_window_seconds if args.watchdog_window_seconds is not None else int(jql["slow_shard_window_seconds"])
    args.watchdog_consecutive_windows = args.watchdog_consecutive_windows if args.watchdog_consecutive_windows is not None else int(jql["slow_shard_consecutive_windows"])
    if args.total_shards < 1 or args.max_seconds < 1 or args.torch_threads < 1:
        raise SystemExit("Invalid JQL shard count, scoring limit or torch thread count")
    if BATCH_SIZE != 1 or LEASE_SECONDS < 60:
        raise SystemExit("JQL workers require single-shard claims and a lease of at least 60 seconds")

    repo = os.environ["GITHUB_REPOSITORY"]
    token = os.environ["GH_TOKEN"]
    branch = os.environ.get("QUEUE_BRANCH", QUEUE_BRANCH)
    run_id = os.environ["GITHUB_RUN_ID"]
    if args.init:
        ensure_branch(repo, branch, token)
        initialize(repo, branch, token, run_id, args.total_shards)
        return 0

    args.output_dir.mkdir(parents=True, exist_ok=True)
    hw = hardware()
    (args.output_dir / f"runner-hardware-{os.environ.get('BENCHMARK_REPLICA', 'unknown')}.json").write_text(json.dumps(hw, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("JQL_WORKER_HARDWARE " + json.dumps(hw, sort_keys=True), flush=True)
    summary = {
        "run_id": run_id,
        "replica": os.environ.get("BENCHMARK_REPLICA", "unknown"),
        "hardware": hw,
        "batch_size": BATCH_SIZE,
        "lease_seconds": LEASE_SECONDS,
        "successful_shards": [],
        "failed_batches": [],
    }

    if not hw["cpu_has_bf16_isa"]:
        summary["exit_reason"] = "unsupported_cpu_bf16_isa"
        print("JQL_WORKER_UNSUPPORTED: no AVX512_BF16 or AMX_BF16; no shards claimed", flush=True)
        (args.output_dir / f"worker-summary-{os.environ.get('BENCHMARK_REPLICA', 'unknown')}.json").write_text(json.dumps(summary, indent=2) + "\n")
        return 0

    import torch
    torch.set_num_threads(QUEUE_CONTROL_TORCH_THREADS)
    torch.set_num_interop_threads(QUEUE_CONTROL_TORCH_INTEROP_THREADS)
    try:
        probe = torch.mm(
            torch.ones((64, 64), dtype=torch.bfloat16),
            torch.ones((64, 64), dtype=torch.bfloat16),
        )
        if probe.dtype != torch.bfloat16:
            raise RuntimeError("BF16 matmul returned a different dtype")
    except Exception as error:
        summary["exit_reason"] = f"pytorch_bf16_unavailable: {error}"
        print(f"JQL_WORKER_UNSUPPORTED: PyTorch BF16 smoke test failed: {error}", flush=True)
        (args.output_dir / f"worker-summary-{os.environ.get('BENCHMARK_REPLICA', 'unknown')}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        return 0

    replica = os.environ.get("BENCHMARK_REPLICA", "unknown")
    owner = f"{run_id}-{replica}-{uuid.uuid4().hex[:8]}"
    helper = Path(__file__).resolve().with_name("score_jql_batch.py")
    started = time.monotonic()
    budget_deadline = args.job_started_epoch + args.work_budget_minutes * 60

    while time.time() + BATCH_START_RESERVE_SECONDS < budget_deadline:
        status, batch, wait_until = claim_batch(repo, branch, token, run_id, owner)
        if status == "done":
            summary["exit_reason"] = "queue_empty"
            print("JQL_QUEUE_ALL_DONE", flush=True)
            break
        if status == "wait":
            time.sleep(min(30, max(3, float(wait_until) - time.time())))
            continue

        shard_ids = [item[0] for item in batch]
        attempts = {item[0]: item[1] for item in batch}
        claim_tokens = {item[0]: item[2] for item in batch}
        print(f"JQL_BATCH_START owner={owner} shards={','.join(map(str, shard_ids))}", flush=True)
        command = [
            sys.executable, str(helper),
            "--shards-dir", str(args.shards_dir),
            "--shard-ids", ",".join(map(str, shard_ids)),
            "--output-dir", str(args.output_dir),
            "--config", str(args.config),
            "--worker-tag", f"{replica}-{claim_tokens[shard_ids[0]]}",
            "--claim-token", claim_tokens[shard_ids[0]],
            "--max-seconds", str(args.max_seconds),
            "--torch-threads", str(args.torch_threads),
            "--work-budget-seconds", str(max(90, int(budget_deadline - time.time() - BATCH_START_RESERVE_SECONDS))),
            "--watchdog-reference", str(args.watchdog_reference),
            "--watchdog-fraction", str(args.watchdog_fraction),
            "--watchdog-window-seconds", str(args.watchdog_window_seconds),
            "--watchdog-consecutive-windows", str(args.watchdog_consecutive_windows),
        ]
        # Renew this shard's lease while its scorer is alive. The scorer itself
        # checks measured rows/second and exits 77 when sustained progress is too slow.
        process = subprocess.Popen(command)
        renew_every = max(30, LEASE_SECONDS // 3)
        next_renewal = time.monotonic() + renew_every
        while process.poll() is None:
            time.sleep(min(10, max(1, next_renewal - time.monotonic())))
            if process.poll() is not None:
                break
            if time.monotonic() >= next_renewal:
                renew_claim(repo, branch, token, run_id, owner, shard_ids[0], claim_tokens[shard_ids[0]])
                print(f"JQL_LEASE_RENEWED shard={shard_ids[0]} owner={owner}", flush=True)
                next_renewal = time.monotonic() + renew_every
        return_code = process.returncode
        success = return_code == 0
        outcomes = [
            {"shard": shard, "ok": success, "claim_token": claim_tokens[shard],
             "reason": f"shard scorer exit={return_code}; attempts={attempts[shard]}"}
            for shard in shard_ids
        ]
        batch_tag = f"batch-{min(shard_ids):03d}-{max(shard_ids):03d}-worker-{replica}-{claim_tokens[shard_ids[0]]}"
        staged = args.output_dir / "_staging" / batch_tag
        if success:
            # Keep each attempt immutable. Merge accepts only the token recorded
            # by the queue after finish_batch validates current lease ownership.
            for shard in shard_ids:
                token_dir = args.output_dir / "_published" / f"shard-{shard:02d}" / claim_tokens[shard]
                token_dir.mkdir(parents=True, exist_ok=False)
                for filename in (f"shard-{shard:02d}.csv", f"shard-{shard:02d}.csv.manifest.json"):
                    source = staged / filename
                    if not source.is_file():
                        raise RuntimeError(f"Missing staged output for shard {shard}: {filename}")
                    shutil.move(str(source), str(token_dir / filename))
            shutil.rmtree(staged, ignore_errors=True)
            finish_batch(repo, branch, token, run_id, owner, outcomes)
            summary["successful_shards"].extend(shard_ids)
            print(f"JQL_BATCH_FINISHED owner={owner} shards={len(batch)} success=true", flush=True)
            continue

        # A failed shard is never exposed as mergeable shard CSVs.
        finish_batch(repo, branch, token, run_id, owner, outcomes)
        if staged.exists():
            shutil.rmtree(staged)
        summary["failed_batches"].append({
            "shards": shard_ids,
            "exit_code": return_code,
            "attempts": attempts,
        })
        print(f"JQL_SHARD_RELEASED owner={owner} shard={shard_ids[0]} exit={return_code}", flush=True)
        if return_code == 77:
            summary["exit_reason"] = "retired_slow_progress_warning"
            summary["warning"] = "Shard throughput stayed below the configured minimum; unfinished work was returned to the queue."
            print("JQL_WORKER_RETIRED_WARNING: slow shard released for reassignment; exiting successfully", flush=True)
            break
        summary["exit_reason"] = "scoring_error"
        break

    if "exit_reason" not in summary:
        summary["exit_reason"] = "insufficient_time_for_another_batch"
    summary["elapsed_seconds"] = round(time.monotonic() - started, 2)
    summary["successful_shards"] = sorted(set(summary["successful_shards"]))
    summary["failed_batch_count"] = len(summary["failed_batches"])
    (args.output_dir / f"worker-summary-{os.environ.get('BENCHMARK_REPLICA', 'unknown')}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("JQL_WORKER_SUMMARY " + json.dumps(summary, sort_keys=True), flush=True)
    return 1 if summary.get("exit_reason") == "scoring_error" else 0


if __name__ == "__main__":
    raise SystemExit(main())
