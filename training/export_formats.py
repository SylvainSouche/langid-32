#!/usr/bin/env python3
"""Export a B2 checkpoint for PyTorch and for ONNX Runtime (the NumPy file is made by export_model.py).

    python training/export_formats.py --checkpoint runs/<run>/best.pt --name b2 --output exports/

Writes <name>-pytorch.pt (weights, classes and shape settings, without the training options), <name>-fp32.onnx
and <name>-int8.onnx (ONNX Runtime's dynamic quantisation: other rounding than <name>-int8.safetensors, so it
is tested on its own). The ONNX files carry the settings langid32.runtime needs: load them with runtime.load.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "training"))
from export_model import HYPER_KEYS  # noqa: E402
from langid32.runtime import ONNX_FORMAT  # noqa: E402


def add_settings(path: Path, meta: dict) -> None:
    import onnx
    model = onnx.load(str(path))
    onnx.helper.set_model_props(model, {"langid32": json.dumps(meta, ensure_ascii=False)})
    onnx.checker.check_model(model)
    onnx.save(model, str(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--output", required=True, type=Path, help="folder")
    args = parser.parse_args()
    import torch
    from onnxruntime.quantization import QuantType, quantize_dynamic
    from langid32.training.inference import BYTE_ROUTES, build_model, output_count

    checkpoint = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    route, classes = checkpoint["route"], list(checkpoint["classes"])
    if route not in BYTE_ROUTES or route == "b1" or checkpoint["hyper"].get("branch_taps"):
        raise SystemExit("only byte Transformers (B, B2) are exported to these formats")
    if checkpoint.get("quantized"):
        raise SystemExit("give the full-precision checkpoint")
    hyper = {k: checkpoint["hyper"][k] for k in (*HYPER_KEYS, "dropout") if k in checkpoint["hyper"]}
    args.output.mkdir(parents=True, exist_ok=True)
    torch.save({"route": route, "classes": classes, "hyper": hyper, "epoch": checkpoint.get("epoch"),
                "model_state": checkpoint["model_state"]}, args.output / f"{args.name}-pytorch.pt")

    model = build_model(route, hyper, output_count(hyper, len(classes)))
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    full, small = args.output / f"{args.name}-fp32.onnx", args.output / f"{args.name}-int8.onnx"
    dims = {"input_ids": {0: torch.export.Dim("batch", max=4096),
                          1: torch.export.Dim("length", min=2, max=int(hyper["max_bytes"]) + 1)}}
    program = torch.onnx.export(model, (torch.ones((2, 64), dtype=torch.long),), input_names=["input_ids"],
                                output_names=["logits"], dynamic_shapes=dims, opset_version=18, dynamo=True,
                                external_data=False)
    program.save(str(full), external_data=False)
    quantize_dynamic(str(full), str(small), weight_type=QuantType.QInt8)
    for path, kind in ((full, "fp32"), (small, "int8")):
        add_settings(path, {"format": ONNX_FORMAT, "name": f"{args.name}-{kind}", "route": route, "classes": classes,
                            "hyper": hyper, "epoch": checkpoint.get("epoch")})
        print(json.dumps({"output": str(path), "bytes": path.stat().st_size}))


if __name__ == "__main__":
    main()
