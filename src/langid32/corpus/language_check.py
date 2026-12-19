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
    glotlid-v3, nllb-lid218, lid176   fastText, used by the whole-sentence check only

Model files are downloaded at pinned revisions and verified by SHA-256 (MODELS below).
"""
from __future__ import annotations

import hashlib
import re
import os
import time
import urllib.request
from pathlib import Path
from typing import Callable

import numpy as np

from langid32.common.baselines import ISO1_EXTRA, ISO3
from langid32.common.downloads import hub_file, require_allowed

MODELS = {
    "glotlid-v4": ("cis-lmu/glotlid", "model_v4.bin", "e9592e0a9bc3b6f2a946de94faaa188d1dd6f522",
                   "3b26297652e105cb63acde0fbf5aa228161528b519331e58a7c94ea9fe58474c"),
    "glotlid-v3": ("cis-lmu/glotlid", "model_v3.bin", "e9592e0a9bc3b6f2a946de94faaa188d1dd6f522",
                   "a818b6bd42a628ab47d3dfc1578c7ea615c45381f3494c42535e31e8c4cafc9e"),
    "openlid-v3": ("HPLT/OpenLID-v3", "openlid-v3.bin", "6b9560483e17e42f48d86cebf22b4b58dffeaa70",
                   "01ec5bbf85975c52673c52b3d8585bc4cc0e4eb4636ad5591467bab56b118821"),
    "slide-fast": ("ltg/SLIDE-fast", "pytorch_model.bin", "742756ade1df5c72233131fa74aed35a24a7ef87",
                   "252efe954b2529ebea0c98653878d8dfdda074cd762caedab0befd7dc008755c"),
    "nllb-lid218": ("facebook/fasttext-language-identification", "model.bin",
                    "3af127d4124fc58b75666f3594bb5143b9757e78",
                    "8ded5749a2ad79ae9ab7c9190c7c8b97ff20d54ad8b9527ffa50107238fc7f6a"),
}
# The lid.176 file is only distributed at this address; it is checked by SHA-256 like the others.
LID176 = ("https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.bin",
          "7e69ec5451bc261cc7844e49e4792a85d7f09c06789ec800fc4a44aec362764e")
SLIDE_LABELS = ["nb", "nn", "da", "sv"]
DETECTORS = ("glotlid-v4", "openlid-v3", "slide-fast")


def model_path(name: str) -> Path:
    """Download (or reuse) one pinned model file and verify its SHA-256."""
    from huggingface_hub import constants as hf_constants

    from langid32.common.progress import Heartbeat, folder_size, human_bytes

    started = time.monotonic()
    if name == "lid176":
        (url, expected), repo, filename = LID176, "fasttext", "lid.176.bin"
        path = Path(hf_constants.HF_HUB_CACHE).parent / "langid32" / filename
        if not path.is_file():
            require_allowed(filename)
            path.parent.mkdir(parents=True, exist_ok=True)
            partial = path.with_suffix(".part")
            with Heartbeat(f"model {filename}", lambda: folder_size(path.parent)):
                urllib.request.urlretrieve(url, partial)
            partial.replace(path)
    else:
        repo, filename, revision, expected = MODELS[name]
        with Heartbeat(f"model {repo}/{filename}", lambda: folder_size(hf_constants.HF_HUB_CACHE)):
            path = Path(hub_file(repo, filename, revision))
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
    """Map a fastText label (__label__nob_Latn, or lid.176's __label__no) to a checked language."""
    code = label.removeprefix("__label__").split("_")[0]
    if len(code) == 2:
        code = ISO1_EXTRA.get(code, code)
        return code if code in languages else None
    return next((ours for ours in languages if code in ISO3.get(ours, [])), None)


_FASTTEXT: dict[str, object] = {}


def load_fasttext(path: Path):
    """One loaded fastText model per file, shared by the checks (GlotLID v4 is about 1.7 GB)."""
    import fasttext

    fasttext.FastText.eprint = lambda *args, **kwargs: None
    key = str(path)
    if key not in _FASTTEXT:
        _FASTTEXT[key] = fasttext.load_model(key)
    return _FASTTEXT[key]


def release_models() -> None:
    """Free the shared models before the memory-heavy build."""
    _FASTTEXT.clear()


def fasttext_detector(path: Path, languages: set[str]) -> Callable[[list[str]], list[str | None]]:
    model = load_fasttext(path)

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


# Segments: sentence-final punctuation, a dash between spaces, and (for longer rows) the two
# halves by words, so "English start, French end" without punctuation is still seen.
SEGMENT_SPLIT = re.compile(r"(?<=[.!?;:])\s+|\s+[–—-]\s+")


def segments(text: str, min_words: int) -> list[str]:
    words = text.split()
    parts = [part for part in SEGMENT_SPLIT.split(text) if len(part.split()) >= min_words]
    if len(words) >= 2 * min_words:
        half = len(words) // 2
        parts += [" ".join(words[:half]), " ".join(words[half:])]
    return parts if len(parts) >= 2 else []


def probability_detector(name: str, languages: set[str]):
    """run(texts) -> [(our language or None, probability)] for one fastText model."""
    model = load_fasttext(model_path(name))
    codes: dict[str, str | None] = {}

    def run(texts):
        labels, probabilities = model.predict(texts, k=1)
        out = []
        for label, probability in zip(labels, probabilities):
            top = label[0] if len(label) else ""
            if top not in codes:          # label -> our code, looked up once per label
                codes[top] = iso3_class(top, languages) if top else None
            out.append((codes[top], float(probability[0]) if len(probability) else 0.0))
        return out
    return run


class SegmentCheck:
    """Mixed-language rows: check(texts, language) -> the other language found, or None.

    A row of one language is dropped when every detector names the same other in-scope
    language for one of its segments of min_words words or more, each with probability
    min_probability or more. Close pairs (nb/nn, cs/sk, ...) are left to the close-language
    check: a detector naming the neighbour on one segment says little. Languages written
    without spaces (zh, ja) are not checked: their segments cannot be counted in words.
    """

    def __init__(self, rule: dict, languages, detectors: dict | None = None):
        self.all_languages = set(languages)
        self.languages = self.all_languages - set(rule.get("skip_languages", []))
        self.min_words = int(rule.get("min_words", 5))
        self.min_probability = float(rule.get("min_probability", 0.9))
        self.close = {frozenset(pair) for pair in rule.get("close_pairs", [])}
        names = list(rule.get("detectors", ["glotlid-v4", "openlid-v3"]))
        if set(names) - {"glotlid-v4", "openlid-v3"}:
            raise ValueError("segment check detectors must be fastText models: glotlid-v4, openlid-v3")
        if self.min_words < 2 or not 0.5 <= self.min_probability <= 1.0:
            raise ValueError("segment check: min_words >= 2 and 0.5 <= min_probability <= 1")
        if detectors is None:
            detectors = {name: probability_detector(name, self.all_languages) for name in names}
        self.detectors = [detectors[name] for name in names]
        self.names = names

    def applies(self, language: str) -> bool:
        return language in self.languages

    def check(self, texts: list[str], language: str) -> list[str | None]:
        found: list[str | None] = [None] * len(texts)
        owners, parts = [], []
        for index, text in enumerate(texts):
            for part in segments(" ".join(text.split()), self.min_words):
                owners.append(index)
                parts.append(part)
        if not parts:
            return found
        votes = [detector(parts) for detector in self.detectors]
        for owner, column in zip(owners, zip(*votes)):
            codes = {code for code, _ in column}
            if (found[owner] is None and len(codes) == 1 and None not in codes
                    and all(probability >= self.min_probability for _, probability in column)):
                other = next(iter(codes))
                if other != language and frozenset((other, language)) not in self.close:
                    found[owner] = other
        return found


WHOLE_DETECTORS = ("glotlid-v3", "openlid-v3", "nllb-lid218", "lid176")


class WholeSentenceCheck:
    """Sentences in another in-scope language: check(texts, language) -> that language, or None.

    Pieces of a document take the document's language, so a quoted title or an untranslated
    name is filed under the wrong one. The segment check compares parts of a row and skips rows
    it cannot cut (most rows under ten words). Here the whole row is read, whatever its length:
    it is dropped when all detectors name the same other language, each with min_probability or
    more. Four must agree, so the limit can be lower than for two: fastText is seldom sure of a
    short sentence, even when it is right.
    """

    def __init__(self, rule: dict, languages, detectors: dict | None = None):
        self.languages = set(languages)
        self.min_probability = float(rule.get("min_probability", 0.5))
        self.close = {frozenset(pair) for pair in rule.get("close_pairs", [])}
        self.names = list(rule.get("detectors", WHOLE_DETECTORS))
        if len(self.names) < 2 or set(self.names) - set(WHOLE_DETECTORS):
            raise ValueError("whole-sentence check: two or more detectors of " + ", ".join(WHOLE_DETECTORS))
        if not 0 < self.min_probability <= 1:
            raise ValueError("whole-sentence check: 0 < min_probability <= 1")
        if detectors is None:
            detectors = {name: probability_detector(name, self.languages) for name in self.names}
        self.detectors = [detectors[name] for name in self.names]

    def applies(self, language: str) -> bool:
        return language in self.languages

    def check(self, texts: list[str], language: str) -> list[str | None]:
        if not texts:
            return []
        clean = [" ".join(text.split()) for text in texts]
        found = []
        for column in zip(*(detector(clean) for detector in self.detectors)):
            other = agreed_other(language, [code for code, _ in column])
            sure = all(probability >= self.min_probability for _, probability in column)
            found.append(other if other and sure and frozenset((other, language)) not in self.close else None)
        return found


def whole_sentence_check_from_config(config: dict) -> WholeSentenceCheck | None:
    rule = config.get("acquisition", {}).get("whole_sentence_check", {})
    if not rule.get("enabled", False):
        return None
    return WholeSentenceCheck(rule, config["project"]["languages"])


def segment_check_from_config(config: dict) -> SegmentCheck | None:
    rule = config.get("acquisition", {}).get("segment_check", {})
    if not rule.get("enabled", False):
        return None
    return SegmentCheck(rule, config["project"]["languages"])


def from_config(config: dict) -> LanguageCheck | None:
    rule = config.get("acquisition", {}).get("language_check", {})
    if not rule.get("enabled", False):
        return None
    return LanguageCheck(rule)


def text_key(language: str, text: str) -> tuple[str, str]:
    """Key of one normalized sentence; the builder looks dropped sentences up by it."""
    return language, hashlib.sha256(text.encode("utf-8")).hexdigest()


SEGMENT_PREFIX = "segment:"
WHOLE_PREFIX = "whole:"


def scan_jsonl(checks, paths, batch_size: int = 4096) -> dict[tuple[str, str], str]:
    """Run the checks over JSONL candidate files before the build.

    checks: one check (LanguageCheck, SegmentCheck, WholeSentenceCheck) or a list of them. Returns {(language, sha256 of
    the repaired, NFC, whitespace-collapsed text): reason} for the sentences to drop: the
    agreed other language for the close-language check, "segment:<language>" for a mixed row,
    "whole:<language>" for a row entirely in another language.
    Text goes through the same encoding repair as the build, so the keys match. Running it as
    a separate pass lets the caller release the models (several GB) before the build and merge.
    """
    import json
    import unicodedata

    from langid32.common.progress import Heartbeat
    from langid32.corpus.text_quality import repair_encoding

    if not isinstance(checks, (list, tuple)):
        checks = [checks]
    checks = [check for check in checks if check is not None]
    drops: dict[tuple[str, str], str] = {}
    pending: dict[str, list[str]] = {}
    seen = {"rows": 0}

    def flush(language):
        texts = pending.pop(language, [])
        for check in checks:
            if not check.applies(language):
                continue
            prefix = (SEGMENT_PREFIX if isinstance(check, SegmentCheck)
                      else WHOLE_PREFIX if isinstance(check, WholeSentenceCheck) else "")
            for text, other in zip(texts, check.check(texts, language)):
                if other is not None:
                    drops.setdefault(text_key(language, text), prefix + other)

    heartbeat = Heartbeat("language-check pre-pass", lambda: seen["rows"], unit="rows").start()
    for path in paths:
        with open(path, encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                seen["rows"] += 1
                row = json.loads(line)
                language = str(row.get("language") or "")
                if not any(check.applies(language) for check in checks) or not row.get("text"):
                    continue
                repaired, encoding = repair_encoding(str(row["text"]))
                if encoding == "damaged":
                    continue
                text = unicodedata.normalize("NFC", " ".join(repaired.split()))
                pending.setdefault(language, []).append(text)
                if len(pending[language]) >= batch_size:
                    flush(language)
    for language in list(pending):
        flush(language)
    heartbeat.stop()
    return drops
