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


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")
def test_browser_model_answers_like_the_runtime(tmp_path):
    random, tensors, quantized = np.random.default_rng(5), {}, {}
    classes, close = ["fr", "hr", "nb", "nn", "other"], ["bos_Latn", "srp_Latn"]
    for name, shape in (("embedding", (1024, 8)), ("hidden.0", (16, 8)), ("classifier", (8, 16))):
        tensors[f"{name}.weight.q"] = random.integers(-127, 128, shape, dtype=np.int8)
        tensors[f"{name}.weight.scale"] = random.uniform(0.01, 0.03, shape[0]).astype(np.float16)
        quantized[f"{name}.weight"] = {"bits": 8, "shape": list(shape)}
        if name != "embedding":
            tensors[f"{name}.bias"] = random.normal(0, 0.5, shape[0]).astype(np.float32)
    hyper = {"ngram_buckets": 1024, "embedding_dimension": 8, "hidden_dimension": 16, "oos_output": "neighbours", "other_index": 4,
             "oos_groups": close, "clusters": [{"name": "nb|nn", "public": [2, 3], "internal": [2, 3], "oos": []},
                                               {"name": "hr|bos_Latn|srp_Latn", "public": [1], "internal": [1, 4, 5], "oos": close}]}
    path = tmp_path / "model.safetensors"
    runtime.write_safetensors(path, tensors, {"langid32": json.dumps(
        {"format": runtime.FORMAT, "route": "a2", "classes": classes, "hyper": hyper, "quantized": quantized})})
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
        assert np.allclose([js["scores"][c] for c in classes], scores, atol=1e-4), text
