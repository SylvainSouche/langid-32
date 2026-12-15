"""Per-language progress during training, and per-language shares of the next epoch.

A monitor slice is carved out of the training split (never validation, which sets thresholds
and the stop rule; never test): `monitor_rows` clean single-language rows per in-scope language,
plus as many rows of each out-of-scope language trained every epoch (bos_Latn, srp_Latn), so a
cluster member's F1 counts the neighbours it must not claim. Fixed mixed texts are built from
the same rows. After each epoch every language gets an F1 and a loss on that slice.

With adaptive sampling on, those set each language's share of the next epoch's single-language
rows (mixed texts are left as they are):

    raw     = sqrt(error / median error)          error = 1 - monitor F1
    raw    *= saturation_factor                    if error < median and the monitor loss fell
                                                   by less than `saturation_progress` (relative)
    weight  = smoothing * previous + (1 - smoothing) * raw
    weight  = clip(scale * weight, floor, cap)     scale chosen so the epoch keeps its row count

A language is never dropped (floor > 0): left out, it would be forgotten as the shared weights
move. A weight above 1 repeats rows (there is no reserve of new sentences). Rows of an
out-of-scope language in a cluster follow the weight of that cluster's in-scope member.
"""
from __future__ import annotations

import hashlib
import random

import numpy as np

from langid32.training import clusters as clustering

FLOOR, CAP, SMOOTHING = 0.3, 2.0, 0.5
SATURATION_FACTOR, SATURATION_PROGRESS = 0.7, 0.01


def _rank(row_id: str, seed: int) -> int:
    return int.from_bytes(hashlib.blake2b(f"{seed}\0{row_id}".encode(), digest_size=8).digest(), "big")


def monitor_indices(labels: np.ndarray, ids: list[str], sources: list[str], classes: list[str],
                    other_col: int, per_language: int, always_codes: tuple[str, ...], seed: int,
                    augmented: tuple[str, ...]) -> np.ndarray:
    """Rows of the monitor slice: the per_language lowest-ranked clean rows of each language."""
    codes = clustering.row_oos_codes(ids)
    groups: dict[str, list[int]] = {}
    clean = ((labels == 1).sum(1) == 1) & ~(labels < 0).any(1)
    for i in np.flatnonzero(clean):
        if sources[i] in augmented:
            continue
        column = int(labels[i].argmax())
        if column != other_col:
            groups.setdefault(classes[column], []).append(i)
        elif codes[i] in always_codes:
            groups.setdefault(codes[i], []).append(i)
    chosen = []
    for _, rows in sorted(groups.items()):
        rows.sort(key=lambda i: _rank(ids[i], seed))
        chosen.extend(rows[:per_language])
    return np.array(sorted(chosen), dtype=np.int64)


def owners(labels: np.ndarray, ids: list[str], classes: list[str], other_col: int,
           clusters: list[dict]) -> np.ndarray:
    """The language column each row's weight follows; -1 for rows kept as they are."""
    member_of = {code: cluster["public"][0] for cluster in clusters for code in cluster.get("oos", [])}
    codes = clustering.row_oos_codes(ids)
    out = np.full(len(labels), -1, dtype=np.int64)
    single = (labels == 1).sum(1) == 1
    for i in np.flatnonzero(single):
        column = int(labels[i].argmax())
        if column != other_col:
            out[i] = column
        elif codes[i] in member_of:
            out[i] = member_of[codes[i]]
    return out


def per_language(scores: np.ndarray, labels: np.ndarray, thresholds: np.ndarray,
                 columns: list[int]) -> tuple[dict[int, float], dict[int, float]]:
    """F1 and mean binary cross-entropy of each column on rows where it is known."""
    f1, loss = {}, {}
    clipped = np.clip(scores, 1e-7, 1 - 1e-7)
    for c in columns:
        known = labels[:, c] >= 0
        truth = labels[known, c] == 1
        predicted = scores[known, c] >= thresholds[c]
        tp = int((truth & predicted).sum())
        denominator = 2 * tp + int((~truth & predicted).sum()) + int((truth & ~predicted).sum())
        f1[c] = 2 * tp / denominator if denominator else 1.0
        p = clipped[known, c]
        loss[c] = float(-(truth * np.log(p) + (~truth) * np.log(1 - p)).mean()) if known.any() else 0.0
    return f1, loss


def next_weights(f1: dict[int, float], loss: dict[int, float], previous_loss: dict[int, float] | None,
                 previous: dict[int, float], counts: dict[int, int], floor: float = FLOOR,
                 cap: float = CAP, smoothing: float = SMOOTHING) -> tuple[dict[int, float], list[int]]:
    """Weights for the next epoch (see the module docstring) and the columns judged saturated."""
    columns = sorted(f1)
    errors = {c: max(1.0 - f1[c], 1e-6) for c in columns}
    median = float(np.median(list(errors.values())))
    saturated = []
    raw = {}
    for c in columns:
        raw[c] = (errors[c] / median) ** 0.5
        if previous_loss and c in previous_loss and previous_loss[c] > 0:
            progress = (previous_loss[c] - loss[c]) / previous_loss[c]
            if errors[c] < median and progress < SATURATION_PROGRESS:
                raw[c] *= SATURATION_FACTOR
                saturated.append(c)
    blended = {c: smoothing * previous.get(c, 1.0) + (1 - smoothing) * raw[c] for c in columns}
    budget = sum(counts.get(c, 0) for c in columns)
    if budget == 0:
        return {c: 1.0 for c in columns}, saturated

    def total(scale):
        return sum(min(cap, max(floor, scale * blended[c])) * counts.get(c, 0) for c in columns)

    low, high = 1e-3, 1e3
    for _ in range(60):                       # bisection: the epoch keeps its row count
        middle = (low * high) ** 0.5
        low, high = (middle, high) if total(middle) < budget else (low, middle)
    scale = (low * high) ** 0.5
    return {c: min(cap, max(floor, scale * blended[c])) for c in columns}, saturated


def resample(owner: np.ndarray, weights: dict[int, float], rng: random.Random) -> np.ndarray:
    """Row indices of the next epoch: each language's rows scaled by its weight."""
    keep = [np.flatnonzero(owner < 0)]
    for c, weight in sorted(weights.items()):
        rows = np.flatnonzero(owner == c)
        if not len(rows):
            continue
        target = int(round(weight * len(rows)))
        order = [int(i) for i in rows]
        rng.shuffle(order)
        if target <= len(order):
            keep.append(np.array(order[:target], dtype=np.int64))
        else:                                 # above 1: every row once, then repeats
            extra = [order[rng.randrange(len(order))] for _ in range(target - len(order))]
            keep.append(np.array(order + extra, dtype=np.int64))
    return np.sort(np.concatenate(keep))
