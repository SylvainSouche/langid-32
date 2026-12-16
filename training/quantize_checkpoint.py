#!/usr/bin/env python3
"""Symmetric int8 (or 2-7 bit, --bits) quantization of a checkpoint's weight matrices, measured
as accuracy and size.

Every 2-D weight is rounded to int8 with one scale per slice, then stored back as float
(simulated quantization: the scores are those an int8 file would give once dequantized).
Biases and other 1-D tensors stay FP32. Both versions are read by the fixed decision rule.
--granularity:
  rows    one scale per row (A1: per language; A2: per n-gram slot / per output unit)
  buckets one scale per index of the tensor's larger dimension (A1: per n-gram slot)
The saved checkpoint keeps FP32 tensors; "int8_bytes" is the size of an int8 file
(int8 values + FP16 scales + FP32 biases).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from langid32.common.decision import decide
from langid32.common.metrics import macro_f1
from langid32.training.inference import build_model, derived_other, output_count, pick_device, predict_scores
from langid32.common.prepared import load_prepared


def quantize(state: dict, granularity: str, bits: int = 8, group: int = 0,
             small_limit: int = 0) -> tuple[dict, dict]:
    """Round every 2-D weight to `bits`-bit symmetric integers, one FP16 scale per slice.

    The slice runs along the reduced axis (see --granularity); group > 0 cuts it into groups of
    that many values, each with its own scale (needed below 8 bits, where one scale for a long
    row leaves too few levels for its small weights). Matrices with fewer than small_limit values
    (dense layers, as opposed to the n-gram tables) stay at 8 bits: they weigh almost nothing.
    """
    name = f"int{bits}_bytes"
    out, sizes = {}, {"fp32_bytes": 0, name: 0}
    for key, value in state.items():
        sizes["fp32_bytes"] += value.numel() * 4
        if value.dim() != 2 or not value.is_floating_point():
            out[key] = value
            sizes[name] += value.numel() * value.element_size()
            continue
        width = 8 if value.numel() < small_limit else bits
        levels = 2 ** (width - 1) - 1
        axis = 1 if granularity == "rows" else int(value.shape[0] >= value.shape[1])   # reduce over this axis
        moved = value.transpose(0, 1) if axis == 0 else value                           # reduced axis last
        length = moved.shape[1]
        size = group if 0 < group < length else length
        pad = (-length) % size
        padded = torch.nn.functional.pad(moved, (0, pad)).reshape(moved.shape[0], -1, size)
        scale = (padded.abs().amax(dim=2, keepdim=True) / levels).half().float()        # scales are stored as FP16
        scale[scale == 0] = 1.0                                         # all-zero slices (padding) stay zero, not 0/0
        rounded = ((padded / scale).round().clamp(-levels, levels) * scale).reshape(moved.shape[0], -1)[:, :length]
        out[key] = rounded.transpose(0, 1).contiguous() if axis == 0 else rounded
        sizes[name] += -(-value.numel() * width // 8) + scale.numel() * 2
    return out, sizes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--granularity", choices=["rows", "buckets"], default="rows")
    parser.add_argument("--bits", type=int, default=8, choices=range(2, 9), metavar="2-8")
    parser.add_argument("--group", type=int, default=0, help="values per scale along the slice (0 = whole slice)")
    parser.add_argument("--small-limit", type=int, default=0,
                        help="matrices with fewer values than this stay at 8 bits (0 = none)")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--device")
    args = parser.parse_args()

    checkpoint = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    _, classes, splits = load_prepared(args.data)
    valid = splits["validation"]
    hyper = checkpoint["hyper"]
    device = pick_device(args.device)
    report = {"checkpoint": str(args.checkpoint), "granularity": args.granularity, "bits": args.bits,
              "group": args.group, "small_limit": args.small_limit}
    quantized_name = f"int{args.bits}"
    for name, state in (("fp32", checkpoint["model_state"]), (quantized_name, None)):
        if state is None:
            state, sizes = quantize(checkpoint["model_state"], args.granularity, args.bits, args.group,
                                    args.small_limit)
            report.update(sizes)
        model = build_model(checkpoint["route"], hyper, output_count(hyper, len(classes)))
        model.load_state_dict(state)
        model.to(device)
        named = decide(predict_scores(model, valid.texts, checkpoint["route"], hyper, device), derived_other(hyper))
        report[f"{name}_validation_macro_f1"] = macro_f1(named, valid.labels)
        print(json.dumps({name: report[f"{name}_validation_macro_f1"]}), flush=True)
    quantized = dict(checkpoint)
    quantized.update({"model_state": state,
                      "validation_macro_f1": report[f"{quantized_name}_validation_macro_f1"],
                      "quantized": {"bits": args.bits, "granularity": args.granularity, "group": args.group,
                                    "small_limit": args.small_limit}})
    torch.save(quantized, args.output)
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
