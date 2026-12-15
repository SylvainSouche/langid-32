#!/usr/bin/env python3
"""Speed and agreement of a byte-Transformer (B/B2) checkpoint under PyTorch, the NumPy runtime
and ONNX Runtime (FP32, and int8 with ONNX Runtime's dynamic quantisation: int8 matrix products).

    python evaluation/bench_onnx.py --checkpoint runs/r10/b2-d224-ft/best.pt \
        --exported runs/export/b2-d224-int8.safetensors --texts texts.json --threads 1 --out bench.json

--threads 1 pins every engine to one thread (set before NumPy loads); 0 lets each use all cores.
Texts are scored one at a time (no padding) and in batches of --batch sorted by length.
Agreement: share of texts whose detected set equals PyTorch's, with the checkpoint's thresholds.
"""
from __future__ import annotations

import os
import sys

THREADS = int(sys.argv[sys.argv.index("--threads") + 1]) if "--threads" in sys.argv else 0
if THREADS:
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ[name] = str(THREADS)

import argparse  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def decisions(raw: np.ndarray, checkpoint: dict) -> list[frozenset]:
    from langid32 import runtime
    hyper = checkpoint["hyper"]
    clusters = hyper.get("clusters") or []
    limits = checkpoint.get("cluster_thresholds") or [float(hyper.get("cluster_threshold", 0.5))] * len(clusters)
    out, presence = runtime.split_clusters(raw, hyper, limits, dict(checkpoint.get("lean_cutoffs") or {}))
    scores = runtime.public_scores(out, hyper)
    found = []
    for row, present in zip(scores, presence):
        names = {checkpoint["classes"][i] for i in np.flatnonzero(row >= np.asarray(checkpoint["thresholds"]))}
        for k, cluster in enumerate(clusters):
            if present[k] >= limits[k] and not any(checkpoint["classes"][i] in names for i in cluster["public"]):
                names.add(cluster["name"])
        found.append(frozenset(names))
    return found


def batches(ids: list[np.ndarray], size: int):
    order = np.argsort([len(x) for x in ids], kind="stable")
    for start in range(0, len(order), size):
        chosen = order[start:start + size]
        width = max(len(ids[i]) for i in chosen)
        block = np.zeros((len(chosen), width), dtype=np.int64)
        for row, i in enumerate(chosen):
            block[row, :len(ids[i])] = ids[i]
        yield chosen, block


def timed(score, ids, batch):
    """(probabilities in input order, texts per second) for one engine."""
    out = [None] * len(ids)
    start = time.perf_counter()
    if batch <= 1:
        for i, x in enumerate(ids):
            out[i] = score(x[None, :])[0]
    else:
        for chosen, block in batches(ids, batch):
            for i, row in zip(chosen, score(block)):
                out[i] = row
    seconds = time.perf_counter() - start
    return 1 / (1 + np.exp(-np.stack(out).astype(np.float64))), len(ids) / seconds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--exported", type=Path, help="NumPy-runtime file of the same model")
    parser.add_argument("--texts", required=True, type=Path, help="JSON list of texts")
    parser.add_argument("--threads", type=int, default=0)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--work", type=Path, default=Path("runs/onnx"))
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--cuda", action="store_true", help="also PyTorch and ONNX Runtime on the GPU")
    args = parser.parse_args()
    import torch
    import onnxruntime as ort
    from onnxruntime.quantization import QuantType, quantize_dynamic
    from langid32.training.inference import build_model, output_count
    from langid32 import runtime
    if THREADS:
        torch.set_num_threads(THREADS)
    checkpoint = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    hyper = checkpoint["hyper"]
    model = build_model(checkpoint["route"], hyper, output_count(hyper, len(checkpoint["classes"])))
    model.load_state_dict(checkpoint["model_state"])
    model.eval()
    texts = json.loads(args.texts.read_text(encoding="utf-8"))
    ids = [runtime.byte_ids(t, int(hyper["max_bytes"])) for t in texts]

    args.work.mkdir(parents=True, exist_ok=True)
    fp32_path = args.work / (args.checkpoint.parent.name + "-fp32.onnx")
    int8_path = args.work / (args.checkpoint.parent.name + "-int8-dynamic.onnx")
    if not fp32_path.exists():
        example = torch.ones((2, 64), dtype=torch.long)
        dims = {"input_ids": {0: torch.export.Dim("batch", max=4096),
                              1: torch.export.Dim("length", min=2, max=int(hyper["max_bytes"]) + 1)}}
        program = torch.onnx.export(model, (example,), input_names=["input_ids"], output_names=["logits"],
                                    dynamic_shapes=dims, opset_version=18, dynamo=True, external_data=False)
        program.save(str(fp32_path), external_data=False)
    if not int8_path.exists():
        quantize_dynamic(str(fp32_path), str(int8_path), weight_type=QuantType.QInt8)

    options = ort.SessionOptions()
    options.intra_op_num_threads = THREADS
    options.inter_op_num_threads = 1
    sessions = {name: ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])
                for name, path in (("onnx-fp32", fp32_path), ("onnx-int8", int8_path))}
    if args.cuda:
        if hasattr(ort, "preload_dlls"):
            ort.preload_dlls()                     # CUDA and cuDNN libraries shipped with PyTorch
        for name, path in (("onnx-fp32 cuda", fp32_path), ("onnx-int8 cuda", int8_path)):
            session = ort.InferenceSession(str(path), options, providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
            if session.get_providers()[0] != "CUDAExecutionProvider":
                raise SystemExit(f"{name}: CUDA provider not available: {session.get_providers()}")
            sessions[name] = session

    @torch.no_grad()
    def torch_score(block):
        return model(torch.from_numpy(block)).numpy()
    engines = {"pytorch": torch_score}
    if args.cuda:
        gpu_model = build_model(checkpoint["route"], hyper, output_count(hyper, len(checkpoint["classes"])))
        gpu_model.load_state_dict(checkpoint["model_state"])
        gpu_model.eval().cuda()

        @torch.no_grad()
        def cuda_score(block):
            return gpu_model(torch.from_numpy(block).cuda()).float().cpu().numpy()
        engines["pytorch cuda"] = cuda_score
    engines.update({name: (lambda block, s=s: s.run(None, {"input_ids": block})[0]) for name, s in sessions.items()})
    numpy_model = runtime.load(args.exported) if args.exported else None

    results, reference = {}, None
    for name, score in engines.items():
        if "cuda" in name:
            timed(score, ids[:50], args.batch)                  # warm-up: kernels, allocator
        for batch in (1, args.batch, 256) if "cuda" in name else (1, args.batch):
            probs, speed = timed(score, ids, batch)
            if reference is None:
                reference = decisions(probs.astype(np.float32), checkpoint)
            same = np.mean([a == b for a, b in zip(reference, decisions(probs.astype(np.float32), checkpoint))])
            results[f"{name} batch {batch}"] = {"texts_per_second": round(speed, 1), "same_decisions": float(same)}
            print(name, batch, results[f"{name} batch {batch}"], flush=True)
    if numpy_model is not None:
        start = time.perf_counter()
        probs = numpy_model.outputs(texts)
        speed = len(texts) / (time.perf_counter() - start)
        same = np.mean([a == b for a, b in zip(reference, decisions(probs, checkpoint))])
        results["numpy runtime batch 1"] = {"texts_per_second": round(speed, 1), "same_decisions": float(same)}
        print("numpy", results["numpy runtime batch 1"], flush=True)
    report = {"checkpoint": str(args.checkpoint), "machine": platform.platform(), "processor": platform.processor(),
              "threads": THREADS or "all", "texts": len(texts),
              "mean_bytes": float(np.mean([len(x) for x in ids])),
              "onnx_bytes": {"fp32": fp32_path.stat().st_size, "int8": int8_path.stat().st_size},
              "results": results}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
