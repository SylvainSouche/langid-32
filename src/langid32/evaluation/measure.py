"""Run the tests of the benchmark report on this machine and store their figures.

Models are listed in config/benchmark/local.toml. Each result is saved as
evaluation/results/<model>/<test>.json with a fingerprint of the weights and of the test, so only
missing or outdated ones are computed again. Stored results hold figures, never text.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from datetime import date
from pathlib import Path

from langid32.common.settings import REPO_ROOT
from langid32.evaluation import benchmark

STORE = REPO_ROOT / "evaluation" / "results"
SETTINGS = benchmark.REGISTRY / "local.toml"
EXTERNAL = ("parlasent-bcs", "bcms-twitter", "slide", "nordic-dsl", "commonlid")
MEASURE_VERSION = 1             # raise it when a change here must recompute every result
SPEED_TEXTS = 2000


def load_local(path: Path = SETTINGS) -> tuple[dict, dict]:
    """({name: model}, data folders)."""
    settings = tomllib.loads(path.read_text(encoding="utf-8"))
    models = {}
    for model in settings.get("model", []):
        name = str(model.get("name", ""))
        if not benchmark.NAME.fullmatch(name) or name in models:
            raise ValueError(f"{path.name}: {name!r} is not a valid, unique name")
        if model.get("kind") not in ("ours", "tool") or not model.get("title"):
            raise ValueError(f"{path.name}: {name}: needs a title, and kind ours or tool")
        if (model["kind"] == "ours") != bool(model.get("checkpoint")):
            raise ValueError(f"{path.name}: {name}: checkpoint is for our own models, and only for them")
        models[name] = model
    return models, settings["data"]


def tests_of(model: dict, registered: dict) -> list[str]:
    if model["kind"] == "tool":
        return ["test-split", "external", "flores", "wiki-pairs"]
    return ["info", "test-split", *(f"test-split--{v}" for v in model.get("variants", {})),
            "external", "flores", "wiki-pairs", *registered, "speed"]


def file_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fingerprint(model: dict, test: str, data: dict, registered: dict, root: Path) -> str:
    """Identifies the weights and the test. Needs the local files."""
    parts: list = [MEASURE_VERSION, test.split("--")[0]]
    variant = test.partition("--")[2]
    paths = [model["variants"][variant] if variant else model["checkpoint"]]
    if test == "info":
        paths += model.get("variants", {}).values()
    parts += [file_digest(root / p) for p in paths]
    if test in registered:
        parts.append(benchmark.digest(registered[test]))
    elif test != "info":
        parts.append(file_digest(root / data["prepared"] / "dataset-manifest.json"))
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:16]


def stored(name: str, test: str, store: Path = STORE) -> dict | None:
    path = store / name / f"{test}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def save(name: str, test: str, mark: str, result: dict, store: Path = STORE, measured: str | None = None):
    result = {k: v for k, v in result.items() if k != "checkpoint"}      # a path on this machine
    path = store / name / f"{test}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"fingerprint": mark, "measured": measured or date.today().isoformat(),
                                "result": result}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


# --- one function per test ----------------------------------------------------------------
def _script(root: Path, name: str, *arguments) -> str:
    """Run a command of evaluation/ from the folder that holds the data; its output is returned."""
    environment = os.environ | {"PYTHONPATH": f"{REPO_ROOT / 'src'}{os.pathsep}{REPO_ROOT / 'evaluation'}"}
    return subprocess.run([sys.executable, str(REPO_ROOT / "evaluation" / name), *map(str, arguments)], cwd=root,
                          env=environment, check=True, stdout=subprocess.PIPE, text=True).stdout


def _export(checkpoint: Path, out: Path, name: str) -> Path:
    path = out / f"{name}.safetensors"
    subprocess.run([sys.executable, str(REPO_ROOT / "training" / "export_model.py"), "--checkpoint", str(checkpoint),
                    "--output", str(path), "--name", name], check=True, stdout=subprocess.DEVNULL)
    return path


def info(model: dict, root: Path, tmp: Path) -> dict:
    import torch
    weights = torch.load(root / model["checkpoint"], map_location="cpu", weights_only=False)
    state = next(weights[k] for k in ("state_dict", "model_state", "model") if k in weights)
    files = {"FP32": model["checkpoint"], **model.get("variants", {})}
    return {"parameters": int(sum(v.numel() for v in state.values())),
            "bytes": {label: _export(root / path, tmp, f"{model['name']}-{label}").stat().st_size
                      for label, path in files.items()}}


class Checkpoint:
    """A training checkpoint, with the interface benchmark.score_shard expects."""

    def __init__(self, path: Path, names: list[str]):
        import numpy as np
        from langid32.training.inference import LanguageIdentifier
        self.model = LanguageIdentifier(str(path))
        if list(self.model.classes) != names:
            raise ValueError("the model has another language order than config/langid32.toml")
        self.languages = [c for c in names if c != benchmark.OTHER]
        self.own_thresholds = np.asarray(self.model.thresholds, np.float32)
        self.other = names.index(benchmark.OTHER)

    def __call__(self, texts: list[str]):
        import numpy as np
        scores = np.asarray(self.model.scores(texts))
        best = scores.argmax(1)
        return scores, np.where(best == self.other, -2, best).astype(np.int16)


def registered_test(model: dict, test: dict, root: Path, tmp: Path, languages: dict[str, list[str]]) -> dict:
    """A test of config/benchmark/tests.toml, scored as GitHub does for published models."""
    import numpy as np
    names = benchmark.classes()
    rows = benchmark.read_rows(root / "runs" / "benchmark", test, test["name"])    # downloaded the first time
    scored = benchmark.score_shard(Checkpoint(root / model["checkpoint"], names), rows, names, test["kind"], 0, 1, 512)
    np.savez_compressed(tmp / "scores.npz", **scored)
    return benchmark.evaluate(benchmark.merge_shards([tmp / "scores.npz"], 1), rows, names, test, None, languages)


def speed(model: dict, data: dict, root: Path, tmp: Path) -> dict:
    import random
    from langid32.common.prepared import load_prepared
    texts = load_prepared(root / data["prepared"])[2]["test"].texts
    sample = tmp / "sample.jsonl"
    sample.write_text("".join(json.dumps(t) + "\n" for t in random.Random(0).sample(texts, SPEED_TEXTS)), encoding="utf-8")
    report = json.loads(_script(root, "time_models.py", sample, model["checkpoint"], "--single", 500).splitlines()[-1])
    return {k: v for k, v in report.items() if k != "models"} | next(iter(report["models"].values()))


def run(model: dict, test: str, data: dict, registered: dict, root: Path, languages: dict) -> dict:
    """languages: {other model: its languages}, to read ours on the same ones."""
    spec = model["checkpoint"]
    known = data["known"]
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        out = tmp / "report"
        if test == "info":
            return info(model, root, tmp)
        if test == "speed":
            return speed(model, data, root, tmp)
        if test in registered:
            return registered_test(model, registered[test], root, tmp, languages)
        if test.startswith("test-split"):
            variant = test.partition("--")[2]
            _script(root, "evaluate_model.py", "--checkpoint", model["variants"][variant] if variant else spec,
                    "--data", data["prepared"], "--output", out)
        elif test == "external":
            _script(root, "eval_external.py", "--sets", *EXTERNAL, "--models", spec, "--corpus-dirs", *known, "--output", out)
        elif test == "flores":
            _script(root, "eval_flores.py", "--checkpoints", spec, "--corpus-dir", *known, "--output", out)
        elif test == "wiki-pairs":
            _script(root, "eval_wiki_pairs.py", "--checkpoints", spec, "--corpus-dir", *known, "--cache-dir",
                    data["wiki_cache"], "--output", out)
        else:
            raise ValueError(f"unknown test {test!r}")
        return single(test, json.loads(out.with_suffix(".json").read_text(encoding="utf-8")))


def single(test: str, report: dict, label: str | None = None) -> dict:
    """The part of a script's report about one model (`label`, or the only one)."""
    pick = lambda found: found[label] if label else next(iter(found.values()))
    if test == "external":
        return {"sets": {name: {"texts": s["texts"], "removed_as_in_corpus": s["removed_as_in_corpus"], **pick(s["models"])}
                         for name, s in report["sets"].items()}}
    if test == "flores":
        return {"dataset": report["dataset"], "split": report["split"],
                "languages": {code: {"scope": v["scope"], **pick(v["sentences"])} for code, v in report["languages"].items()}}
    if test == "wiki-pairs":
        return {"article": report["article"], "wikis": report["wikis"], "counts": report["counts"],
                "model": pick(report["models"])}
    return report


def measure(root: Path, languages: dict, only=(), store: Path = STORE) -> list[str]:
    """Compute what is missing or outdated; returns the names of the tests that failed."""
    models, data = load_local()
    registered = benchmark.load_registry()[1]
    failed = []
    for name, model in models.items():
        if model["kind"] == "tool" or (only and name not in only):          # tools are measured on GitHub
            continue
        for test in tests_of(model, registered):
            mark = fingerprint(model, test, data, registered, root)
            if (stored(name, test, store) or {}).get("fingerprint") == mark:
                continue
            print(f"measuring {name} / {test}", flush=True)
            try:
                save(name, test, mark, run(model, test, data, registered, root, languages), store)
            except (Exception, SystemExit) as error:          # the other tests still run
                print(f"{name} / {test} failed: {error}", flush=True)
                failed.append(f"{name} / {test}")
    return failed
