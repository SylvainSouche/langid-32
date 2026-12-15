"""Other language-identification tools, wrapped to produce our score matrix.

Each baseline returns probabilities over its own label set. They are mapped onto our classes
(34 languages, plus "other" when the data has it): a class's score is the summed probability
of the tool's labels for that language; everything else the tool can name goes to "other".
Two decision modes make the comparison fair in both directions:

* ``top1``  — how the tool is normally used: only its single best label counts.
* ``tuned`` — the full probability vector with per-language thresholds tuned on our validation
  split by the same rule as our models (scripts/tune_baseline_thresholds.py), which lets a
  softmax tool report several languages for a mix.
* ``confident`` — the top label, counted only when the tool is sure: its probability is at least
  a confidence cut-off and ahead of the second-best by at least a margin; otherwise nothing is
  detected (read as "other"). Candidates are our classes (the tool's labels summed per class)
  and each out-of-scope label on its own, so many small out-of-scope labels never add up. Both
  cut-offs are chosen on our validation split, as the pair giving the tool its best macro-F1
  (scripts/tune_baseline_thresholds.py), and saved to runs/baselines/<name>.confident.json.

A baseline is named ``baseline:<name>`` or ``baseline:<name>:<mode>`` (mode top1 or confident)
wherever a checkpoint path is accepted (evaluate_model, eval_flores, eval_wikipedia, criteria_table).
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "eval-data" / "baselines"
THRESHOLDS = ROOT / "runs" / "baselines"
OTHER = "other"

BASELINES = {
    "fasttext-lid176": {"kind": "fasttext", "labels": "iso1", "file": ("url", "lid.176.bin",
                        "https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.bin"),
                        "about": "fastText lid.176 (Meta, 2017), 176 languages, CC BY-SA 3.0"},
    "fasttext-lid176-ftz": {"kind": "fasttext", "labels": "iso1", "file": ("url", "lid.176.ftz",
                            "https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.ftz"),
                            "about": "fastText lid.176, compressed .ftz (917 KB), 176 languages, CC BY-SA 3.0"},
    "glotlid-v4": {"kind": "fasttext", "labels": "iso3", "file": ("hf", "cis-lmu/glotlid", "model_v4.bin"),
                   "about": "GlotLID v4 (CIS LMU), ~2,100 language varieties"},
    "openlid-v2": {"kind": "fasttext", "labels": "iso3", "file": ("hf", "laurievb/OpenLID-v2", "model.bin"),
                   "about": "OpenLID v2 (Burchell et al.), ~200 languages, GPL-3.0"},
    "openlid-v3": {"kind": "fasttext", "labels": "iso3", "file": ("url", "openlid-v3.bin",
                   "https://huggingface.co/HPLT/OpenLID-v3/resolve/main/openlid-v3.bin"),
                   "about": "OpenLID v3 (HPLT, 2026), better on closely related languages, GPL-3.0"},
    "nllb-lid218": {"kind": "fasttext", "labels": "iso3",
                    "file": ("url", "nllb-lid218.bin", "https://huggingface.co/facebook/"
                             "fasttext-language-identification/resolve/3af127d4124fc58b75666f3594bb5143b9757e78/model.bin"),
                    "about": "NLLB LID (Meta, 2022), 218 languages, CC BY-NC 4.0"},
    "langid-py": {"kind": "langid", "labels": "iso1", "about": "langid.py (Lui & Baldwin), 97 languages"},
    "lingua": {"kind": "lingua", "labels": "iso1", "about": "Lingua 2.x, 75 languages (no Maltese)"},
    "cld2": {"kind": "cld2", "labels": "iso1", "about": "Compact Language Detector 2 (Google), up to 3 languages with text shares"},
    "cld3": {"kind": "cld3", "labels": "iso1",
             "about": "Compact Language Detector 3 (Google), 107 languages, small neural network over hashed "
                      "character n-grams; gcld3 binding, or a table scored elsewhere (langid32.cld3_remote)"},
}

# ISO 639-3 codes per class; any script suffix is ignored. Arabic varieties written in Arabic
# script count as Arabic; Chinese macrolanguage codes count as Chinese.
ISO3 = {
    "bg": ["bul"], "hr": ["hrv"], "cs": ["ces"], "da": ["dan"], "nl": ["nld"], "en": ["eng"],
    "et": ["ekk", "est"], "fi": ["fin"], "fr": ["fra"], "de": ["deu"], "el": ["ell"], "hu": ["hun"],
    "ga": ["gle"], "it": ["ita"], "lv": ["lvs", "lav"], "lt": ["lit"], "mt": ["mlt"], "pl": ["pol"],
    "pt": ["por"], "ro": ["ron"], "sk": ["slk"], "sl": ["slv"], "es": ["spa"], "sv": ["swe"],
    "nb": ["nob", "nor"], "nn": ["nno"], "ru": ["rus"], "ja": ["jpn"], "zh": ["zho", "cmn"],
    "ko": ["kor"], "ar": ["arb", "ara", "arz", "ary", "apc", "ajp", "acm", "aeb", "ars", "acq", "ayl",
                          "apd", "afb", "arq", "abv", "ayp", "ayh", "pga", "shu", "ssh"],
    "tr": ["tur"], "ca": ["cat"], "is": ["isl"],
}
# ISO 639-1 style codes used by lid.176, langid.py, Lingua and CLD2. "no" is Norwegian
# (Bokmål in practice). "sh" is lid.176's Serbo-Croatian: since hr means standard Croatian,
# it says nothing about which of hr, bs or sr a text is, so it counts as no answer.
ISO1_EXTRA = {"no": "nb", "sh": None, "zh-Hant": "zh", "zh-hant": "zh", "iw": OTHER}


def class_for(label: str, scheme: str, classes: list[str]) -> str | None:
    """Our class for one tool label, OTHER for a language outside ours, None for 'unknown'."""
    label = label.removeprefix("__label__")
    if label in ("", "un", "und", "xx", "zxx"):
        return None
    if scheme == "iso3":
        code = label.split("_")[0]
        for ours, codes in ISO3.items():
            if code in codes and ours in classes:
                return ours
        return OTHER
    mapped = ISO1_EXTRA.get(label, label.lower())
    if mapped is None:
        return None
    return mapped if mapped in classes else OTHER


def model_file(name: str) -> Path:
    kind, *rest = BASELINES[name]["file"]
    if kind == "hf":
        from huggingface_hub import hf_hub_download
        return Path(hf_hub_download(rest[0], rest[1]))
    path = CACHE / rest[0]
    if not path.is_file():
        import urllib.request
        CACHE.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(rest[1], path)
    return path


class BaselineIdentifier:
    """Same interface as inference.LanguageIdentifier: .classes, .thresholds, .scores(texts)."""

    def __init__(self, name: str, classes: list[str], mode: str = "tuned"):
        if name not in BASELINES:
            raise ValueError(f"Unknown baseline {name!r}; known: {', '.join(BASELINES)}")
        if mode not in ("tuned", "top1", "confident"):
            raise ValueError("mode must be tuned, top1 or confident")
        self.name, self.mode, self.classes = name, mode, list(classes)
        self.spec = BASELINES[name]
        self.route = name if mode == "tuned" else f"{name}:{mode}"
        self.confidence, self.margin = 0.0, 0.0
        if mode == "confident":
            saved = THRESHOLDS / f"{name}.confident.json"
            if not saved.is_file():
                raise ValueError(f"{saved} is missing: run scripts/tune_baseline_thresholds.py --confident")
            data = json.loads(saved.read_text(encoding="utf-8"))
            self.confidence, self.margin = float(data["confidence"]), float(data["margin"])
        self.epoch, self.hyper, self.device = None, {}, "cpu"
        self.load_seconds = 0.0
        self._model = None
        self.use_cache = True
        self.unload_after_scoring = os.environ.get("LANGID32_BASELINE_UNLOAD", "1") == "1"
        self.thresholds = np.full(len(self.classes), 0.5, dtype=np.float32)
        self.thresholds_source = "default 0.5"
        if mode == "tuned":
            saved = THRESHOLDS / f"{name}.json"
            if saved.is_file():
                data = json.loads(saved.read_text(encoding="utf-8"))
                if data["classes"] == self.classes:
                    self.thresholds = np.asarray(data["thresholds"], dtype=np.float32)
                    self.thresholds_source = str(saved)

    # --- raw model access -----------------------------------------------------------------
    def _load(self):
        if self._model is not None:
            return self._model
        started = time.perf_counter()
        kind = self.spec["kind"]
        if kind == "fasttext":
            import fasttext
            fasttext.FastText.eprint = lambda *a, **k: None
            self._model = fasttext.load_model(str(model_file(self.name)))
        elif kind == "langid":
            from langid.langid import LanguageIdentifier, model
            self._model = LanguageIdentifier.from_modelstring(model, norm_probs=True)
        elif kind == "lingua":
            from lingua import LanguageDetectorBuilder
            self._model = LanguageDetectorBuilder.from_all_languages().build()
        elif kind == "cld2":
            import pycld2
            self._model = pycld2
        elif kind == "cld3":
            self._model = _Cld3Source()
        self.load_seconds = time.perf_counter() - started
        return self._model

    def _distributions(self, texts: list[str]) -> list[list[tuple[str, float]]]:
        """Per text, (tool label, probability or share) pairs."""
        model, kind = self._load(), self.spec["kind"]
        result = []
        if kind == "fasttext":
            for text in texts:
                pairs = model.f.predict(" ".join(text.split()), 20, 0.0, "replace")
                result.append([(label, float(p)) for p, label in pairs])
        elif kind == "langid":
            for text in texts:
                result.append([(label, float(p)) for label, p in model.rank(text)[:20]])
        elif kind == "lingua":
            for values in model.compute_language_confidence_values_in_parallel(texts):
                result.append([(v.language.iso_code_639_1.name.lower(), float(v.value)) for v in values[:20]])
        elif kind == "cld2":
            for text in texts:
                try:
                    _, _, details = model.detect(text, bestEffort=True)
                    result.append([(code, percent / 100.0) for _, code, percent, _ in details if percent])
                except Exception:   # CLD2 rejects some byte sequences
                    result.append([])
        elif kind == "cld3":
            result = [model.pairs(text) for text in texts]
        return result

    def top_two(self, texts: list[str]) -> np.ndarray:
        """Per text: best candidate (class index, -2 = an out-of-scope label, -1 = none), its
        probability and the second-best's (see the ``confident`` mode). Cached on disk."""
        digest = hashlib.sha256(("\0".join([self.name, "top2", *self.classes, ""]) + "\0".join(texts))
                                .encode("utf-8", "surrogatepass")).hexdigest()[:24]
        path = CACHE / "scores" / f"{self.name}-top2-{digest}.npy"
        if self.use_cache and path.is_file():
            return np.load(path)
        index = {c: i for i, c in enumerate(self.classes)}
        out = np.zeros((len(texts), 3), dtype=np.float32)
        out[:, 0] = -1
        for row, pairs in enumerate(self._distributions(texts)):
            candidates: dict = {}
            for label, value in pairs:
                target = class_for(label, self.spec["labels"], self.classes)
                if target is None:
                    continue
                key = index[target] if target in index and target != OTHER else ("oos", label)
                candidates[key] = candidates.get(key, 0.0) + value
            ranked = sorted(candidates.items(), key=lambda kv: -kv[1])
            if ranked:
                best = ranked[0][0]
                out[row] = (best if isinstance(best, int) else -2, ranked[0][1],
                            ranked[1][1] if len(ranked) > 1 else 0.0)
        if self.use_cache:
            path.parent.mkdir(parents=True, exist_ok=True)
            np.save(path, out)
            if self.unload_after_scoring and self.spec["kind"] == "fasttext":
                self._model = None
        return out

    def confident_scores(self, top: np.ndarray, confidence: float, margin: float) -> np.ndarray:
        """One-hot scores: the best class when sure enough, "other" for a sure out-of-scope label."""
        scores = np.zeros((len(top), len(self.classes)), dtype=np.float32)
        sure = (top[:, 1] >= confidence) & (top[:, 1] - top[:, 2] >= margin)
        rows = np.flatnonzero(sure & (top[:, 0] >= 0))
        scores[rows, top[rows, 0].astype(int)] = 1.0
        if OTHER in self.classes:
            scores[np.flatnonzero(sure & (top[:, 0] == -2)), self.classes.index(OTHER)] = 1.0
        return scores

    def _matrix(self, texts: list[str]) -> np.ndarray:
        index = {c: i for i, c in enumerate(self.classes)}
        scores = np.zeros((len(texts), len(self.classes)), dtype=np.float32)
        best = np.full(len(texts), -1)
        for row, pairs in enumerate(self._distributions(texts)):
            top_value = -1.0
            for label, value in pairs:
                target = class_for(label, self.spec["labels"], self.classes)
                if target is None:
                    continue
                if target in index:
                    scores[row, index[target]] += value
                if value > top_value:    # pairs are ranked: the first mapped label is the top one
                    top_value, best[row] = value, index.get(target, -2)
        if self.mode == "top1":
            onehot = np.zeros_like(scores)
            rows = np.flatnonzero(best >= 0)
            onehot[rows, best[rows]] = 1.0
            return onehot
        return np.clip(scores, 0.0, 1.0)

    def scores(self, texts: list[str], batch_size: int = 0) -> np.ndarray:
        """Score matrix; raw distributions are cached per text set on disk."""
        if self.mode == "confident":
            return self.confident_scores(self.top_two(texts), self.confidence, self.margin)
        if not self.use_cache or (self.spec["kind"] == "cld3" and os.environ.get("LANGID32_CLD3_RECORD")):
            return self._matrix(texts)
        digest = hashlib.sha256(("\0".join([self.name, self.mode, *self.classes, ""]) + "\0".join(texts))
                                .encode("utf-8", "surrogatepass")).hexdigest()[:24]
        path = CACHE / "scores" / f"{self.name}-{self.mode}-{digest}.npy"
        if path.is_file():
            return np.load(path)
        matrix = self._matrix(texts)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(path, matrix)
        if self.unload_after_scoring and self.spec["kind"] == "fasttext":
            self._model = None    # 0.8-1.2 GB each: keep at most one in memory across many models
        return matrix

    def detect(self, texts: list[str]) -> list[dict[str, float]]:
        return [{self.classes[i]: float(row[i]) for i in np.flatnonzero(row >= self.thresholds)}
                for row in self.scores(texts)]


class _Cld3Source:
    """gcld3 when installed; otherwise LANGID32_CLD3_RECORD / LANGID32_CLD3_TABLE (see cld3_remote)."""

    def __init__(self):
        from . import cld3_remote
        self.remote = cld3_remote
        self.record = os.environ.get("LANGID32_CLD3_RECORD")
        self.table_path = os.environ.get("LANGID32_CLD3_TABLE")
        self.model, self.table, self.meta, self.recorded = None, None, None, set()
        if self.record:
            return
        if self.table_path:
            self.table = {}
            with open(self.table_path, encoding="utf-8") as stream:
                for line in stream:
                    row = json.loads(line)
                    if "meta" in row:
                        self.meta = row["meta"]
                    else:
                        self.table[row["k"]] = [tuple(pair) for pair in row["p"]]
            return
        try:
            self.model = cld3_remote.detector()
        except ImportError as error:
            raise RuntimeError("cld3 needs gcld3, or LANGID32_CLD3_RECORD / LANGID32_CLD3_TABLE "
                               "(see langid32.cld3_remote)") from error

    def pairs(self, text: str) -> list[tuple[str, float]]:
        if self.model is not None:
            return self.remote.cld3_pairs(self.model, text)
        key = self.remote.text_key(text)
        if self.record:
            if key not in self.recorded:
                self.recorded.add(key)
                with open(self.record, "a", encoding="utf-8") as out:
                    out.write(json.dumps(text) + "\n")
            return []
        if key not in self.table:
            raise KeyError("text missing from the CLD3 table: record it first (langid32.cld3_remote)")
        return self.table[key]


def load_identifier(spec: str | Path, classes: list[str] | None = None, device: str | None = None):
    """A trained checkpoint path, or 'baseline:<name>[:top1]' (needs the data's classes)."""
    spec = str(spec)
    if spec.startswith("baseline:"):
        parts = spec.split(":")
        if classes is None:
            raise ValueError("Baselines need the class list of the data they are scored on")
        return BaselineIdentifier(parts[1], classes, parts[2] if len(parts) > 2 else "tuned")
    from .inference import LanguageIdentifier
    return LanguageIdentifier(spec, device=device)
