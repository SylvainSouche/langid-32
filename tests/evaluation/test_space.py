"""huggingface/space/model.js must answer like langid32.runtime. Needs Node.js, on a small random model."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from langid32 import runtime

SPACE = Path(__file__).resolve().parents[2] / "huggingface/space"
TEXTS = ["", "a", "Dobar dan svima", "Grüße aus Köln!", "明日は雨", "😀👍🏽 ok", "𠮷野家", "x\n\ty", "long " * 300, "ß" * 25_000]


CLUSTERS = [{"name": "nb|nn", "public": [2, 3], "internal": [2, 3], "oos": []},
            {"name": "hr|bos_Latn|srp_Latn", "public": [1], "internal": [1, 4, 5], "oos": ["bos_Latn", "srp_Latn"]}]
CLASSES = ["fr", "hr", "nb", "nn", "other"]


def a2_model():
    weights = {"embedding.weight": (1024, 8), "hidden.0.weight": (16, 8), "classifier.weight": (8, 16)}
    return weights, {"hidden.0.bias": 16, "classifier.bias": 8}, {
        "ngram_buckets": 1024, "embedding_dimension": 8, "hidden_dimension": 16, "oos_groups": ["bos_Latn", "srp_Latn"]}


def b2_model():
    weights, plain = {"byte_embedding.weight": (259, 16), "position_embedding.weight": (65, 16), "classifier.weight": (9, 16)}, {}
    for k in range(2):
        p = f"blocks.{k}."
        weights |= {f"{p}attention.in_proj_weight": (48, 16), f"{p}attention.out_proj.weight": (16, 16), f"{p}ff.0.weight": (24, 16),
                    f"{p}ff.2.weight": (16, 24)}
        plain |= {f"{p}attention.in_proj_bias": 48, f"{p}attention.out_proj.bias": 16, f"{p}ff.0.bias": 24, f"{p}ff.2.bias": 16,
                  f"{p}norm1.weight": 16, f"{p}norm1.bias": 16, f"{p}norm2.weight": 16, f"{p}norm2.bias": 16}
    # "other" has a score of its own, as in the published B2
    return weights, plain | {"final_norm.weight": 16, "final_norm.bias": 16, "classifier.bias": 9}, {
        "max_bytes": 64, "dimension": 16, "layers": 2, "heads": 2, "feedforward_dimension": 24, "oos_groups": ["bos_Latn", "srp_Latn", "other"]}


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")
@pytest.mark.parametrize("route, seed", [("a2", 5), ("b2", 5), ("b2", 6), ("b2", 7)])
def test_browser_model_answers_like_the_runtime(tmp_path, route, seed):
    random, tensors, quantized = np.random.default_rng(seed), {}, {}
    weights, plain, hyper = {"a2": a2_model, "b2": b2_model}[route]()
    size = {"a2": 0.03, "b2": 0.004}[route]                 # large weights would magnify rounding from layer to layer
    for name, shape in weights.items():
        tensors[f"{name}.q"] = random.integers(-127, 128, shape, dtype=np.int8)
        tensors[f"{name}.scale"] = random.uniform(size / 3, size, shape[0]).astype(np.float16)
        quantized[name] = {"bits": 8, "shape": list(shape)}
    for name, length in plain.items():
        tensors[name] = random.normal(0, 0.5, length).astype(np.float32)
    hyper |= {"oos_output": "neighbours", "other_index": 4, "clusters": CLUSTERS}
    path = tmp_path / "model.safetensors"
    runtime.write_safetensors(path, tensors, {"langid32": json.dumps(
        {"format": runtime.FORMAT, "route": route, "classes": CLASSES, "hyper": hyper, "quantized": quantized})})
    (tmp_path / "texts.json").write_text(json.dumps(TEXTS), encoding="utf-8")
    shutil.copy(SPACE / "model.js", tmp_path / "model.mjs")
    (tmp_path / "run.mjs").write_text(
        'import fs from "fs"; import { Model } from "./model.mjs"; const b = fs.readFileSync("model.safetensors");\n'
        'const m = new Model(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));\n'
        'console.log(JSON.stringify(JSON.parse(fs.readFileSync("texts.json")).map((t) => m.read(t))));', encoding="utf-8")
    found = json.loads(subprocess.run(["node", "run.mjs"], cwd=tmp_path, check=True, capture_output=True, text=True).stdout)
    model = runtime.load(path)
    for text, js, answer, fits, scores in zip(TEXTS, found, model.detect(TEXTS), model.detect_close(TEXTS), model.scores(TEXTS)):
        assert set(js["answer"]) == set(answer) and set(js["fits"]) == set(fits), text
        tolerance = 2e-5 if len(text) < 5000 else 5e-4       # the runtime adds in single precision: on 100,000 n-grams, it shows
        assert np.allclose([js["scores"][c] for c in CLASSES], scores, atol=tolerance), text
