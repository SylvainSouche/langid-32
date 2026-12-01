#!/usr/bin/env python3
"""FIFO BF16 workers using batch leases and one local artifact per runner."""
from __future__ import annotations
import argparse, base64, json, os, platform, random, re, subprocess, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path

API = "https://api.github.com"
QUEUE = ".github/bf16-shard-queue.json"
BATCH_SIZE = 16
LEASE_SECONDS = 20 * 60
CAS_RETRIES = 180

def request(method, path, token, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(
        API + path, data=data, method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "langid32-bf16-batch-fifo",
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
            rate_limited = error.code == 429 or (
                error.code == 403 and (
                    retry_after is not None
                    or "secondary rate limit" in body.lower()
                    or "rate limit exceeded" in body.lower()
                )
            )
            if rate_limited and rate_attempt < 11:
                if retry_after:
                    delay = float(retry_after)
                elif reset_at and error.headers.get("X-RateLimit-Remaining") == "0":
                    delay = max(5.0, float(reset_at) - time.time() + 2.0)
                else:
                    delay = min(300.0, 30.0 * (2 ** min(rate_attempt, 4)))
                delay = min(600.0, max(5.0, delay)) * random.uniform(0.85, 1.15)
                print(f"BF16_GITHUB_RATE_LIMIT status={error.code} retry_in={delay:.1f}s", flush=True)
                time.sleep(delay)
                continue
            raise RuntimeError(f"GitHub API {error.code}: {body}") from error

def get_queue(repo, branch, token):
    status, obj = request("GET", f"/repos/{repo}/contents/{QUEUE}?ref={branch}", token)
    if status == 404:
        return None, None
    if status != 200:
        raise RuntimeError(f"GET queue: HTTP {status}")
    import base64 as b64
    return json.loads(b64.b64decode(obj["content"]).decode()), obj["sha"]

def put_queue(repo, branch, token, state, sha=None, message="BF16 batch queue update"):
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
            raise RuntimeError("Shared BF16 queue disappeared")
        if str(state.get("run_id")) != str(run_id):
            raise RuntimeError(f"Queue run mismatch: {state.get('run_id')} != {run_id}")
        changed, result = operation(state)
        if not changed:
            return result
        status, _ = put_queue(repo, branch, token, state, sha, f"Update BF16 batch queue {run_id}")
        if status in (200, 201):
            return result
        backoff(attempt)
    raise RuntimeError(f"Queue CAS contention persisted after {CAS_RETRIES} retries")

def initialize(repo, branch, token, run_id, total):
    state = {
        "run_id": str(run_id),
        "total_shards": total,
        "claims": {},
        "completed": {},
        "failed": {},
        "attempts": {},
        "batch_size": BATCH_SIZE,
        "lease_seconds": LEASE_SECONDS,
    }
    for attempt in range(CAS_RETRIES):
        _, sha = get_queue(repo, branch, token)
        status, _ = put_queue(repo, branch, token, state, sha, f"Initialize BF16 batch queue {run_id}")
        if status in (200, 201):
            print(f"BF16_QUEUE_INITIALIZED run={run_id} total={total} batch_size={BATCH_SIZE}", flush=True)
            return
        backoff(attempt)
    raise RuntimeError("Could not initialize BF16 batch queue")

def claim_batch(repo, branch, token, run_id, owner, total):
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
            attempts[key] = attempt
            claims[key] = {
                "owner": owner,
                "claimed_at": now,
                "expires_at": now + LEASE_SECONDS,
                "attempt": attempt,
            }
            batch.append((shard, attempt))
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

def finish_batch(repo, branch, token, run_id, owner, outcomes):
    def operation(state):
        claims = state.setdefault("claims", {})
        completed = state.setdefault("completed", {})
        failed = state.setdefault("failed", {})
        attempts = state.setdefault("attempts", {})
        for item in outcomes:
            key = str(item["shard"])
            lease = claims.get(key)
            if not lease or lease.get("owner") != owner:
                raise RuntimeError(f"Shard {key} batch lease ownership changed")
        for item in outcomes:
            key = str(item["shard"])
            claims.pop(key, None)
            if item["ok"]:
                completed[key] = {"owner": owner, "completed_at": time.time()}
            elif int(attempts.get(key, 0)) >= 3:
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
    info["cpu_has_bf16_isa"] = any(flag in info["cpu_flags"] for flag in ("avx512_bf16", "amx_bf16"))
    return info

def run_one(benchmark, shard, attempt, replica, owner, hw):
    started = time.monotonic()
    workdir = Path("bf16-shards") / f"shard-{shard:04d}"
    workdir.mkdir(parents=True, exist_ok=True)
    print(f"BF16_SHARD_START shard={shard} attempt={attempt} cpu={hw['cpu_model']}", flush=True)
    try:
        process = subprocess.run(
            [sys.executable, str(benchmark)],
            cwd=workdir,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=40,
            check=False,
        )
        output = process.stdout
        returncode = process.returncode
    except subprocess.TimeoutExpired as error:
        output = (error.stdout or "")
        if isinstance(output, bytes):
            output = output.decode(errors="replace")
        output += "\nBF16 benchmark subprocess exceeded 40-second safety timeout"
        returncode = 124
    for line in output.splitlines():
        print(f"SHARD_{shard} {line}", flush=True)
    result_path = workdir / "bf16-benchmark-result.json"
    try:
        result = json.loads(result_path.read_text(encoding="utf-8")) if result_path.exists() else {"error": "missing result"}
    except Exception as error:
        result = {"error": f"invalid result JSON: {error}"}
    matrix_sizes = {item.get("matrix_size") for item in result.get("results", []) if isinstance(item, dict)}
    ok = returncode == 0 and not result.get("timed_out", True) and matrix_sizes == {1024, 2048, 4096}
    record = {
        "shard": shard,
        "attempt": attempt,
        "worker_replica": replica,
        "worker_owner": owner,
        "worker_hardware": hw,
        "wall_seconds": time.monotonic() - started,
        "returncode": returncode,
        "result": result,
    }
    with open("bf16-worker-results.jsonl", "a", encoding="utf-8") as output_file:
        output_file.write(json.dumps(record, sort_keys=True) + "\n")
    print(f"BF16_SHARD_RESULT shard={shard} success={ok} elapsed={record['wall_seconds']:.2f}s", flush=True)
    return {"shard": shard, "ok": ok, "reason": f"returncode={returncode}; {result.get('error', '')}"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--init", action="store_true")
    args = parser.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"]
    token = os.environ["GH_TOKEN"]
    branch = os.environ.get("QUEUE_BRANCH", "main")
    run_id = os.environ["GITHUB_RUN_ID"]
    total = int(os.environ.get("BF16_TOTAL_SHARDS", "256"))
    if args.init:
        initialize(repo, branch, token, run_id, total)
        return

    hw = hardware()
    print("BF16_WORKER_HARDWARE " + json.dumps(hw, sort_keys=True), flush=True)
    Path("bf16-worker-results.jsonl").write_text("", encoding="utf-8")
    if not hw["cpu_has_bf16_isa"]:
        print("BF16_WORKER_UNSUPPORTED: no BF16 ISA; no shard claimed", flush=True)
        return

    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    try:
        torch.mm(torch.ones((64, 64), dtype=torch.bfloat16), torch.ones((64, 64), dtype=torch.bfloat16))
    except Exception as error:
        print(f"BF16_WORKER_UNSUPPORTED: PyTorch BF16 smoke test failed: {error}", flush=True)
        return

    replica = os.environ.get("BENCHMARK_REPLICA", "unknown")
    owner = f"{run_id}-{replica}-{uuid.uuid4().hex[:8]}"
    started = time.monotonic()
    deadline = started + 5.8 * 3600
    benchmark = Path(__file__).resolve().parent / "benchmark_cpu_bf16.py"
    total_completed = 0
    total_failed = 0

    while time.monotonic() < deadline:
        status, batch, wait_until = claim_batch(repo, branch, token, run_id, owner, total)
        if status == "done":
            print("BF16_QUEUE_ALL_DONE", flush=True)
            break
        if status == "wait":
            time.sleep(min(30, max(3, float(wait_until) - time.time())))
            continue

        print(f"BF16_BATCH_START owner={owner} shards={','.join(str(s) for s, _ in batch)}", flush=True)
        outcomes = []
        for shard, attempt in batch:
            outcomes.append(run_one(benchmark, shard, attempt, replica, owner, hw))
        finish_batch(repo, branch, token, run_id, owner, outcomes)
        succeeded = sum(1 for item in outcomes if item["ok"])
        failed = len(outcomes) - succeeded
        total_completed += succeeded
        total_failed += failed
        print(f"BF16_BATCH_FINISHED owner={owner} shards={len(batch)} successful={succeeded} retryable_or_failed={failed}", flush=True)

    summary = {
        "run_id": run_id,
        "replica": replica,
        "hardware": hw,
        "batch_size": BATCH_SIZE,
        "worker_elapsed_seconds": time.monotonic() - started,
        "successful_shards_acknowledged": total_completed,
        "unsuccessful_attempts": total_failed,
    }
    Path("bf16-worker-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("BF16_WORKER_SUMMARY " + json.dumps(summary, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
