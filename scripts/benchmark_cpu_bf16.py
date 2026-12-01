#!/usr/bin/env python3
"""One-minute, single-thread PyTorch CPU BF16 GEMM benchmark.

The parent process owns the deadline and persists progress. The worker runs
PyTorch GEMMs in a child process so a stuck native GEMM can be terminated
without losing the measurements already collected.
"""
from __future__ import annotations

import json
import os
import platform
import queue
import re
import subprocess
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

BENCHMARK_SECONDS = 20
MATRIX_SIZES = (1024, 2048, 4096)
PER_SIZE_SECONDS = 5.0  # three 5-second sizes leave 5 seconds for startup/reporting/shutdown


def emit(event):
    print(json.dumps(event, sort_keys=True), flush=True)


def cpu_info():
    import torch

    info = {
        "platform": platform.platform(),
        "processor": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "torch_version": torch.__version__,
        "torch_cpu_capability": getattr(torch.backends.cpu, "get_cpu_capability", lambda: "unknown")(),
        "torch_config": torch.__config__.show(),
        "torch_threads": torch.get_num_threads(),
        "torch_interop_threads": torch.get_num_interop_threads(),
    }
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        text = cpuinfo.read_text(errors="replace")
        model = re.search(r"^model name\s*:\s*(.+)$", text, re.M)
        flags = re.search(r"^flags\s*:\s*(.+)$", text, re.M)
        if model:
            info["cpu_model"] = model.group(1).strip()
        if flags:
            info["cpu_flags"] = flags.group(1).split()
            info["cpu_has_bf16_isa"] = any(flag in info["cpu_flags"] for flag in ("avx512_bf16", "amx_bf16"))
    try:
        info["lscpu"] = subprocess.run(
            ["lscpu"], capture_output=True, text=True, timeout=5, check=False
        ).stdout
    except Exception:
        pass
    return info


def worker():
    import torch

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    hardware = cpu_info()
    emit({
        "event": "hardware",
        "hardware": hardware,
        "replica": os.environ.get("BENCHMARK_REPLICA"),
    })

    for n in MATRIX_SIZES:
        started = time.monotonic()
        size_deadline = started + PER_SIZE_SECONDS
        operations_per_gemm = 2 * (n ** 3)
        completed = 0
        total_flops = 0
        last_report = started
        try:
            emit({"event": "matrix_start", "matrix_size": n})
            a = torch.randn((n, n), dtype=torch.bfloat16, device="cpu")
            b = torch.randn((n, n), dtype=torch.bfloat16, device="cpu")
            while time.monotonic() < size_deadline:
                c = torch.mm(a, b)
                completed += 1
                total_flops += operations_per_gemm
                now = time.monotonic()
                if now - last_report >= 1.0:
                    elapsed = now - started
                    emit({
                        "event": "matrix_progress",
                        "matrix_size": n,
                        "completed_gemms": completed,
                        "elapsed_seconds": elapsed,
                        "total_flops": total_flops,
                        "gflops_per_second": total_flops / max(elapsed, 1e-9) / 1e9,
                    })
                    last_report = now
            elapsed = time.monotonic() - started
            emit({
                "event": "matrix_done",
                "matrix_size": n,
                "completed_gemms": completed,
                "elapsed_seconds": elapsed,
                "total_flops": total_flops,
                "gflops_per_second": total_flops / max(elapsed, 1e-9) / 1e9,
                "result_checksum": float(c[0, 0].item()) if completed else None,
            })
            del a, b
            if completed:
                del c
        except Exception as exc:
            emit({
                "event": "matrix_error",
                "matrix_size": n,
                "error": f"{type(exc).__name__}: {exc}",
                "completed_gemms": completed,
                "elapsed_seconds": time.monotonic() - started,
                "total_flops": total_flops,
            })
    emit({"event": "worker_done"})


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker()
        return

    started = time.monotonic()
    deadline = started + BENCHMARK_SECONDS
    proc = subprocess.Popen(
        [sys.executable, __file__, "--worker"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=os.environ.copy(),
    )
    lines = queue.Queue()

    def read_worker():
        try:
            for line in proc.stdout:
                lines.put(line)
        finally:
            lines.put(None)

    threading.Thread(target=read_worker, daemon=True).start()

    hardware = {}
    per_size = {}
    latest_size = None
    worker_done = False
    reader_done = False
    last_heartbeat_time = started
    last_heartbeat_flops = 0
    progress_path = Path("bf16-benchmark-progress.jsonl")
    progress_path.write_text("", encoding="utf-8")
    print(
        "BF16_BENCHMARK_START "
        + json.dumps({
            "replica": os.environ.get("BENCHMARK_REPLICA"),
            "benchmark_cap_seconds": BENCHMARK_SECONDS,
            "matrix_sizes": MATRIX_SIZES,
            "single_thread": True,
        }),
        flush=True,
    )

    def save_progress(record):
        with progress_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, sort_keys=True) + "\n")

    while not reader_done or proc.poll() is None:
        now = time.monotonic()
        if now >= deadline and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            break

        try:
            line = lines.get(timeout=min(1.0, max(0.05, deadline - now)))
        except queue.Empty:
            line = "__heartbeat__"

        if line is None:
            reader_done = True
        elif line == "__heartbeat__":
            elapsed = time.monotonic() - started
            total_flops = sum(v.get("total_flops", 0) for v in per_size.values())
            interval_seconds = max(time.monotonic() - last_heartbeat_time, 1e-9)
            interval_flops = max(0, total_flops - last_heartbeat_flops)
            heartbeat = {
                "event": "heartbeat",
                "elapsed_seconds": elapsed,
                "interval_seconds": interval_seconds,
                "interval_flops": interval_flops,
                "interval_gflops_per_second": interval_flops / interval_seconds / 1e9,
                "seconds_remaining": max(0.0, deadline - time.monotonic()),
                "current_matrix_size": latest_size,
                "completed_gemms": sum(v.get("completed_gemms", 0) for v in per_size.values()),
                "total_flops": total_flops,
                "average_gflops_per_second": total_flops / max(elapsed, 1e-9) / 1e9,
            }
            print("BF16_PROGRESS " + json.dumps(heartbeat, sort_keys=True), flush=True)
            save_progress(heartbeat)
            last_heartbeat_time = time.monotonic()
            last_heartbeat_flops = total_flops
        else:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                print("BF16_WORKER_LOG " + line, flush=True)
                continue
            kind = event.get("event")
            if kind == "hardware":
                hardware = event.get("hardware", {})
                print(
                    "BF16_HARDWARE "
                    + json.dumps({
                        "replica": event.get("replica"),
                        "cpu_model": hardware.get("cpu_model", hardware.get("processor")),
                        "logical_cpus": hardware.get("logical_cpus"),
                        "torch_version": hardware.get("torch_version"),
                        "torch_cpu_capability": hardware.get("torch_cpu_capability"),
                        "cpu_flags": hardware.get("cpu_flags", []),
                    }, sort_keys=True),
                    flush=True,
                )
            elif kind == "matrix_start":
                latest_size = event.get("matrix_size")
            elif kind in ("matrix_progress", "matrix_done", "matrix_error"):
                latest_size = event.get("matrix_size")
                per_size[str(latest_size)] = {
                    k: event[k] for k in (
                        "matrix_size", "completed_gemms", "elapsed_seconds",
                        "total_flops", "gflops_per_second", "result_checksum", "error"
                    ) if k in event
                }
                print("BF16_MATRIX_PROGRESS " + json.dumps(event, sort_keys=True), flush=True)
            elif kind == "worker_done":
                worker_done = True
            save_progress(event)

        if worker_done and proc.poll() is not None:
            break

    timed_out = not worker_done
    if proc.poll() is None:
        proc.terminate()
        proc.wait(timeout=3)
    elapsed = time.monotonic() - started
    total_flops = sum(v.get("total_flops", 0) for v in per_size.values())
    result = {
        "benchmark": "pytorch_cpu_bf16_gemm",
        "replica": os.environ.get("BENCHMARK_REPLICA"),
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "benchmark_cap_seconds": BENCHMARK_SECONDS,
        "elapsed_seconds": elapsed,
        "timed_out": timed_out,
        "hardware": hardware,
        "results": [per_size[str(n)] for n in MATRIX_SIZES if str(n) in per_size],
        "total_completed_gemms": sum(v.get("completed_gemms", 0) for v in per_size.values()),
        "total_flops": total_flops,
        "average_gflops_per_second": total_flops / max(elapsed, 1e-9) / 1e9,
    }
    Path("bf16-benchmark-result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("BF16_BENCHMARK_RESULT " + json.dumps(result, sort_keys=True), flush=True)
    if timed_out:
        print("BF16_BENCHMARK_TIME_LIMIT_REACHED", flush=True)


if __name__ == "__main__":
    main()
