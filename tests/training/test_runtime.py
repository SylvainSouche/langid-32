"""The PyTorch-free runtime gives the PyTorch model's scores and decisions, for every route and
for 8-bit and 3-bit quantised weights, through the exported safetensors file."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

from langid32 import runtime
from langid32.training import clusters
from langid32.training.inference import LanguageIdentifier, build_model, output_count, predict_outputs

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("quantize_checkpoint", ROOT / "training/quantize_checkpoint.py")
QUANTIZE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(QUANTIZE)

CLASSES = ["hr", "nb", "nn", "fr", "other"]
CLUSTERS = [{"name": "nb|nn", "public": [1, 2], "internal": [1, 2], "oos": []},
            {"name": "hr|bos_Latn|srp_Latn", "public": [0], "internal": [0], "oos": ["bos_Latn", "srp_Latn"]}]
TEXTS = [f"Setning nummer {i} o svemu" for i in range(200)] + ["Dobar dan, kako ste?", "Dette er ei setning.", "Bonjour à tous ! " * 40, "", "日本語のテキスト"]
ROUTES = {
    "a1": {"ngram_buckets": 512},
    "a2": {"ngram_buckets": 512, "embedding_dimension": 8, "hidden_dimension": 16, "oos_output": "none",
           "other_index": 4, "oos_groups": []},
    "a2-close": {"ngram_buckets": 512, "embedding_dimension": 8, "hidden_dimension": 16, "oos_output": "neighbours",
                 "other_index": 4, "oos_groups": ["glg_Latn", "bos_Latn", "srp_Latn"]},
    "b2": {"max_bytes": 64, "dimension": 16, "layers": 2, "heads": 2, "feedforward_dimension": 24, "dropout": 0.1},
    "b2-close": {"max_bytes": 64, "dimension": 16, "layers": 2, "heads": 2, "feedforward_dimension": 24, "dropout": 0.1,
                 "oos_output": "neighbours", "other_index": 4, "oos_groups": ["glg_Latn", "bos_Latn", "srp_Latn", "other"]},
}


def _checkpoint(path: Path, name: str, bits: int = 0) -> Path:
    torch.manual_seed(0)
    route = name.split("-")[0]
    hyper = dict(ROUTES[name], clusters=CLUSTERS, cluster_threshold=0.5)
    model = build_model(route, hyper, output_count(hyper, len(CLASSES)))
    for parameter in model.parameters():                       # spread the scores around 0.5
        torch.nn.init.normal_(parameter, std=0.3)
    state = model.state_dict()
    quantized = None
    if bits:
        state, _ = QUANTIZE.quantize(state, "rows", bits, 0, 300 if bits < 8 else 0)
        quantized = {"bits": bits, "granularity": "rows", "group": 0, "small_limit": 300 if bits < 8 else 0}
    torch.save({"route": route, "classes": CLASSES, "hyper": hyper, "model_state": state,
                "thresholds": [0.99] * len(CLASSES), "cluster_thresholds": [0.9, 0.9],      # up to round 14: ignored
                "lean_cutoffs": {"0": 0.3}, "quantized": quantized, "epoch": 1}, path)
    return path


@pytest.mark.parametrize("route,bits", [("a1", 0), ("a1", 8), ("a2", 0), ("a2", 8), ("a2", 3),
                                        ("a2-close", 0), ("a2-close", 3), ("b2", 8), ("b2-close", 0), ("b2-close", 8)])
def test_exported_model_matches_pytorch(tmp_path, route, bits):
    checkpoint = _checkpoint(tmp_path / "model.pt", route, bits)
    exported = tmp_path / "model.safetensors"
    subprocess.run([sys.executable, str(ROOT / "training/export_model.py"), "--checkpoint", str(checkpoint),
                    "--output", str(exported)], check=True, capture_output=True)
    reference = LanguageIdentifier(checkpoint, device="cpu")
    model = runtime.load(exported)
    assert np.abs(reference.scores(TEXTS) - model.scores(TEXTS)).max() < 1e-5
    for want, got in zip(reference.detect(TEXTS), model.detect(TEXTS)):
        assert want.keys() == got.keys()
        assert all(abs(want[k] - got[k]) < 1e-5 for k in want)


@pytest.mark.parametrize("name", ["a2-close", "b2-close"])
def test_close_languages_by_name(tmp_path, name):
    checkpoint = _checkpoint(tmp_path / "model.pt", name)
    exported = tmp_path / "model.safetensors"
    subprocess.run([sys.executable, str(ROOT / "training/export_model.py"), "--checkpoint", str(checkpoint),
                    "--output", str(exported)], check=True, capture_output=True)
    reference = LanguageIdentifier(checkpoint, device="cpu")
    raw = predict_outputs(reference.model, TEXTS, reference.route, reference.hyper, reference.device)
    names = CLASSES[:-1] + reference.hyper["oos_groups"]
    want = [{n for n, s in zip(names, row) if s >= 0.5} for row in clusters.split(raw, reference.hyper)[0]]
    want = [w - {"other"} if w & {"glg_Latn", "bos_Latn", "srp_Latn"} else w for w in want]
    got = runtime.load(exported).detect_close(TEXTS)
    assert [set(g) for g in got] == want and any(set(g) & {"glg_Latn", "bos_Latn", "srp_Latn"} for g in got)
    with pytest.raises(ValueError):
        plain = tmp_path / "plain.safetensors"
        subprocess.run([sys.executable, str(ROOT / "training/export_model.py"), "--checkpoint",
                        str(_checkpoint(tmp_path / "plain.pt", "a2")), "--output", str(plain)], check=True)
        runtime.load(plain).detect_close(TEXTS)


def test_three_bit_weights_are_packed(tmp_path):
    checkpoint = _checkpoint(tmp_path / "model.pt", "a2", 3)
    exported = tmp_path / "model.safetensors"
    subprocess.run([sys.executable, str(ROOT / "training/export_model.py"), "--checkpoint", str(checkpoint),
                    "--output", str(exported)], check=True, capture_output=True)
    tensors, _ = runtime.read_safetensors(exported)
    assert tensors["embedding.weight.q"].dtype == np.uint8
    assert tensors["embedding.weight.q"].size == -(-512 * 8 * 3 // 8)


def test_export_refuses_weights_off_the_grid(tmp_path):
    checkpoint = _checkpoint(tmp_path / "model.pt", "a1")
    saved = torch.load(checkpoint, weights_only=False)
    saved["quantized"] = {"bits": 8, "granularity": "rows", "group": 0}
    torch.save(saved, checkpoint)
    result = subprocess.run([sys.executable, str(ROOT / "training/export_model.py"), "--checkpoint", str(checkpoint),
                             "--output", str(tmp_path / "x.safetensors")], capture_output=True, text=True)
    assert result.returncode != 0 and "grid" in result.stderr


def test_bit_packing_round_trips():
    values = np.random.default_rng(0).integers(0, 7, size=1001).astype(np.uint8)
    assert np.array_equal(runtime.unpack_bits(runtime.pack_bits(values, 3), 3, values.size), values)


def test_runtime_does_not_import_torch():
    code = ("import sys; sys.path.insert(0, %r); import langid32.runtime; "
            "assert 'torch' not in sys.modules" % str(ROOT / "src"))
    subprocess.run([sys.executable, "-c", code], check=True)


def test_onnx_and_pytorch_files_give_the_same_answers(tmp_path):
    pytest.importorskip("onnx")
    pytest.importorskip("onnxruntime")
    pytest.importorskip("onnxscript")
    checkpoint = _checkpoint(tmp_path / "model.pt", "b2-close")
    subprocess.run([sys.executable, str(ROOT / "training/export_formats.py"), "--checkpoint", str(checkpoint),
                    "--name", "b2", "--output", str(tmp_path)], check=True, capture_output=True)
    reference = LanguageIdentifier(checkpoint, device="cpu")
    plain = LanguageIdentifier(tmp_path / "b2-pytorch.pt", device="cpu")
    model = runtime.load(tmp_path / "b2-fp32.onnx", threads=1)
    assert np.array_equal(reference.scores(TEXTS), plain.scores(TEXTS))
    assert np.abs(reference.scores(TEXTS) - model.scores(TEXTS)).max() < 1e-4
    assert runtime.load(tmp_path / "b2-int8.onnx").scores(TEXTS).shape == (len(TEXTS), len(CLASSES))
