"""Benchmark registry, rows, scoring and metrics (command: evaluation/benchmark.py).

Models and tests are listed in config/benchmark/. Each (model, test) pair has a fingerprint made
of both entries, so a pair whose result carries the same fingerprint is not computed again.

Rows: a model is judged on its own languages. In scope, it sees the rows whose languages it all
knows. Out of scope, it sees texts in languages outside our 34 and should name none of its own.
Decisions are read in two ways, the same for every model:
  fixed  the rule of langid32.common.decision: a score of at least 0.5, and at least 0.2 above every
         language left out, so a mix can get several languages and a doubtful text none
  top1   the single best label
Nothing is tuned on any data, so a rate of false alarms is a property of the model.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np

from langid32.common.baselines import class_for
from langid32.common.decision import decide
from langid32.common.downloads import allowed, hub_file, require_allowed, url_file
from langid32.common.prepared import Rows, load_prepared
from langid32.common.settings import REPO_ROOT, load_config

REGISTRY = REPO_ROOT / "config" / "benchmark"
OTHER = "other"
SCORING_VERSION = 2             # raise it when a change here must recompute every result
AUGMENTED = ("names_only", "names_injected", "diacritics_stripped")
NAME = re.compile(r"[a-z0-9][a-z0-9-]*")
REVISION = re.compile(r"[0-9a-f]{40}")
MAX_JOBS = 256                  # GitHub's limit for one matrix


def classes() -> list[str]:
    return list(load_config()["project"]["languages"]) + [OTHER]


# --- registry -----------------------------------------------------------------------------
MODEL_KEYS = {"name", "shards", "kind", "repo", "revision", "output", "file", "labels", "about", "title", "scheme", "url", "sha256", "gated",
              "package", "version", "integrity", "module"}
TEST_KEYS = {"name", "title", "kind", "repo", "revision", "shards", "sha256", "gated", "about", "files", "text", "label",
             "scheme", "labels", "per_label", "scope", "report_apart", "pattern", "one_language", "code"}


def _entries(path: Path, table: str, allowed: set[str], needed: dict[str, tuple[str, ...]]) -> dict[str, dict]:
    found = {}
    for entry in tomllib.loads(path.read_text(encoding="utf-8")).get(table, []):
        name = str(entry.get("name", ""))
        if not NAME.fullmatch(name):
            raise ValueError(f"{path.name}: {name!r} is not a valid name (lower case, digits, dashes)")
        if name in found:
            raise ValueError(f"{path.name}: {name} is listed twice")
        if entry.get("kind") not in needed:
            raise ValueError(f"{path.name}: {name}: kind must be one of {', '.join(needed)}")
        source = (("package", "version", "integrity") if entry["kind"] == "npm"
                  else ("url", "sha256") if entry.get("url") else ("repo", "revision"))
        missing = [k for k in (*source, *needed[entry["kind"]]) if not entry.get(k)]
        unknown = sorted(set(entry) - allowed)
        if missing or unknown:
            raise ValueError(f"{path.name}: {name}: missing {missing}, unknown {unknown}")
        if "revision" in source and not REVISION.fullmatch(entry["revision"]):
            raise ValueError(f"{path.name}: {name}: revision must be a full commit id, not a branch")
        found[name] = entry
    return found


def load_registry(directory: Path = REGISTRY) -> tuple[dict, dict]:
    """(models, tests)."""
    models = _entries(directory / "models.toml", "model", MODEL_KEYS, {"transformer": ("output",), "ours": ("file",), "fasttext": ("file", "scheme"),
                                                                "npm": ("module",)})
    tests = _entries(directory / "tests.toml", "test", TEST_KEYS,
                     {"corpus": ("sha256",), "table": ("files", "text", "label", "scheme")})
    for name, model in models.items():
        if model["kind"] == "transformer" and model["output"] not in ("softmax", "sigmoid", "tokens"):
            raise ValueError(f"models.toml: {name}: unknown output {model['output']!r}")
    for name, test in tests.items():
        if test.get("scheme", "iso3") not in ("iso1", "iso3") or test.get("scope", "both") not in ("in", "out", "both"):
            raise ValueError(f"tests.toml: {name}: unknown scheme or scope")
    return models, tests


def digest(*parts) -> str:
    """Fingerprint of registry entries. What cannot change a result does not count."""
    kept = [{k: v for k, v in p.items() if k not in ("about", "title", "shards", "sha256", "gated", "code")} if isinstance(p, dict) else p for p in parts]
    return hashlib.sha256(json.dumps([SCORING_VERSION, *kept], sort_keys=True).encode()).hexdigest()[:16]


def fingerprint(model: dict, test: dict) -> str:
    return digest(model, test)


def shards_of(model: dict, test: dict) -> int:
    """Parallel jobs for one pair. A fastText model or a JavaScript tool reads a whole test in minutes; another
    fast model says so with shards = 1."""
    return 1 if model["kind"] in ("fasttext", "npm") else int(model.get("shards", test.get("shards", 1)))


def saved_fingerprint(path: Path) -> str | None:
    return json.loads(path.read_text()).get("fingerprint") if path.is_file() else None


def plan(results: Path, registry=None, only_models=(), only_tests=(), force: bool = False) -> dict:
    """The missing work: {units: [(model, test)], jobs: [matrix entries], deferred: [...]}."""
    models, tests = registry or load_registry()
    for wanted, known in ((only_models, models), (only_tests, tests)):
        unknown = sorted(set(wanted) - set(known))
        if unknown:
            raise ValueError(f"not in the registry: {', '.join(unknown)}")
    units, jobs, deferred = [], [], []
    for m, model in models.items():
        if only_models and m not in only_models:
            continue
        for t, test in tests.items():
            if only_tests and t not in only_tests:
                continue
            if not force and saved_fingerprint(results / "results" / t / f"{m}.json") == fingerprint(model, test):
                continue
            shards = shards_of(model, test)
            added = [{"model": m, "unit": t, "test": t, "shard": i, "shards": shards, "gated": bool(test.get("gated")),
                      "token": bool(test.get("gated") or model.get("gated"))}
                     for i in range(shards)]
            if len(jobs) + len(added) > MAX_JOBS:
                deferred.append((m, t))
                continue
            units.append((m, t))
            jobs += added
    return {"units": units, "jobs": jobs, "deferred": deferred}


# --- rows ---------------------------------------------------------------------------------
def rows_digest(rows: Rows) -> str:
    value = hashlib.sha256()
    for row_id, text in sorted(zip(rows.ids, rows.texts)):
        value.update(row_id.encode() + b"\0" + text.encode("utf-8", "surrogatepass") + b"\n")
    return value.hexdigest()


def label_class(label: str, test: dict, names: list[str]) -> str | None:
    """Our code for a test label, OTHER, or None to leave the row out."""
    mapped = test.get("labels", {}).get(label)
    if mapped is not None:
        if mapped != "skip" and mapped not in names:
            raise ValueError(f"{test['name']}: label {label} is mapped to unknown code {mapped!r}")
        return None if mapped == "skip" else mapped
    if test["scheme"] == "iso1":
        label = re.split(r"[-_]", label)[0]
    return class_for(label, test["scheme"], names)


def read_table(path: Path, columns: list[str], pattern: str | None = None) -> list[dict]:
    """The rows of a file. `pattern`, for other text formats, has one named group per column."""
    if pattern:
        with open(path, encoding="utf-8") as stream:
            return [found.groupdict() for found in (re.fullmatch(pattern, line.rstrip("\n")) for line in stream) if found]
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq
        return pq.read_table(path, columns=columns).to_pylist()
    with open(path, encoding="utf-8", newline="") as stream:
        if path.suffix in (".jsonl", ".json"):
            return [json.loads(line) for line in stream if line.strip()]
        if path.suffix in (".csv", ".tsv"):
            import csv
            return list(csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ","))
    raise ValueError(f"{path.name}: unsupported file type (use Parquet, JSONL, CSV or TSV)")


def table_rows(test: dict, files: list[tuple[str, Path]], names: list[str]) -> Rows:
    """Rows of a "table" test. `sources` holds each row's original label."""
    by_label: dict[str, list[str]] = {}
    from_name = test["label"] == "filename"
    for name, path in sorted(files):
        for row in read_table(path, [test["text"]] + ([] if from_name else [test["label"]]), test.get("pattern")):
            text = str(row[test["text"]] or "").strip()
            if text:
                by_label.setdefault(Path(name).stem if from_name else str(row[test["label"]]), []).append(text)
    scope, limit = test.get("scope", "both"), int(test.get("per_label", 0))
    if test.get("one_language"):                  # leave out the texts listed under several of our classes
        classes_of: dict[str, set] = {}
        for label, found in by_label.items():
            for text in found:
                classes_of.setdefault(text, set()).add(label_class(label, test, names))
        seen: set[str] = set()
        for label in sorted(by_label):
            kept = [t for t in dict.fromkeys(by_label[label]) if len(classes_of[t]) == 1 and t not in seen]
            seen.update(kept)
            by_label[label] = kept
    texts, labels, ids, sources = [], [], [], []
    for label in sorted(by_label):
        code = label_class(label, test, names)
        if code is None or (scope == "in" and code == OTHER) or (scope == "out" and code != OTHER):
            continue
        found = by_label[label]
        chosen = range(len(found))
        if limit and len(found) > limit:
            chosen = sorted(random.Random(f"flores:{label}").sample(chosen, limit))
        target = [int(c == code) for c in names]
        for i in chosen:
            texts.append(found[i])
            labels.append(target)
            ids.append(f"{label}:{i}")
            sources.append(label)
    return Rows(texts, np.asarray(labels, np.int8).reshape(len(texts), len(names)), ids, sources)


def rows_folder(test: dict, work: Path) -> Path:
    """Gated text has its own folder, which the workflow never caches."""
    return work / ("gated" if test.get("gated") else "rows") / f"{test['name']}-{digest(test)}"


def code_at(commit: str, folder: Path) -> Path:
    """This repository's files at a commit: a test is rebuilt with the code it was made with."""
    git = ["git", "-C", str(REPO_ROOT)]
    if subprocess.run([*git, "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True).returncode:
        subprocess.run([*git, "fetch", "-q", "--depth", "1", "origin", commit], check=True)
    folder.mkdir(parents=True, exist_ok=True)
    archive = subprocess.run([*git, "archive", commit, "src", "config"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(folder)], input=archive, check=True)
    return folder


def prepare(test: dict, work: Path) -> Path:
    """Download a test once; its fingerprint is checked when the registry gives one."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    from huggingface_hub import HfApi, snapshot_download
    out = rows_folder(test, work)
    if (out / "done").is_file():
        if test.get("sha256") not in (None, (out / "done").read_text().strip()):
            raise SystemExit(f"{test['name']}: the rows differ from the registered sha256")
        return out
    snapshot = work / "snapshot" / test["name"]
    splits = {}
    if test["kind"] == "corpus":
        snapshot_download(test["repo"], repo_type="dataset", revision=test["revision"],
                          allow_patterns=["data/*", "out_of_scope/*"], local_dir=snapshot)
        # A separate process gives its memory back before the rows are read.
        code = code_at(test["code"], snapshot / "code") if test.get("code") else REPO_ROOT
        subprocess.run([sys.executable, "-m", "langid32.training.training_data", "--input-dir", str(snapshot / "data"),
                        "--output-dir", str(snapshot / "prepared"), "--config", str(code / "config/langid32.toml"),
                        "--out-of-scope-dir", str(snapshot / "out_of_scope")], check=True, stdout=subprocess.DEVNULL,
                       env={**os.environ, "PYTHONPATH": str(code / "src")})
        _, names, prepared = load_prepared(snapshot / "prepared")
        if names != classes():
            raise SystemExit("The corpus has another language order than config/langid32.toml")
        splits = {"test": prepared["test"]}
    else:
        listed = HfApi().list_repo_files(test["repo"], repo_type="dataset", revision=test["revision"])
        wanted = [f for f in listed if any(fnmatch.fnmatch(f, p) for p in test["files"])]
        if not wanted:
            raise SystemExit(f"{test['name']}: no file matches {test['files']}")
        snapshot_download(test["repo"], repo_type="dataset", revision=test["revision"], allow_patterns=wanted,
                          local_dir=snapshot)
        splits = {"test": table_rows(test, [(f, snapshot / f) for f in wanted], classes())}
    found = rows_digest(splits["test"])
    print(f"{test['name']}: {len(splits['test'])} test rows, sha256 {found}", flush=True)
    if not len(splits["test"]):
        raise SystemExit(f"{test['name']}: no row left; check the label column, scheme and scope")
    if test.get("sha256") not in (None, found):
        raise SystemExit(f"{test['name']}: the rows differ from the registered sha256")
    out.mkdir(parents=True, exist_ok=True)
    for split, rows in splits.items():
        pq.write_table(pa.table({"id": rows.ids, "text": rows.texts, "source": rows.sources,
                                 "labels": pa.array(rows.labels.tolist(), pa.list_(pa.int8()))}), out / f"{split}.parquet")
    shutil.rmtree(snapshot)
    (out / "done").write_text(found + "\n")
    return out


def read_rows(work: Path, test: dict, unit: str) -> Rows:
    import pyarrow.parquet as pq
    table = pq.read_table(prepare(test, work) / "test.parquet")
    labels = np.asarray(table.column("labels").combine_chunks().flatten(), np.int8).reshape(table.num_rows, -1)
    return Rows(table.column("text").to_pylist(), labels, table.column("id").to_pylist(), table.column("source").to_pylist())


def kept_rows(rows: Rows, names: list[str], languages: list[str], kind: str) -> tuple[np.ndarray, np.ndarray]:
    """(in-scope rows whose languages the model all knows, rows in none of our languages)."""
    positive = rows.labels == 1
    allowed = np.isin(names, languages)
    original = ~np.isin(np.asarray(rows.sources, dtype=object), AUGMENTED)
    inside = np.flatnonzero(original & positive.any(1) & ~(positive & ~allowed).any(1))
    if kind == "corpus":             # its out-of-scope rows come from our own training pool
        return inside, np.zeros(0, np.int64)
    other = names.index(OTHER)
    return inside, np.flatnonzero(positive[:, other] & (positive.sum(1) == 1))


# --- models -------------------------------------------------------------------------------
def model_class(label: str, model: dict, names: list[str]) -> str | None:
    """Our class for a model label ('af-ZA', 'EN', 'B-EN', 'zh-TW'); None for 'O'."""
    if label in ("O", ""):
        return None
    if label[:2] in ("B-", "I-"):
        label = label[2:]
    label = model.get("labels", {}).get(label, label)
    return class_for(re.split(r"[-_]", label)[0].lower(), "iso1", names)


class Transformer:
    """A Hugging Face classifier. Remote code is never run."""
    derived_other = None                          # its "other" adds up real labels

    def __init__(self, model: dict, names: list[str], threads: int = 0):
        import torch
        from transformers import (AutoModelForSequenceClassification, AutoModelForTokenClassification, AutoTokenizer)
        if threads:
            torch.set_num_threads(threads)
        self.output, self.names = model["output"], names
        loader = AutoModelForTokenClassification if self.output == "tokens" else AutoModelForSequenceClassification
        where = {"revision": model["revision"], "trust_remote_code": False, "local_files_only": not allowed()}
        self.tokenizer = AutoTokenizer.from_pretrained(model["repo"], **where)
        self.model = loader.from_pretrained(model["repo"], **where).eval()
        config = self.model.config
        found = [model_class(config.id2label[i], model, names) for i in range(config.num_labels)]
        self.target = np.array([names.index(c) if c else -1 for c in found])
        self.languages = [c for c in names if c in found and c != OTHER]

    def __call__(self, texts: list[str]) -> tuple[np.ndarray, np.ndarray]:
        """(scores over our classes, best class: -1 none, -2 a language outside ours)."""
        import torch
        batch = self.tokenizer(texts, padding=True, truncation=True, max_length=512, return_tensors="pt")
        with torch.inference_mode():
            logits = self.model(**batch).logits.float()
        other = self.names.index(OTHER)
        scores = np.zeros((len(texts), len(self.names)), np.float32)
        if self.output == "tokens":
            top = np.full(len(texts), -1, np.int16)
            winners = self.target[logits.argmax(-1).numpy()]
            lengths = batch["attention_mask"].sum(1).numpy()
            for row, length in enumerate(lengths):
                tokens = winners[row, 1:length - 1]                  # without <s> and </s>
                named = tokens[tokens >= 0]
                if len(named):
                    scores[row] = np.bincount(named, minlength=len(self.names)) / len(tokens)
                    best = int(scores[row].argmax())
                    top[row] = -2 if best == other else best
            return scores, top
        probabilities = (logits.sigmoid() if self.output == "sigmoid" else logits.softmax(-1)).numpy()
        for column, target in enumerate(self.target):
            if target >= 0:
                scores[:, target] += probabilities[:, column]
        best = self.target[probabilities.argmax(1)]
        return np.clip(scores, 0, 1), np.where(best == other, -2, best).astype(np.int16)


class Ours:
    """One of our exported models, run by the pure-Python runtime."""

    def __init__(self, model: dict, names: list[str], threads: int = 0):
        from langid32 import runtime
        self.model = runtime.load(model.get("path")      # a local file, before it is published
                                  or hub_file(model["repo"], model["file"], model["revision"]))
        if self.model.classes != names:
            raise SystemExit("The model has another language order than config/langid32.toml")
        self.languages = [c for c in names if c != OTHER]
        self.derived_other = runtime.derived_other(self.model.hyper)
        self.other = names.index(OTHER)

    def __call__(self, texts: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Also the named languages: with outputs for close languages, the 35 scores are not enough."""
        from langid32 import runtime
        out, _ = runtime.split_clusters(self.model.outputs(texts), self.model.hyper)
        scores = runtime.public_scores(out, self.model.hyper)
        best = scores.argmax(1)
        return (scores, np.where(best == self.other, -2, best).astype(np.int16),
                runtime.named_languages(out, self.model.hyper))


class FastText:
    """A fastText identifier such as GlotLID. Its labels in one of our classes are added up."""
    derived_other = None                          # its "other" adds up real labels
    LABELS = 20                                   # best labels read per text

    def __init__(self, model: dict, names: list[str], threads: int = 0):
        import fasttext
        fasttext.FastText.eprint = lambda *a, **k: None
        path = (url_file(model["url"], Path("work") / "models" / model["file"], model["sha256"]) if model.get("url")
                else hub_file(model["repo"], model["file"], model["revision"]))
        self.model = fasttext.load_model(str(path))
        self.target = {label: class_for(label, model["scheme"], names) for label in self.model.get_labels()}
        found = set(self.target.values())
        self.names, self.languages = names, [c for c in names if c in found and c != OTHER]

    def __call__(self, texts: list[str]) -> tuple[np.ndarray, np.ndarray]:
        scores, top = np.zeros((len(texts), len(self.names)), np.float32), np.full(len(texts), -1, np.int16)
        for row, text in enumerate(texts):
            # The low-level call works with NumPy 2; a line break would end the text.
            for rank, (probability, label) in enumerate(self.model.f.predict(" ".join(text.split()), self.LABELS, 0.0, "replace")):
                code = self.target[label]
                if code is None:
                    continue
                scores[row, self.names.index(code)] += probability
                if rank == 0:
                    top[row] = -2 if code == OTHER else self.names.index(code)
        return np.clip(scores, 0, 1), top


JS_TOOLS = REPO_ROOT / "evaluation" / "js" / "identify.mjs"


def npm_folder(model: dict, work: Path = Path("work")) -> Path:
    """The npm package, installed without its scripts. Only the registered file is accepted."""
    folder = work / "npm" / f"{model['package']}-{model['version']}"
    if not (folder / "done").is_file():
        require_allowed(f"{model['package']} {model['version']}")
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "package.json").write_text('{"private": true}\n')
        subprocess.run(["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund", "--save-exact",
                        f"{model['package']}@{model['version']}"], cwd=folder, check=True, stdout=subprocess.DEVNULL)
        lock = json.loads((folder / "package-lock.json").read_text())
        if lock["packages"][f"node_modules/{model['package']}"]["integrity"] != model["integrity"]:
            raise SystemExit(f"{model['name']}: the package differs from the registered integrity")
        (folder / "done").touch()
    return folder


class Npm:
    """A JavaScript identifier, run by Node (evaluation/js/identify.mjs). Its labels in one of our classes
    are added up; the best class is the tool's own single answer."""
    derived_other = None                          # its "other" adds up real labels

    def __init__(self, model: dict, names: list[str], threads: int = 0):
        self.process = subprocess.Popen(["node", str(JS_TOOLS), model["module"], str(npm_folder(model))],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        found = {class_for(label, "iso1", names) for label in self._answer()}
        self.names, self.languages = names, [c for c in names if c in found and c != OTHER]

    def _answer(self):
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("the JavaScript tool stopped")
        return json.loads(line)

    def __call__(self, texts: list[str]) -> tuple[np.ndarray, np.ndarray]:
        scores, top = np.zeros((len(texts), len(self.names)), np.float32), np.full(len(texts), -1, np.int16)
        for row, text in enumerate(texts):
            self.process.stdin.write(json.dumps(text) + "\n")
            self.process.stdin.flush()
            best, pairs = self._answer()
            code = class_for(best, "iso1", self.names)
            if code is not None:
                top[row] = -2 if code == OTHER else self.names.index(code)
            for label, value in pairs:
                code = class_for(label, "iso1", self.names)
                if code is not None:
                    scores[row, self.names.index(code)] += value
        return np.clip(scores, 0, 1), top


# Our A2 in JavaScript, as the live demo runs it.
JS_MODEL = ("https://huggingface.co/spaces/SylvainSouche/langid-32-live/resolve/1c13dfa39c41353d27e0805546e3512c07f7d70e/model.js",
            "ba8e990220f80abe4abd1b1c1bb999708e9f22ec5191fc8eddb80ff81cdb7afb")


def speeds(models: dict, rows: Rows, work: Path, texts: int = 12_000):
    """(title, texts per second): JavaScript tools, our A2 in JavaScript, then our A2 in Python."""
    import time
    single = np.flatnonzero((rows.labels == 1).sum(1) == 1)
    chosen = [rows.texts[i] for i in random.Random("speed").sample(list(single), min(texts, len(single)))]
    lines = "".join(json.dumps(t) + "\n" for t in chosen)

    def node(module: str, folder: Path) -> float:
        return json.loads(subprocess.run(["node", str(JS_TOOLS), module, str(folder), "--speed"], input=lines,
                                         capture_output=True, text=True, check=True, encoding="utf-8").stdout)
    for model in (m for m in models.values() if m["kind"] == "npm"):
        yield model["title"], node(model["module"], npm_folder(model, work))
    for model in (m for m in models.values() if m["kind"] == "ours" and m["file"] == "a2-int8.safetensors"):
        file = hub_file(model["repo"], model["file"], model["revision"])
        code = url_file(JS_MODEL[0], work / "npm" / "langid32.mjs", JS_MODEL[1])
        yield f"{model['title']} (JavaScript)", node(f"langid32:{code}:{file}", work)
        ours, size, found = Ours(model, classes()), len(chosen) // 6, []
        for part in range(6):                     # as in identify.mjs: no text is read twice
            start = time.perf_counter()
            ours(chosen[part * size:(part + 1) * size])
            found.append(size / (time.perf_counter() - start))
        yield f"{model['title']} (Python)", sorted(found[1:])[2]


def load_model(model: dict, names: list[str], threads: int = 0):
    return {"npm": Npm, "ours": Ours, "fasttext": FastText, "transformer": Transformer}[model["kind"]](model, names, threads)


def score_shard(identifier, rows: Rows, names: list[str], kind: str, shard: int, shards: int, batch: int = 32) -> dict:
    """Scores of one shard; no text is kept."""
    inside, outside = kept_rows(rows, names, identifier.languages, kind)
    mine = np.sort(np.concatenate([inside, outside]))[shard::shards]
    order = mine[np.argsort([len(rows.texts[i]) for i in mine], kind="stable")]
    scores, top = np.zeros((len(order), len(names)), np.float16), np.zeros(len(order), np.int16)
    named = []                       # only from a model that names its languages itself
    for start in range(0, len(order), batch):
        part = order[start:start + batch]
        scores[start:start + len(part)], top[start:start + len(part)], *own = identifier([rows.texts[i] for i in part])
        named += own
        if start // batch % 50 == 0:
            print(f"{start + len(part)}/{len(order)}", flush=True)
    derived = identifier.derived_other
    extra = {"named": np.concatenate(named)} if named else {}
    return {**extra, "index": order, "scores": scores, "top": top, "languages": np.array(identifier.languages),
            "rows_sha256": np.array(rows_digest(rows)), "derived_other": np.array(-1 if derived is None else derived)}


# --- metrics ------------------------------------------------------------------------------
def in_scope_metrics(predicted: np.ndarray, actual: np.ndarray, languages: list[str]) -> dict:
    """predicted / actual: (rows, languages) booleans over the model's languages."""
    tp, fp, fn = (np.asarray(x.sum(0), float) for x in (predicted & actual, predicted & ~actual, ~predicted & actual))
    present = (tp + fn) > 0                                          # languages the test contains
    f1 = np.divide(2 * tp, 2 * tp + fp + fn, out=np.zeros_like(tp), where=(2 * tp + fp + fn) > 0)
    negatives = (~actual).sum(0)
    rate = np.divide(fp, negatives, out=np.zeros_like(fp), where=negatives > 0)
    exact, counts = (predicted == actual).all(1), actual.sum(1)
    result = {"rows": len(actual), "macro_f1": float(f1[present].mean()),
              "single_exact": float(exact[counts == 1].mean()) if (counts == 1).any() else None,
              "f1": {c: round(float(v), 4) for c, v, p in zip(languages, f1, present) if p},
              "false_positive_rate": {c: round(float(v), 6) for c, v in zip(languages, rate)}}
    for k in (2, 3, 4, 5):
        if (counts == k).any():
            result[f"mix{k}_exact"] = float(exact[counts == k].mean())
    return result


def rejection_metrics(named: np.ndarray, labels: np.ndarray, apart: list[str]) -> dict:
    """named: rows in none of our languages where the model still named one of its own."""
    per = {str(c): round(1 - float(named[labels == c].mean()), 4) for c in np.unique(labels)}
    side = {c: v for c, v in per.items() if c.startswith(tuple(apart))} if apart else {}
    main = {c: v for c, v in per.items() if c not in side}
    return {"rows": len(named), "languages": len(main),
            "rejected_mean": float(np.mean(list(main.values()))) if main else None,
            "apart_rejected_mean": float(np.mean(list(side.values()))) if side else None,
            "lowest": sorted(main.items(), key=lambda item: item[1])[:10], "per_language": per}


def merge_shards(paths: list[Path], shards: int) -> dict:
    parts = [np.load(p) for p in sorted(paths)]
    if len(parts) != shards:
        raise ValueError(f"{len(parts)} of {shards} shards")
    if len({str(p["rows_sha256"]) for p in parts}) != 1:
        raise ValueError("the shards were scored on different rows")
    index = np.concatenate([p["index"] for p in parts])
    order = np.argsort(index)
    extra = {"named": np.concatenate([p["named"] for p in parts])[order]} if all("named" in p for p in parts) else {}
    return {**extra, "index": index[order], "languages": [str(c) for c in parts[0]["languages"]],
            "derived_other": int(parts[0]["derived_other"]),
            "rows_sha256": str(parts[0]["rows_sha256"]),
            "scores": np.concatenate([p["scores"] for p in parts])[order].astype(np.float32),
            "top": np.concatenate([p["top"] for p in parts])[order]}


def check_cover(merged: dict, rows: Rows, names: list[str], kind: str) -> tuple[np.ndarray, np.ndarray]:
    """Positions, in the merged scores, of the in-scope and of the out-of-scope rows."""
    if merged["rows_sha256"] != rows_digest(rows):
        raise ValueError("the scores belong to other rows")
    inside, outside = kept_rows(rows, names, merged["languages"], kind)
    if not np.array_equal(merged["index"], np.sort(np.concatenate([inside, outside]))):
        raise ValueError("the shards do not cover the kept rows exactly")
    return np.searchsorted(merged["index"], inside), np.searchsorted(merged["index"], outside)


def evaluate(merged: dict, rows: Rows, names: list[str], test: dict,
             others: dict[str, list[str]] | None = None) -> dict:
    """In-scope and out-of-scope metrics of one model on one test, per decision mode.

    others: {model name: its languages}. The scores are also read on each of these language lists
    (`same_languages`), on the rows that model is judged on, so that the two can be compared."""
    inside, outside = check_cover(merged, rows, names, test["kind"])
    every = rows.labels[merged["index"]] == 1
    sources = np.asarray(rows.sources, dtype=object)[merged["index"]].astype(str)
    named = (merged["named"] if "named" in merged else
             decide(merged["scores"], merged["derived_other"] if merged["derived_other"] >= 0 else None))

    def read(languages: list[str], inside: np.ndarray) -> dict:
        columns = np.array([names.index(c) for c in languages])
        decisions = {"fixed": named[:, columns], "top1": merged["top"][:, None] == columns[None, :]}
        modes = {}
        for mode, predicted in decisions.items():
            entry = modes[mode] = {}
            if len(inside):
                entry["in_scope"] = in_scope_metrics(predicted[inside], every[inside][:, columns], languages)
            if len(outside):
                entry["out_of_scope"] = rejection_metrics(predicted[outside].any(1), sources[outside],
                                                          test.get("report_apart", []))
        return modes

    result = {"languages": merged["languages"], "rows_sha256": merged["rows_sha256"],
              "modes": read(merged["languages"], inside)}
    for other, languages in sorted((others or {}).items()):
        if set(languages) <= set(merged["languages"]):
            kept = kept_rows(rows, names, languages, test["kind"])[0]
            result.setdefault("same_languages", {})[other] = read(languages, np.searchsorted(merged["index"], kept))
    return result


def saved_languages(results: Path, models: dict) -> dict[str, list[str]]:
    """{model: its languages} for the other identifiers that have a result."""
    found = {}
    for m in (m for m, model in models.items() if model["kind"] != "ours"):
        path = next(iter(sorted((results / "results").glob(f"*/{m}.json"))), None)
        if path:
            found[m] = json.loads(path.read_text())["languages"]
    return found


def finish(units: list, shards_dir: Path, work: Path, results: Path, registry=None) -> list[str]:
    """Turn the scored shards into results; returns the units that failed."""
    models, tests = registry or load_registry()
    names, failed = classes(), []
    for unit in sorted({u for _, u in units}):                       # one test at a time: its rows are read once
        test = tests[unit]
        try:
            rows = read_rows(work, test, unit)
        except (Exception, SystemExit) as error:
            print(f"{unit}: {error}", flush=True)
            failed += [f"{m} / {u}" for m, u in units if u == unit]
            continue
        # Our models last: they are also read on the languages of the others.
        for m in sorted([m for m, u in units if u == unit], key=lambda m: models[m]["kind"] == "ours"):
            try:
                merged = merge_shards(list(shards_dir.glob(f"{m}--{unit}--*.npz")), shards_of(models[m], test))
                out = results / "results" / unit / f"{m}.json"
                value = {"fingerprint": fingerprint(models[m], test), "model": m, "test": unit,
                         "model_revision": models[m].get("revision") or models[m].get("sha256") or models[m]["version"], "test_revision": test["revision"],
                         **evaluate(merged, rows, names, test,
                                    saved_languages(results, models) if models[m]["kind"] == "ours" else None)}
            except ValueError as error:
                print(f"{m} / {unit}: {error}", flush=True)
                failed.append(f"{m} / {unit}")
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(value, indent=1) + "\n")
    return failed
