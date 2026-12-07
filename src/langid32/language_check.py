"""Agreement check for close languages, applied to candidate sentences before selection.

A sentence labelled with one language of a checked group is dropped when every configured
detector names the *same other* language of that group:

    [acquisition.language_check]
    enabled = true
    languages = ["nb", "nn"]
    detectors = ["glotlid-v4", "openlid-v3", "slide-fast"]

Unanimity across three independent detectors keeps the check conservative: it removes
Bokmål filed as Nynorsk and the reverse, and keeps sentences the detectors disagree on or
call something outside the group. Danish and Swedish are not checked: there the three
detectors agree mostly on correct sentences (Danish read as Bokmål).

Detectors:
    glotlid-v4   GlotLID v4 (fastText), top-1 label
    openlid-v3   OpenLID-v3 (HPLT, fastText), top-1 label
    slide-fast   SLIDE-fast (ltg, University of Oslo): an MLP over GlotLID v3 sentence
                 vectors with sigmoid outputs nb/nn/da/sv; no output >= 0.5 means "none"

Model files are downloaded at pinned revisions and verified by SHA-256 (MODELS below).
"""
from __future__ import annotations

import hashlib
import os
import time
from pathlib import Path
from typing import Callable

import numpy as np

from .baselines import ISO3

MODELS = {
    "glotlid-v4": ("cis-lmu/glotlid", "model_v4.bin", "e9592e0a9bc3b6f2a946de94faaa188d1dd6f522",
                   "3b26297652e105cb63acde0fbf5aa228161528b519331e58a7c94ea9fe58474c"),
    "glotlid-v3": ("cis-lmu/glotlid", "model_v3.bin", "e9592e0a9bc3b6f2a946de94faaa188d1dd6f522",
                   "a818b6bd42a628ab47d3dfc1578c7ea615c45381f3494c42535e31e8c4cafc9e"),
    "openlid-v3": ("HPLT/OpenLID-v3", "openlid-v3.bin", "6b9560483e17e42f48d86cebf22b4b58dffeaa70",
                   "01ec5bbf85975c52673c52b3d8585bc4cc0e4eb4636ad5591467bab56b118821"),
    "slide-fast": ("ltg/SLIDE-fast", "pytorch_model.bin", "742756ade1df5c72233131fa74aed35a24a7ef87",
                   "252efe954b2529ebea0c98653878d8dfdda074cd762caedab0befd7dc008755c"),
}
SLIDE_LABELS = ["nb", "nn", "da", "sv"]
DETECTORS = ("glotlid-v4", "openlid-v3", "slide-fast")


def model_path(name: str) -> Path:
    """Download (or reuse) one pinned model file and verify its SHA-256."""
    from huggingface_hub import hf_hub_download

    from huggingface_hub import constants as hf_constants

    from .progress import Heartbeat, folder_size, human_bytes

    repo, filename, revision, expected = MODELS[name]
    started = time.monotonic()
    with Heartbeat(f"model {repo}/{filename}", lambda: folder_size(hf_constants.HF_HUB_CACHE)):
        path = Path(hf_hub_download(repo, filename, revision=revision))
    print(f"[language-check] {name}: {human_bytes(path.stat().st_size)} ready in "
          f"{time.monotonic() - started:.0f}s", flush=True)
    if os.environ.get("LANGID32_SKIP_MODEL_HASH") != "1":
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1 << 24), b""):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError(f"{name}: SHA-256 mismatch for {repo}/{filename}@{revision}")
    return path


def iso3_class(label: str, languages: set[str]) -> str | None:
    """Map a GlotLID / OpenLID label (e.g. __label__nob_Latn) to a checked language or None."""
    code = label.removeprefix("__label__").split("_")[0]
    return next((ours for ours in languages if code in ISO3.get(ours, [])), None)


def fasttext_detector(path: Path, languages: set[str]) -> Callable[[list[str]], list[str | None]]:
    import fasttext

    fasttext.FastText.eprint = lambda *args, **kwargs: None
    model = fasttext.load_model(str(path))

    def run(texts):
        labels, _ = model.predict(texts, k=1)
        return [iso3_class(item[0], languages) if item else None for item in labels]
    return run, model


def slide_weights(path: Path) -> list[tuple[np.ndarray, np.ndarray]]:
    import torch

    state = torch.load(path, map_location="cpu", weights_only=True)
    names = [k for k in state if k.startswith("hidden") and k.endswith("weight")] + ["output.weight"]
    return [(state[k].float().numpy(), state[k.replace("weight", "bias")].float().numpy()) for k in names]


def slide_detector(weights, vectors_model, languages: set[str]):
    def run(texts):
        x = np.stack([vectors_model.get_sentence_vector(t) for t in texts]).astype(np.float32)
        for i, (w, b) in enumerate(weights):
            x = x @ w.T + b
            if i < len(weights) - 1:
                x = np.maximum(x, 0)
        p = 1 / (1 + np.exp(-x[:, :len(SLIDE_LABELS)]))
        best = p.argmax(axis=1)
        return [SLIDE_LABELS[j] if p[i, j] >= 0.5 and SLIDE_LABELS[j] in languages else None
                for i, j in enumerate(best)]
    return run


def agreed_other(language: str, votes: list[str | None]) -> str | None:
    """The other language every detector names, or None (keep the sentence)."""
    if not votes or any(v is None for v in votes):
        return None
    first = votes[0]
    return first if first != language and all(v == first for v in votes) else None


class LanguageCheck:
    """check(texts, language) -> list of agreed other languages (None = keep)."""

    def __init__(self, rule: dict, detectors: dict | None = None):
        self.languages = set(rule.get("languages", []))
        names = list(rule.get("detectors", DETECTORS))
        unknown = set(names) - set(DETECTORS)
        if unknown:
            raise ValueError(f"Unknown language-check detectors: {', '.join(sorted(unknown))}")
        if detectors is None:
            detectors = {}
            glot3 = None
            for name in names:
                if name == "slide-fast":
                    if glot3 is None:
                        _, glot3 = fasttext_detector(model_path("glotlid-v3"), self.languages)
                    detectors[name] = slide_detector(slide_weights(model_path(name)), glot3, self.languages)
                else:
                    detectors[name], _ = fasttext_detector(model_path(name), self.languages)
        self.detectors = [detectors[name] for name in names]
        self.names = names

    def applies(self, language: str) -> bool:
        return language in self.languages

    def check(self, texts: list[str], language: str) -> list[str | None]:
        if not texts:
            return []
        clean = [" ".join(t.split()) for t in texts]
        votes = [detector(clean) for detector in self.detectors]
        return [agreed_other(language, list(column)) for column in zip(*votes)]


def from_config(config: dict) -> LanguageCheck | None:
    rule = config.get("acquisition", {}).get("language_check", {})
    if not rule.get("enabled", False):
        return None
    return LanguageCheck(rule)


def text_key(language: str, text: str) -> tuple[str, str]:
    """Key of one normalized sentence; the builder looks dropped sentences up by it."""
    return language, hashlib.sha256(text.encode("utf-8")).hexdigest()


def scan_jsonl(check: LanguageCheck, paths, batch_size: int = 4096) -> dict[tuple[str, str], str]:
    """Run the check over JSONL candidate files before the build.

    Returns {(language, sha256 of the NFC, whitespace-collapsed text): agreed other language}
    for the sentences to drop. Running it as a separate pass lets the caller release the
    models (several GB) before the memory-heavy build and merge.
    """
    import json
    import unicodedata

    from .progress import Heartbeat

    drops: dict[tuple[str, str], str] = {}
    pending: dict[str, list[str]] = {}
    seen = {"rows": 0}

    def flush(language):
        texts = pending.pop(language, [])
        for text, other in zip(texts, check.check(texts, language)):
            if other is not None:
                drops[text_key(language, text)] = other

    heartbeat = Heartbeat("language-check pre-pass", lambda: seen["rows"], unit="rows").start()
    for path in paths:
        with open(path, encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                seen["rows"] += 1
                row = json.loads(line)
                language = str(row.get("language") or "")
                if not check.applies(language) or not row.get("text"):
                    continue
                text = unicodedata.normalize("NFC", " ".join(str(row["text"]).split()))
                pending.setdefault(language, []).append(text)
                if len(pending[language]) >= batch_size:
                    flush(language)
    for language in list(pending):
        flush(language)
    heartbeat.stop()
    return drops
