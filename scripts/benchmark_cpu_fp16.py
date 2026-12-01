#!/usr/bin/env python3
"""Single-thread CPU FP16 GEMM benchmark; no model or inference code."""
from __future__ import annotations

import json
import os
import platform
import re
import subprocess
import time
from pathlib import Path

import torch

torch.set_num_threads(1)
torch.set_num_interop_threads(1)


def cpu_info():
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
    try:
        info["lscpu"] = subprocess.run(
            ["lscpu"], capture_output=True, text=True, timeout=5, check=False
        ).stdout
    except Exception:
        pass
    return info


def benchmark_gemm(n: int, target_seconds: float = 1.5):
    # Fixed inputs and FP16 output; count 2*N^3 floating-point operations per GEMM.
    a = torch.randn((n, n), dtype=torch.float16, device="cpu")
    b = torch.randn((n, n), dtype=torch.float16, device="cpu")

    # Warm up dispatch and caches before timing.
    for _ in range(2):
        c = torch.mm(a, b)
    del c

    start = time.perf_counter()
    torch.mm(a, b)
    one_call = time.perf_counter() - start
    iterations = max(1, min(200, int(target_seconds / max(one_call, 1e-6))))
    start = time.perf_counter()
    for _ in range(iterations):
        c = torch.mm(a, b)
    elapsed = time.perf_counter() - start
    operations = 2 * (n ** 3) * iterations
    return {
        "matrix_size": n,
        "dtype": "torch.float16",
        "iterations": iterations,
        "elapsed_seconds": elapsed,
        "total_flops": operations,
        "flops_per_second": operations / elapsed,
        "gflops_per_second": operations / elapsed / 1e9,
        "result_checksum": float(c[0, 0].item()),
    }


def main():
    result = {
        "benchmark": "pytorch_cpu_fp16_gemm",
        "replica": os.environ.get("BENCHMARK_REPLICA"),
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "hardware": cpu_info(),
        "results": [],
    }
    for n in (1024, 2048, 4096):
        result["results"].append(benchmark_gemm(n))
    Path("fp16-benchmark-result.json").write_text(json.dumps(result, indent=2) + "\n")
    for item in result["results"]:
        print(
            "FP16_GEMM_RESULT "
            + json.dumps(
                {
                    "replica": result["replica"],
                    "cpu_model": result["hardware"].get("cpu_model", result["hardware"]["processor"]),
                    **item,
                },
                sort_keys=True,
            ),
            flush=True,
        )
    print("FP16_BENCHMARK_JSON " + json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
