#!/usr/bin/env python3
"""Export a trained checkpoint (.pt) to the PyTorch-free format read by langid32.runtime.

The output is one safetensors file: the weights, and in its header metadata the route, classes,
shape settings and decision thresholds. A checkpoint made by training/quantize_checkpoint.py holds
its quantised weights as floats on a per-row grid; they are stored here as the integers they
are (int8, or bit-packed below 8 bits) with one FP16 scale per row, and checked to expand back
to exactly the same floats.

    python training/export_model.py --checkpoint runs/r11/a2-b128k-fixed/q3-dense8.pt \
        --output models/a2-b128k-h512-q3.safetensors --name a2-b128k-h512-q3
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from langid32.runtime import FORMAT, expand, pack_bits, write_safetensors  # noqa: E402

# Settings the runtime reads; training-only settings (dropout, schedules) are left out.
HYPER_KEYS = ("ngram_buckets", "embedding_dimension", "hidden_dimension", "hidden_layers", "pooling",
              "max_bytes", "dimension", "layers", "heads", "feedforward_dimension",
              "oos_output", "other_index", "oos_groups", "clusters", "cluster_threshold")


def integer_grid(value: np.ndarray, bits: int) -> tuple[np.ndarray, np.ndarray]:
    """(integers, FP16 per-row scales) that reproduce a per-row quantised matrix exactly."""
    levels = 2 ** (bits - 1) - 1
    peak = np.abs(value).max(1)
    scale = (peak / levels).astype(np.float16)
    scale[scale == 0] = 1.0
    integers = np.rint(value / scale.astype(np.float32)[:, None])
    if np.abs(integers).max() > levels:
        raise ValueError(f"values exceed {bits}-bit levels: not a {bits}-bit per-row grid")
    if not np.array_equal(integers.astype(np.float32) * scale.astype(np.float32)[:, None], value):
        raise ValueError(f"matrix is not on a {bits}-bit per-row grid")
    return integers.astype(np.int16), scale


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--name", help="model name recorded in the file")
    parser.add_argument("--dataset-revision", default="", help="dataset revision the model was trained on")
    args = parser.parse_args()
    checkpoint = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    hyper = {k: checkpoint["hyper"][k] for k in HYPER_KEYS if k in checkpoint["hyper"]}
    if checkpoint["hyper"].get("branch_taps"):
        raise SystemExit("cluster-branch models have no PyTorch-free runtime")
    clusters = hyper.get("clusters") or []
    tuned = list(checkpoint.get("cluster_thresholds") or [])
    cluster_thresholds = tuned if len(tuned) == len(clusters) else \
        [float(hyper.get("cluster_threshold", 0.5))] * len(clusters)
    quant = checkpoint.get("quantized") or {}
    if quant and (quant.get("granularity") != "rows" or quant.get("group")):
        raise SystemExit("only per-row quantisation without groups is exported")
    bits, small_limit = int(quant.get("bits", 8)), int(quant.get("small_limit") or 0)

    state = {k: v.detach().float().numpy() for k, v in checkpoint["model_state"].items()}
    tensors, quantized = {}, {}
    for name, value in state.items():
        if not quant or value.ndim != 2:
            tensors[name] = value.astype(np.float32)
            continue
        width = 8 if value.size < small_limit else bits
        integers, scale = integer_grid(value, width)
        levels = 2 ** (width - 1) - 1
        tensors[name + ".q"] = (pack_bits((integers + levels).reshape(-1), width) if width < 8
                                else integers.astype(np.int8))
        tensors[name + ".scale"] = scale
        quantized[name] = {"bits": width, "shape": list(value.shape)}

    meta = {"format": FORMAT, "name": args.name or args.output.stem, "route": checkpoint["route"],
            "classes": list(checkpoint["classes"]), "hyper": hyper,
            "thresholds": [float(t) for t in checkpoint["thresholds"]],
            "cluster_thresholds": [float(t) for t in cluster_thresholds],
            "lean_cutoffs": {k: float(v) for k, v in (checkpoint.get("lean_cutoffs") or {}).items()},
            "quantized": quantized, "epoch": checkpoint.get("epoch"),
            "averaged_epochs": checkpoint.get("averaged_epochs"),
            "validation_macro_f1": checkpoint.get("validation_macro_f1"),
            "dataset_revision": args.dataset_revision, "source_checkpoint": args.checkpoint.name}
    back = expand(tensors, quantized)
    for name, value in state.items():
        if not np.array_equal(back[name], value.astype(np.float32)):
            raise SystemExit(f"{name}: exported weights differ from the checkpoint")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_safetensors(args.output, tensors, {"langid32": json.dumps(meta, ensure_ascii=False)})
    print(json.dumps({"output": str(args.output), "bytes": args.output.stat().st_size,
                      "quantized": {k: v["bits"] for k, v in quantized.items()}}))


if __name__ == "__main__":
    main()
