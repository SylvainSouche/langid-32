"""langid-32 inference without PyTorch: NumPy and the Python standard library only.

This file is self-contained: it can be copied next to a model file and used on its own.

    from runtime import load
    model = load("a2-b128k-h512-int8.safetensors")
    model.detect(["Dobar dan, kako ste?", "God dag. Hvordan har du det?"])
    model.scores(texts)          # (texts, 35) presence scores, columns = model.classes

A model file is a safetensors file. Its header metadata (key "langid32") holds the route, the
classes, the shape settings and, for quantised tensors, their bit width.
A quantised weight matrix is stored as integers ("<name>.q", int8, or uint8 bit-packed below
8 bits) with one FP16 scale per row ("<name>.scale"); it is expanded to float32 at load time.

Routes:
  A1  hashed character n-grams (2-5, BLAKE2b) -> one linear layer
  A2  hashed character n-grams -> averaged embeddings -> ReLU hidden layer(s) -> linear head
  B   byte Transformer (B and B2 shapes), first max_bytes UTF-8 bytes

A B model can also be an .onnx file, with its settings in the same metadata key: it then runs on ONNX Runtime,
the only case that needs a package besides NumPy (onnxruntime).

Scores are independent presence probabilities, one per language plus "other". One fixed rule names
languages, the same for every model: a score of at least 0.5, and at least 0.2 above every language
left out (see `decide`). Clusters (nb|nn, hr|bos_Latn|srp_Latn) have a presence output; a member's
score is presence x lean. A cluster that is present while none of its members is detected is
reported by its name.
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
from pathlib import Path

import numpy as np

FORMAT = "langid32-safetensors-1"
ONNX_FORMAT = "langid32-onnx-1"
_DTYPES = {"F32": np.float32, "F16": np.float16, "I8": np.int8, "U8": np.uint8, "I64": np.int64}
_NAMES = {np.dtype(v): k for k, v in _DTYPES.items()}
BYTE_CLS, BYTE_OFFSET = 1, 3
CONFIDENCE, LEAD = 0.5, 0.2          # the decision rule; fixed, never tuned


# Files ----------------------------------------------------------------------------------------

def read_safetensors(path: str | Path) -> tuple[dict[str, np.ndarray], dict[str, str]]:
    """Tensors and header metadata of a safetensors file."""
    data = Path(path).read_bytes()
    (size,) = struct.unpack("<Q", data[:8])
    header = json.loads(data[8:8 + size])
    metadata = header.pop("__metadata__", {}) or {}
    base = 8 + size
    tensors = {}
    for name, spec in header.items():
        dtype = np.dtype(_DTYPES[spec["dtype"]])
        start, end = spec["data_offsets"]
        tensors[name] = np.frombuffer(data, dtype=dtype, count=(end - start) // dtype.itemsize,
                                      offset=base + start).reshape(spec["shape"])
    return tensors, metadata


def write_safetensors(path: str | Path, tensors: dict[str, np.ndarray], metadata: dict[str, str]) -> None:
    """Write tensors (C order, little-endian) and string metadata as a safetensors file."""
    header, chunks, offset = {}, [], 0
    for name in sorted(tensors):
        array = np.ascontiguousarray(tensors[name])
        raw = array.astype(array.dtype.newbyteorder("<"), copy=False).tobytes()
        header[name] = {"dtype": _NAMES[array.dtype], "shape": list(array.shape),
                        "data_offsets": [offset, offset + len(raw)]}
        chunks.append(raw)
        offset += len(raw)
    header["__metadata__"] = metadata
    encoded = json.dumps(header, separators=(",", ":")).encode("utf-8")
    encoded += b" " * ((-len(encoded)) % 8)
    with Path(path).open("wb") as stream:
        stream.write(struct.pack("<Q", len(encoded)))
        stream.write(encoded)
        for chunk in chunks:
            stream.write(chunk)


def pack_bits(values: np.ndarray, bits: int) -> np.ndarray:
    """Unsigned integers below 2**bits, packed most significant bit first."""
    planes = np.unpackbits(values.astype(np.uint8).reshape(-1, 1), axis=1)[:, 8 - bits:]
    return np.packbits(planes.reshape(-1))


def unpack_bits(packed: np.ndarray, bits: int, count: int) -> np.ndarray:
    planes = np.unpackbits(packed)[:count * bits].reshape(count, bits)
    weights = (1 << np.arange(bits - 1, -1, -1)).astype(np.uint8)
    return (planes * weights).sum(1).astype(np.uint8)


def expand(tensors: dict[str, np.ndarray], quantized: dict[str, dict]) -> dict[str, np.ndarray]:
    """Float32 weights: quantised matrices are integers x per-row scales."""
    out = {name: value.astype(np.float32) for name, value in tensors.items()
           if not name.endswith((".q", ".scale"))}
    for name, spec in quantized.items():
        bits, shape = int(spec["bits"]), tuple(spec["shape"])
        stored = tensors[name + ".q"]
        if bits < 8:
            levels = 2 ** (bits - 1) - 1
            values = unpack_bits(stored, bits, shape[0] * shape[1]).astype(np.int16) - levels
        else:
            values = stored.astype(np.int16)
        scale = tensors[name + ".scale"].astype(np.float32)
        out[name] = values.reshape(shape).astype(np.float32) * scale[:, None]
    return out


# Features -------------------------------------------------------------------------------------

# Hashing each n-gram is most of A1's and A2's time, in a loop Python runs on one core.
# Frequent n-grams repeat across texts, so their 64-bit hashes are kept: a dictionary lookup
# is several times cheaper than a BLAKE2b call. The cache stops growing at NGRAM_CACHE_LIMIT
# entries (about 25 MB); n-grams seen later are hashed every time. Results are unchanged.
NGRAM_CACHE_LIMIT = 200_000
_ngram_hashes: dict[str, int] = {}


def _ngram_hash(ngram: str) -> int:
    digest = hashlib.blake2b(ngram.encode("utf-8"), digest_size=8, person=b"langid32").digest()
    value = int.from_bytes(digest, "little")
    if len(_ngram_hashes) < NGRAM_CACHE_LIMIT:
        _ngram_hashes[ngram] = value
    return value


def char_ngram_ids(text: str, buckets: int, min_n: int = 2, max_n: int = 5) -> list[int]:
    """Character n-grams of "^text$", hashed with BLAKE2b (8 bytes, person "langid32")."""
    marked = "^" + text + "$"
    known = _ngram_hashes.get
    ids = []
    for n in range(min_n, max_n + 1):
        for start in range(max(0, len(marked) - n + 1)):
            ngram = marked[start:start + n]
            value = known(ngram)
            if value is None:
                value = _ngram_hash(ngram)
            ids.append(value % buckets)
    return ids


def byte_ids(text: str, max_bytes: int) -> np.ndarray:
    raw = np.frombuffer(text.encode("utf-8")[:max_bytes], dtype=np.uint8).astype(np.int64)
    return np.concatenate([[BYTE_CLS], raw + BYTE_OFFSET])


# Networks -------------------------------------------------------------------------------------

def _sigmoid(x: np.ndarray) -> np.ndarray:
    return (1.0 / (1.0 + np.exp(-x.astype(np.float64)))).astype(np.float32)


def _layer_norm(x: np.ndarray, weight: np.ndarray, bias: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    mean = x.mean(-1, keepdims=True)
    var = ((x - mean) ** 2).mean(-1, keepdims=True)
    return (x - mean) / np.sqrt(var + eps) * weight + bias


def _erf(x: np.ndarray) -> np.ndarray:
    # Numerical Recipes' erfc approximation (fractional error below 1.2e-7): close enough to
    # PyTorch's exact GELU that scores differ by about 1e-6.
    z = np.abs(x)
    t = 1.0 / (1.0 + 0.5 * z)
    poly = -z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (
        -0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (
            -0.82215223 + t * 0.17087277))))))))
    return np.sign(x) * (1.0 - t * np.exp(poly))


def _gelu(x: np.ndarray) -> np.ndarray:
    return 0.5 * x * (1.0 + _erf(x / math.sqrt(2.0)))


class _A1:
    def __init__(self, w: dict, hyper: dict):
        self.buckets = int(hyper["ngram_buckets"])
        self.weight_t = np.ascontiguousarray(w["weight"].T)          # buckets x outputs
        self.bias = w["bias"]

    def logits(self, text: str) -> np.ndarray:
        ids = char_ngram_ids(text, self.buckets)
        return (self.weight_t[ids].sum(0) if ids else np.zeros_like(self.bias)) + self.bias


class _A2:
    def __init__(self, w: dict, hyper: dict):
        self.buckets = int(hyper["ngram_buckets"])
        self.embedding = w["embedding.weight"]
        self.pooling = str(hyper.get("pooling") or "mean")
        self.hidden = []
        k = 0
        while f"hidden.{k}.weight" in w:
            self.hidden.append((w[f"hidden.{k}.weight"].T.copy(), w[f"hidden.{k}.bias"]))
            k += 3                                                   # Linear, ReLU, Dropout
        self.classifier = (w["classifier.weight"].T.copy(), w["classifier.bias"])

    def logits(self, text: str) -> np.ndarray:
        ids = char_ngram_ids(text, self.buckets) or [0]
        rows = self.embedding[ids]
        x = rows.mean(0)
        if self.pooling == "mean_max":
            x = np.concatenate([x, rows.max(0)])
        for weight, bias in self.hidden:
            x = np.maximum(x @ weight + bias, 0.0)
        return x @ self.classifier[0] + self.classifier[1]


class _B:
    def __init__(self, w: dict, hyper: dict):
        self.max_bytes = int(hyper["max_bytes"])
        self.heads = int(hyper["heads"])
        self.byte_embedding = w["byte_embedding.weight"]
        self.position_embedding = w["position_embedding.weight"]
        self.blocks = []
        k = 0
        while f"blocks.{k}.norm1.weight" in w:
            p = f"blocks.{k}."
            self.blocks.append({
                "n1": (w[p + "norm1.weight"], w[p + "norm1.bias"]),
                "in": (w[p + "attention.in_proj_weight"].T.copy(), w[p + "attention.in_proj_bias"]),
                "out": (w[p + "attention.out_proj.weight"].T.copy(), w[p + "attention.out_proj.bias"]),
                "n2": (w[p + "norm2.weight"], w[p + "norm2.bias"]),
                "ff1": (w[p + "ff.0.weight"].T.copy(), w[p + "ff.0.bias"]),
                "ff2": (w[p + "ff.2.weight"].T.copy(), w[p + "ff.2.bias"])})
            k += 1
        self.final_norm = (w["final_norm.weight"], w["final_norm.bias"])
        self.classifier = (w["classifier.weight"].T.copy(), w["classifier.bias"])

    def logits(self, text: str) -> np.ndarray:
        ids = byte_ids(text, self.max_bytes)
        x = self.byte_embedding[ids] + self.position_embedding[:len(ids)]
        length, dim = x.shape
        head = dim // self.heads
        for block in self.blocks:
            h = _layer_norm(x, *block["n1"])
            qkv = h @ block["in"][0] + block["in"][1]
            q, k, v = (qkv[:, i * dim:(i + 1) * dim].reshape(length, self.heads, head).transpose(1, 0, 2)
                       for i in range(3))
            scores = q @ k.transpose(0, 2, 1) / math.sqrt(head)
            scores = np.exp(scores - scores.max(-1, keepdims=True))
            attended = (scores / scores.sum(-1, keepdims=True)) @ v
            attended = attended.transpose(1, 0, 2).reshape(length, dim)
            x = x + attended @ block["out"][0] + block["out"][1]
            h = _layer_norm(x, *block["n2"])
            x = x + _gelu(h @ block["ff1"][0] + block["ff1"][1]) @ block["ff2"][0] + block["ff2"][1]
        return _layer_norm(x[0], *self.final_norm) @ self.classifier[0] + self.classifier[1]


class _Onnx:
    """A byte Transformer run by ONNX Runtime instead of NumPy."""

    def __init__(self, session, hyper: dict):
        self.session, self.max_bytes = session, int(hyper["max_bytes"])

    def logits(self, text: str) -> np.ndarray:
        ids = np.asarray(byte_ids(text, self.max_bytes), dtype=np.int64)
        return self.session.run(None, {"input_ids": np.pad(ids, (0, max(0, 2 - len(ids))))[None, :]})[0][0]


def _open_onnx(path: str | Path, threads: int):
    import onnxruntime
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = threads
    session = onnxruntime.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])
    meta = json.loads(session.get_modelmeta().custom_metadata_map.get("langid32", "{}"))
    if meta.get("format") != ONNX_FORMAT:
        raise ValueError(f"{path}: not a {ONNX_FORMAT} file")
    return session, meta


_ROUTES = {"a1": _A1, "a2": _A2, "b": _B, "b2": _B}


# Decisions ------------------------------------------------------------------------------------

def decide(scores: np.ndarray, derived: int | None = None) -> np.ndarray:
    """Named languages (booleans). See langid32.common.decision, of which this is a copy."""
    scores = np.asarray(scores, dtype=np.float32)
    if scores.size == 0:
        return np.zeros(scores.shape, dtype=bool)
    confident = scores >= CONFIDENCE
    rivals = np.where(confident, -1.0, scores)
    if derived is not None:
        rivals[:, derived] = -1.0
    return confident & (scores - rivals.max(1, keepdims=True) >= LEAD)


def derived_other(hyper: dict) -> int | None:
    """Column of "other" when it is 1 - the highest language score, else None."""
    return int(hyper["other_index"]) if hyper.get("oos_output", "single") == "none" else None


def split_clusters(raw: np.ndarray, hyper: dict) -> tuple[np.ndarray, np.ndarray]:
    """Outputs -> (outputs with member scores, cluster presence). See langid32.training.clusters.split."""
    clusters = hyper.get("clusters") or []
    if not clusters:
        return raw, np.zeros((len(raw), 0), dtype=np.float32)
    presence = raw[:, -len(clusters):]
    out = raw[:, :-len(clusters)].copy()
    for k, cluster in enumerate(clusters):
        out[:, cluster["internal"]] *= presence[:, k:k + 1]
    return out, presence.astype(np.float32)


def own_other(hyper: dict) -> bool:
    """Mode neighbours with a trained output for "other" itself, the last group."""
    return (hyper.get("oos_groups") or [None])[-1] == "other"


def public_scores(out: np.ndarray, hyper: dict) -> np.ndarray:
    """35 reported scores. "none": other = 1 - the highest in-scope score. "groups": the highest
    out-of-scope group. "neighbours": see below."""
    mode = hyper.get("oos_output", "single")
    if mode == "single" or out.size == 0:
        return out
    if mode not in ("none", "groups", "neighbours"):
        raise ValueError(f"unknown output mode {mode!r}")
    groups = len(hyper.get("oos_groups") or [])
    if mode == "neighbours":
        # other = the highest close language, or 1 - the highest of every output when none is high.
        in_scope, close = out[:, :-groups], out[:, -groups:].max(1)
        # With an output of its own (the last group), nothing is derived.
        other = close if own_other(hyper) else np.maximum(1.0 - np.maximum(in_scope.max(1), close), close)
        return np.insert(in_scope, int(hyper["other_index"]), other, axis=1).astype(np.float32)
    in_scope = out[:, :out.shape[1] - groups] if groups else out
    other = out[:, -groups:].max(1) if groups else 1.0 - in_scope.max(1)
    return np.insert(in_scope, int(hyper["other_index"]), other, axis=1).astype(np.float32)


def named_languages(out: np.ndarray, hyper: dict) -> np.ndarray:
    """Named languages (booleans, 35 columns) from the outputs with member scores.

    Mode neighbours: close languages outside the 34 (Galician, Bosnian...) have outputs of their own.
    The rule treats the highest of them as one more language that can be left out; when it is named,
    the answer is "other". See langid32.training.inference.named_from_raw.
    """
    if hyper.get("oos_output", "single") != "neighbours" or out.size == 0:
        return decide(public_scores(out, hyper), derived_other(hyper))
    groups = len(hyper["oos_groups"])
    in_scope, close = out[:, :-groups], out[:, -groups:].max(1)
    derived = np.zeros(len(out)) if own_other(hyper) else 1.0 - np.maximum(in_scope.max(1), close)
    named = decide(np.column_stack([in_scope, close, derived]), in_scope.shape[1] + 1)
    return np.insert(named[:, :-2], int(hyper["other_index"]), named[:, -2] | named[:, -1], axis=1)


class LanguageIdentifier:
    """A loaded model: scores(texts) and detect(texts). Cut-offs stored in older files are ignored."""

    def __init__(self, path: str | Path, threads: int = 0):
        """threads: for .onnx files, processor threads of ONNX Runtime (0 = all)."""
        session = None
        if str(path).endswith(".onnx"):
            session, meta = _open_onnx(path, threads)
        else:
            tensors, metadata = read_safetensors(path)
            meta = json.loads(metadata["langid32"])
            if meta.get("format") != FORMAT:
                raise ValueError(f"{path}: not a {FORMAT} file")
        self.route = meta["route"]
        if self.route not in _ROUTES:
            raise ValueError(f"route {self.route!r} has no PyTorch-free runtime")
        self.classes = list(meta["classes"])
        self.hyper = meta["hyper"]
        self.clusters = list(self.hyper.get("clusters") or [])
        self.close_languages = [c for c in self.hyper.get("oos_groups") or [] if c != "other"]
        self.info = {k: v for k, v in meta.items()
                     if k not in ("hyper", "classes", "thresholds", "cluster_thresholds", "lean_cutoffs")}
        self.network = (_Onnx(session, self.hyper) if session is not None else
                        _ROUTES[self.route](expand(tensors, meta.get("quantized") or {}), self.hyper))

    def outputs(self, texts: list[str]) -> np.ndarray:
        """The network's own outputs as probabilities (before clusters and "other")."""
        if not texts:
            return np.zeros((0, 0), dtype=np.float32)
        return _sigmoid(np.stack([self.network.logits(text) for text in texts]))

    def scores_and_presence(self, texts: list[str]) -> tuple[np.ndarray, np.ndarray]:
        out, presence = split_clusters(self.outputs(texts), self.hyper)
        return public_scores(out, self.hyper), presence

    def scores(self, texts: list[str]) -> np.ndarray:
        """Presence scores, shape (texts, classes)."""
        return self.scores_and_presence(texts)[0]

    def detect(self, texts: list[str]) -> list[dict[str, float]]:
        """Detected languages and their scores, per text; a cluster present with none of its
        members detected is reported by its name (for example "nb|nn")."""
        out, presence = split_clusters(self.outputs(texts), self.hyper)
        result = []
        for row, named, present in zip(public_scores(out, self.hyper), named_languages(out, self.hyper), presence):
            found = {self.classes[i]: float(row[i]) for i in np.flatnonzero(named)}
            for k, cluster in enumerate(self.clusters):
                if present[k] >= CONFIDENCE and not any(self.classes[i] in found for i in cluster["public"]):
                    found[cluster["name"]] = float(present[k])
            result.append(found)
        return result

    def detect_close(self, texts: list[str]) -> list[dict[str, float]]:
        """Every language a text fits, close languages outside the 34 included under their own codes
        (`close_languages`, for example "bos_Latn"), per text.

        Each score is read on its own at 0.5, without the 0.2 lead: a sentence can be correct
        Croatian, Bosnian and Serbian at once. A model with a score of its own for "other" also gives it, when
        no close language is named.
        """
        if self.hyper.get("oos_output", "single") != "neighbours":
            raise ValueError("this model has no outputs for close languages")
        names = [c for i, c in enumerate(self.classes) if i != int(self.hyper["other_index"])] + list(self.hyper["oos_groups"])
        out, _ = split_clusters(self.outputs(texts), self.hyper)
        result = [{names[i]: float(row[i]) for i in np.flatnonzero(row >= CONFIDENCE)} for row in out]
        for found in result:
            if any(code in found for code in self.close_languages):
                found.pop("other", None)
        return result


def load(path: str | Path, threads: int = 0) -> LanguageIdentifier:
    return LanguageIdentifier(path, threads)
