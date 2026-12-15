"""Build, load and run the three model routes on raw text."""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import torch

from langid32.training import clusters as _clusters
from langid32.training.features import byte_ids, char_ngram_ids, embedding_bag_batch, sparse_rows, word_feature_ids
from langid32.training.models import BranchedByteTransformer, ByteTransformer, CharEmbeddingBag, SparseNgramLogReg, WordByteTransformer

WIDTH_STEP = 32
# Byte Transformer routes: B, B1 (plus a hashed word table) and B2 (wider and deeper).
BYTE_ROUTES = ("b", "b1", "b2")
# Scoring batches for route B: rows x padded width stays within this many bytes.
SCORE_BATCH_BYTES = 65536


def pick_device(requested: str | None = None) -> torch.device:
    """The requested device, else LANGID32_DEVICE, else CUDA, MPS or CPU, whichever is available."""
    if requested in (None, "", "auto"):
        requested = os.environ.get("LANGID32_DEVICE")
    if requested not in (None, "", "auto"):
        return torch.device(requested)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def build_model(route: str, hyper: dict, classes: int) -> torch.nn.Module:
    if route == "a1":
        return SparseNgramLogReg(buckets=int(hyper["ngram_buckets"]), classes=classes)
    if route == "a2":
        return CharEmbeddingBag(buckets=int(hyper["ngram_buckets"]),
                                dimension=int(hyper["embedding_dimension"]), classes=classes,
                                hidden=int(hyper.get("hidden_dimension") or 0),
                                dropout=float(hyper.get("dropout") or 0.1),
                                hidden_layers=int(hyper.get("hidden_layers") or 1),
                                pooling=str(hyper.get("pooling") or "mean"))
    if route == "b1":
        return WordByteTransformer(max_bytes=int(hyper["max_bytes"]), dimension=int(hyper["dimension"]),
                                   layers=int(hyper["layers"]), heads=int(hyper["heads"]),
                                   ff_dimension=int(hyper["feedforward_dimension"]),
                                   classes=classes, dropout=float(hyper["dropout"]),
                                   word_buckets=int(hyper["word_buckets"]),
                                   word_dimension=int(hyper["word_dimension"]),
                                   word_dropout=float(hyper.get("word_dropout", 0.0)))
    if route in BYTE_ROUTES and hyper.get("branch_taps"):
        return BranchedByteTransformer(max_bytes=int(hyper["max_bytes"]), dimension=int(hyper["dimension"]),
                                       layers=int(hyper["layers"]), heads=int(hyper["heads"]),
                                       ff_dimension=int(hyper["feedforward_dimension"]),
                                       classes=classes, dropout=float(hyper["dropout"]),
                                       branch_taps=tuple(hyper["branch_taps"]),
                                       branch_layers=int(hyper.get("branch_layers") or 1),
                                       lean_columns=tuple(lean_columns(hyper)))
    if route in BYTE_ROUTES:
        return ByteTransformer(max_bytes=int(hyper["max_bytes"]), dimension=int(hyper["dimension"]),
                               layers=int(hyper["layers"]), heads=int(hyper["heads"]),
                               ff_dimension=int(hyper["feedforward_dimension"]),
                               classes=classes, dropout=float(hyper["dropout"]))
    raise ValueError("Unknown route: " + route)


def lean_columns(hyper: dict) -> list[int]:
    """The model outputs that are cluster-member leans (internal columns, cluster order)."""
    return [column for cluster in hyper.get("clusters") or [] for column in cluster["internal"]]


def encode(texts: list[str], route: str, hyper: dict, device: torch.device):
    """Turn texts into the input tensors one route's forward() expects."""
    if route == "a1":
        buckets = int(hyper["ngram_buckets"])
        rows = [char_ngram_ids(text, buckets=buckets) for text in texts]
        return sparse_rows(rows, buckets).to_dense().to(device)
    if route == "a2":
        rows = [char_ngram_ids(text, buckets=int(hyper["ngram_buckets"])) for text in texts]
        return embedding_bag_batch(rows, device=device)
    max_bytes = int(hyper["max_bytes"])
    sequences = [byte_ids(text, max_bytes=max_bytes) for text in texts]
    # Round widths up to a multiple of 32 so the GPU sees few distinct shapes.
    width = min(max_bytes + 1, -(-max(map(len, sequences)) // WIDTH_STEP) * WIDTH_STEP)
    padded = [seq + [0] * (width - len(seq)) for seq in sequences]
    byte_tensor = torch.tensor(padded, dtype=torch.long, device=device)
    if route == "b1":
        buckets = int(hyper["word_buckets"])
        word_ids, word_offsets = embedding_bag_batch([word_feature_ids(t, buckets) for t in texts], device=device)
        return byte_tensor, word_ids, word_offsets
    return byte_tensor


def forward(model: torch.nn.Module, inputs) -> torch.Tensor:
    return model(*inputs) if isinstance(inputs, tuple) else model(inputs)


def output_count(hyper: dict, classes: int) -> int:
    """Number of model outputs for `classes` reported scores (see public_scores)."""
    mode = hyper.get("oos_output", "single")
    extra = len(hyper.get("clusters") or [])
    if mode == "single":
        return classes + extra
    return classes - 1 + len(hyper.get("oos_groups", [])) + extra


def public_scores(raw: np.ndarray, hyper: dict, gates: dict | None = None) -> np.ndarray:
    """Reported scores (34 languages plus "other") from the model's own outputs.

    single: the outputs are the reported scores. none: other = 1 - the highest in-scope score.
    groups: other = the highest out-of-scope group score; the group outputs are dropped.
    With clusters, a member's score is the cluster's presence x the member's lean (see clusters).
    """
    raw, _ = _clusters.split(raw, hyper, gates)
    mode = hyper.get("oos_output", "single")
    if mode == "single" or raw.size == 0:
        return raw
    other_index = int(hyper["other_index"])
    groups = len(hyper.get("oos_groups", []))
    in_scope = raw[:, :raw.shape[1] - groups] if groups else raw
    other = raw[:, -groups:].max(1) if groups else 1.0 - in_scope.max(1)
    return np.insert(in_scope, other_index, other, axis=1).astype(np.float32)


def predict_scores(model: torch.nn.Module, texts: list[str], route: str, hyper: dict,
                   device: torch.device, batch_size: int = 512, gates: dict | None = None) -> np.ndarray:
    """Independent per-language presence probabilities, shape (len(texts), classes)."""
    return public_scores(predict_outputs(model, texts, route, hyper, device, batch_size), hyper, gates)


@torch.no_grad()
def predict_outputs(model: torch.nn.Module, texts: list[str], route: str, hyper: dict,
                    device: torch.device, batch_size: int = 512) -> np.ndarray:
    """The model's own outputs as probabilities, before public_scores."""
    model.eval()
    if not texts:
        return np.zeros((0, 0), dtype=np.float32)
    # Score texts in length order to cut padding, then restore the input order.
    sizes = np.asarray([len(text.encode("utf-8")) for text in texts])
    order = np.argsort(sizes, kind="stable")
    max_bytes = int(hyper.get("max_bytes", 0)) if route in BYTE_ROUTES else 0
    chunks, start = [], 0
    while start < len(order):
        stop = min(len(order), start + batch_size)
        if max_bytes:
            # Sorted ascending, so the last row is the widest; shrink until within budget.
            while stop - start > 1 and (stop - start) * (min(sizes[order[stop - 1]], max_bytes) + 1) > SCORE_BATCH_BYTES:
                stop = start + max(1, (stop - start) // 2)
        batch = [texts[i] for i in order[start:stop]]
        logits = forward(model, encode(batch, route, hyper, device))
        chunks.append(torch.sigmoid(logits).float().cpu().numpy())
        start = stop
    scores = np.empty((len(texts), chunks[0].shape[1]), dtype=np.float32)
    scores[order] = np.concatenate(chunks)
    release_cache(device)
    return scores


def release_cache(device: torch.device) -> None:
    """Hand cached accelerator memory back to the system (it grows with batch shapes)."""
    if device.type == "mps":
        torch.mps.empty_cache()
    elif device.type == "cuda":
        torch.cuda.empty_cache()


class LanguageIdentifier:
    """A trained checkpoint with its classes and frozen per-language thresholds."""

    def __init__(self, path: str | Path, device: str | None = None):
        checkpoint = torch.load(Path(path), map_location="cpu", weights_only=False)
        self.route = checkpoint["route"]
        self.classes = list(checkpoint["classes"])
        self.hyper = dict(checkpoint["hyper"])
        self.thresholds = np.asarray(checkpoint["thresholds"], dtype=np.float32)
        self.device = pick_device(device)
        self.model = build_model(self.route, self.hyper, output_count(self.hyper, len(self.classes)))
        self.model.load_state_dict(checkpoint["model_state"])
        self.model.to(self.device)
        self.epoch = checkpoint.get("epoch")
        tuned = checkpoint.get("cluster_thresholds") or []
        self.cluster_thresholds = np.asarray(
            tuned if len(tuned) == len(self.clusters) else
            [float(self.hyper.get("cluster_threshold", 0.5))] * len(self.clusters), dtype=np.float32)
        # Lean cut-offs (see clusters.lean_cutoffs); their members' thresholds are the cut-offs.
        self.gates = {"cluster_thresholds": self.cluster_thresholds.tolist(),
                      "lean_cutoffs": dict(checkpoint.get("lean_cutoffs") or {})}

    @property
    def clusters(self) -> list[dict]:
        return list(self.hyper.get("clusters") or [])

    def scores(self, texts: list[str], batch_size: int = 512) -> np.ndarray:
        return predict_scores(self.model, texts, self.route, self.hyper, self.device, batch_size, self.gates)

    def scores_and_presence(self, texts: list[str], batch_size: int = 512) -> tuple[np.ndarray, np.ndarray]:
        """Reported scores and, per cluster, its presence probability (shape texts x clusters)."""
        raw = predict_outputs(self.model, texts, self.route, self.hyper, self.device, batch_size)
        return public_scores(raw, self.hyper, self.gates), _clusters.split(raw, self.hyper)[1]

    def detect(self, texts: list[str]) -> list[dict[str, float]]:
        """Detected languages with their scores, for each text.

        A cluster that is present while none of its in-scope members is detected is reported
        by its name (e.g. "nb|nn"): one of these, which one unknown.
        """
        scores, presence = self.scores_and_presence(texts)
        result = []
        for row, present in zip(scores, presence):
            found = {self.classes[i]: float(row[i]) for i in np.flatnonzero(row >= self.thresholds)}
            for k, cluster in enumerate(self.clusters):
                if present[k] >= self.cluster_thresholds[k] and not any(self.classes[i] in found for i in cluster["public"]):
                    found[cluster["name"]] = float(present[k])
            result.append(found)
        return result
