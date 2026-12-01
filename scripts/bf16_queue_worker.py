#!/usr/bin/env python3
"""FIFO BF16 shard worker using GitHub Contents API compare-and-swap claims.

Each claim advances one shared counter by updating the queue file with its
current blob SHA. Concurrent workers that race on the same SHA retry after
the winner commits. CPU model and speed never affect allocation order.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import platform
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

QUEUE_PATH = ".github/bf16-shard-queue.json"
API = "https://api.github.com"


def request(method: str, url: str, token: str, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "langid32-bf16-shard-worker",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            raw = response.read()
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        if exc.code in (409, 422):
            return exc.code, {"message": body}
        raise RuntimeError(f"GitHub API {exc.code}: {body}") from exc


def contents_url(repo: str) -> str:
    return f"{API}/repos/{repo}/contents/{QUEUE_PATH}"


def get_queue(repo: str, branch: str, token: str):
    status, obj = request("GET", contents_url(repo) + f"?ref={branch}", token)
    if status != 200:
        raise RuntimeError(f"Unexpected queue GET status {status}")
    content = base64.b64decode(obj["content"]).decode()
    return json.loads(content), obj["sha"]


def put_queue(repo: str, branch: str, token: str, state: dict, sha: str | None, message: str):
    payload = {
        "message": message,
        "content": base64.b64encode((json.dumps(state, sort_keys=True, indent=2) + "\n").encode()).decode(),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha
    return request("PUT", contents_url(repo), token, payload)


def initialize(repo: str, branch: str, token: str, run_id: str, total: int):
    state = {"run_id": run_id, "total_shards": total, "next_shard": 0, "claimed": []}
    for attempt in range(12):
        try:
            try:
                _, _, sha = get_queue(repo, branch, token)
            except RuntimeError as exc:
                if "404" not in str(exc):
                    raise
                sha = None
            status, _ = put_queue(repo, branch, token, state, sha,
                                  f"Initialize BF16 shard queue for run {run_id}")
            if status in (200, 201):
                print(f"BF16_QUEUE_INITIALIZED run={run_id} total_shards={total}", flush=True)
                return
        except RuntimeError as exc:
            if "422" not in str(exc) and "409" not in str(exc):
                raise
        time.sleep(min(2 ** attempt, 15))
    raise RuntimeError("Could not initialize BF16 queue; file may already exist or API is busy")


def claim(repo: str, branch: str, token: str, run_id: str):
    for attempt in range(20):
        state, sha = get_queue(repo, branch, token)
        if state.get("run_id") != run_id:
            raise RuntimeError(f"Queue belongs to run {state.get('run_id')}, expected {run_id}")
        shard = int(state["next_shard"])
        if shard >= int(state["total_shards"]):
            return None
        state["next_shard"] = shard + 1
        state.setdefault("claimed", []).append(shard)
        status, _ = put_queue(repo, branch, token, state, sha,
                              f"Claim BF16 shard {shard} for run {run_id}")
        if status in (200, 201):
            return shard
        # A concurrent worker changed the blob SHA; reread and retry.
        time.sleep(min(0.15 * (attempt + 1), 2.0))
    raise RuntimeError("Could not claim shard after 20 compare-and-swap retries")


def hardware_info():
    info = {"cpu_model": platform.processor(), "platform": platform.platform(),
            "logical_cpus": os.cpu_count(), "cpu_flags": []}
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        raw = cpuinfo.read_text(errors="replace")
        m = re.search(r"^model name\s*:\s*(.+)$", raw, re.M)
        f = re.search(r"^flags\s*:\s*(.+)$", raw, re.M)
        if m:
            info["cpu_model"] = m.group(1).strip()
        if f:
            info["cpu_flags"] = f.group(1).split()
    info["cpu_has_bf16_isa"] = any(x in info["cpu_flags"] for x in ("avx512_bf16", "amx_bf16"))
    return info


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

    hw = hardware_info()
    print("BF16_WORKER_HARDWARE " + json.dumps(hw, sort_keys=True), flush=True)
    if not hw["cpu_has_bf16_isa"]:
        print("BF16_WORKER_UNSUPPORTED: no AVX512-BF16 or AMX-BF16; no shard claimed", flush=True)
        Path("bf16-worker-results.jsonl").write_text("", encoding="utf-8")
        return

    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    try:
        a = torch.ones((64, 64), dtype=torch.bfloat16)
        torch.mm(a, a)
    except Exception as exc:
        print(f"BF16_WORKER_UNSUPPORTED: PyTorch BF16 smoke test failed: {exc}", flush=True)
        Path("bf16-worker-results.jsonl").write_text("", encoding="utf-8")
        return

    results = []
    worker_started = time.monotonic()
    worker_deadline = worker_started + 5.8 * 60 * 60  # leave 12 minutes for artifact upload
    benchmark_script = Path(__file__).resolve().parent / "benchmark_cpu_bf16.py"
    while time.monotonic() < worker_deadline:
        shard = claim(repo, branch, token, run_id)
        if shard is None:
            print("BF16_QUEUE_EMPTY", flush=True)
            break
        started = time.monotonic()
        workdir = Path("bf16-shards") / f"shard-{shard:04d}"
        workdir.mkdir(parents=True, exist_ok=True)
        print(f"BF16_SHARD_START shard={shard} cpu={hw['cpu_model']}", flush=True)
        proc = subprocess.run(
            [sys.executable, str(benchmark_script)],
            cwd=workdir, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=40, check=False,
        )
        for line in proc.stdout.splitlines():
            print(f"SHARD_{shard} {line}", flush=True)
        result_path = workdir / "bf16-benchmark-result.json"
        if result_path.exists():
            result = json.loads(result_path.read_text(encoding="utf-8"))
        else:
            result = {"benchmark": "pytorch_cpu_bf16_gemm", "error": "missing result file",
                      "returncode": proc.returncode}
        record = {"shard": shard, "worker_replica": os.environ.get("BENCHMARK_REPLICA"),
                  "worker_hardware": hw, "wall_seconds": time.monotonic() - started,
                  "returncode": proc.returncode, "result": result}
        results.append(record)
        with open("bf16-worker-results.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record, sort_keys=True) + "\n")
        print(f"BF16_SHARD_DONE shard={shard} elapsed={record['wall_seconds']:.2f}s "
              f"gflops={result.get('average_gflops_per_second', 0):.3f}", flush=True)

    summary = {"run_id": run_id, "replica": os.environ.get("BENCHMARK_REPLICA"),
               "hardware": hw, "shards_completed": len(results),
               "shards": [r["shard"] for r in results],
               "worker_elapsed_seconds": time.monotonic() - worker_started}
    Path("bf16-worker-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("BF16_WORKER_SUMMARY " + json.dumps(summary, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
