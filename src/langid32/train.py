"""Train one of the three model routes on the prepared multi-label dataset.

Policy (docs/evaluation-policy.md): training mixes are regenerated every epoch, the
per-language thresholds are re-tuned on validation after every epoch, and training stops
when validation macro-F1 at those thresholds stops improving.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import torch
from torch.nn import functional as F

from . import adaptive
from . import clusters as clustering
from .evaluation import macro_f1, report, tune_thresholds
from .inference import build_model, encode, forward, pick_device, predict_outputs, public_scores, release_cache
from .mixing import is_mixable, make_mixtures, per_anchor_counts
from .models import parameter_count
from .settings import load_config
from .training_data import AUGMENTED_SOURCES

OTHER = "other"

HYPER_KEYS = ("max_bytes", "ngram_buckets", "embedding_dimension", "dimension", "layers",
              "heads", "feedforward_dimension", "dropout", "word_buckets", "word_dimension", "word_dropout",
              "hidden_dimension", "hidden_layers", "pooling", "branch_taps", "branch_layers")
# Settings that may differ between a checkpoint and a run fine-tuned from it.
FINE_TUNE_FREE_KEYS = ("clusters", "cluster_threshold", "cluster_leans", "branch_taps", "branch_layers")


@dataclass
class Rows:
    """Texts with a compact (rows x languages) int8 target matrix and per-row metadata."""
    texts: list[str]
    labels: np.ndarray
    ids: list[str]
    sources: list[str]

    def __len__(self) -> int:
        return len(self.texts)

    @property
    def lengths(self) -> np.ndarray:
        return np.fromiter((len(text) for text in self.texts), dtype=np.int64, count=len(self.texts))

    @property
    def language_counts(self) -> np.ndarray:
        """Languages present per row (ignored cells, -1, do not count)."""
        return (self.labels == 1).sum(1)

    def take(self, index) -> "Rows":
        index = np.asarray(index, dtype=np.int64)
        return Rows([self.texts[i] for i in index], self.labels[index],
                    [self.ids[i] for i in index], [self.sources[i] for i in index])

    @staticmethod
    def concat(*parts: "Rows") -> "Rows":
        return Rows([t for p in parts for t in p.texts], np.concatenate([p.labels for p in parts]),
                    [i for p in parts for i in p.ids], [s for p in parts for s in p.sources])

    @staticmethod
    def from_dicts(rows: list[dict], width: int) -> "Rows":
        labels = np.asarray([row["labels"] for row in rows], dtype=np.int8).reshape(len(rows), width)
        return Rows([row["text"] for row in rows], labels, [str(row["id"]) for row in rows],
                    [row.get("source") or "" for row in rows])


def load_prepared(directory: Path):
    """Return (manifest, classes, {split: Rows}) for the five prepared Parquets."""
    manifest_path = directory / "dataset-manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Missing dataset-manifest.json; language-vector order must be explicit")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    classes = list(manifest.get("language_order", []))
    if not classes or len(classes) != len(set(classes)):
        raise ValueError("Dataset manifest has an invalid language order")
    parts: dict[str, list[Rows]] = {"train": [], "validation": [], "test": []}
    for name in ["monolingual.parquet"] + [f"multilingual_{k}.parquet" for k in (2, 3, 4, 5)]:
        path = directory / name
        if not path.is_file():
            raise ValueError("Missing prepared training Parquet: " + str(path))
        names = pq.ParquetFile(path).schema_arrow.names
        columns = ["id", "text", "split", "labels", "language_count"] + (["source"] if "source" in names else [])
        table = pq.read_table(path, columns=columns)
        flat = np.asarray(table.column("labels").combine_chunks().flatten(), dtype=np.int8)
        if flat.size != table.num_rows * len(classes):
            raise ValueError("Every row must have a binary target for all configured languages")
        labels = flat.reshape(table.num_rows, len(classes))
        if not np.isin(labels, (-1, 0, 1)).all():
            raise ValueError("Targets must be 1 (present), 0 (absent) or -1 (ignored) for every language")
        if not ((labels == 1).sum(1) == np.asarray(table.column("language_count"))).all():
            raise ValueError("Target vector cardinality does not match language_count")
        splits = np.asarray(table.column("split").to_pylist())
        texts = table.column("text").to_pylist()
        ids = [str(i) for i in table.column("id").to_pylist()]
        sources = (table.column("source").to_pylist() if "source" in columns else [""] * table.num_rows)
        del table
        for split in parts:
            index = np.flatnonzero(splits == split)
            parts[split].append(Rows([texts[i] for i in index], labels[index],
                                     [ids[i] for i in index], [sources[i] or "" for i in index]))
    return manifest, classes, {split: Rows.concat(*rows) for split, rows in parts.items()}


def _option(args, name, default):
    value = getattr(args, name, None)
    return default if value is None else value


def limit_per_language(rows: Rows, cap: int, fraction: float, seed: int) -> Rows:
    """Deterministic per-language subsample of single-language rows (debug, learning curves)."""
    if cap <= 0 and fraction >= 1.0:
        return rows
    # Rows with no language present (name-only fragments) form their own group, -1.
    language = np.where((rows.labels == 1).any(1), rows.labels.argmax(1), -1)
    rng = random.Random(seed)
    kept = []
    for j in sorted(set(language.tolist())):
        values = np.flatnonzero(language == j).tolist()
        rng.shuffle(values)
        keep = len(values)
        if fraction < 1.0:
            keep = max(1, round(keep * fraction))
        if cap > 0:
            keep = min(keep, cap)
        kept.extend(values[:keep])
    return rows.take(sorted(kept))


def _empty(width: int) -> Rows:
    return Rows([], np.zeros((0, width), dtype=np.int8), [], [])


def crop_text(text: str, min_chars: int, max_chars: int, rng: random.Random) -> str:
    """An excerpt of min_chars..max_chars characters of ``text`` (shorter than the text).

    In text with spaces the excerpt starts at a word and is cut back to the last whole word
    (never below min_chars), or on to the end of the word if that still fits; otherwise
    (Chinese, Japanese) it is cut at characters.
    """
    length = rng.randint(min_chars, min(max_chars, len(text) - 1))
    if " " in text:
        starts = [0] + [k + 1 for k, c in enumerate(text) if c == " " and k + 1 + min_chars <= len(text)]
        start = rng.choice(starts)
        end = start + length
        if end < len(text) and text[end] != " ":   # mid-word: back to the last whole word,
            back = text.rfind(" ", start, end)     # or on to the end of this one if that fits
            forward = text.find(" ", end)
            forward = len(text) if forward < 0 else forward
            if back - start >= min_chars:
                end = back
            elif forward - start <= max_chars:
                end = forward
        return text[start:end].strip()
    start = rng.randint(0, len(text) - length)
    return text[start:start + length].strip()


def _croppable(rows: Rows) -> np.ndarray:
    single = (rows.labels == 1).sum(1) == 1
    plain = np.array([s not in AUGMENTED_SOURCES for s in rows.sources], dtype=bool)
    return single & plain if len(rows) else np.zeros(0, bool)


def short_crops(rows: Rows, share: float, min_chars: int, max_chars: int, rng: random.Random) -> Rows:
    """Short excerpts of single-language training rows, drawn afresh every epoch.

    ``share`` x len(rows) excerpts of min_chars..max_chars characters keep their row's labels
    (see crop_text). Name-only and other augmented rows are not cropped.
    """
    if share <= 0:
        return _empty(rows.labels.shape[1])
    ok = _croppable(rows)
    eligible = [i for i in np.flatnonzero(ok).tolist() if len(rows.texts[i]) > min_chars]
    if not eligible:
        return _empty(rows.labels.shape[1])
    chosen = [eligible[rng.randrange(len(eligible))] for _ in range(round(share * len(rows)))]
    texts = [crop_text(rows.texts[i], min_chars, max_chars, rng) for i in chosen]
    ids = [f"crop:{rows.ids[i]}" for i in chosen]
    return Rows(texts, rows.labels[chosen], ids, ["short_crop"] * len(chosen))


def balance_source_lengths(rows: Rows, bands: list[tuple[int, int, float]], rng: random.Random,
                           classes: list[str]) -> tuple[Rows, dict]:
    """Shorten part of each source's long rows so that no source is long text only.

    Rows are grouped by (language, source); for each band (min_chars, max_chars, share), a
    group with fewer than ``share`` of its rows in that length band gets enough of its longer
    rows replaced by an excerpt in the band (see crop_text) to reach the share. Rows are
    replaced, not added, so a source keeps its weight; the choice is drawn afresh every epoch,
    so every full row is still seen in most epochs. Augmented and multi-label rows are left as
    they are. Returns the rows and, per "language/source", how many rows each band received.
    """
    if not bands or not len(rows):
        return rows, {}
    texts = list(rows.texts)
    ids = list(rows.ids)
    sources = list(rows.sources)
    lengths = np.array([len(t) for t in texts])
    ok = _croppable(rows)
    language = rows.labels.argmax(1)
    groups: dict[tuple[int, str], list[int]] = {}
    for i in np.flatnonzero(ok).tolist():
        groups.setdefault((int(language[i]), sources[i]), []).append(i)
    top = max(high for _, high, _ in bands)
    report = {}
    for (lang, source), members in sorted(groups.items()):
        taken: set[int] = set()
        added = []
        for low, high, share in bands:
            inside = sum(1 for i in members if low <= lengths[i] <= high)
            need = math.ceil(share * len(members)) - inside
            if need <= 0:
                added.append(0)
                continue
            # Cut from rows beyond every band first, so one band never drains another.
            beyond = [i for i in members if lengths[i] > top and i not in taken]
            pick = rng.sample(beyond, min(need, len(beyond)))
            if len(pick) < need:
                rest = [i for i in members if high < lengths[i] <= top and i not in taken]
                pick += rng.sample(rest, min(need - len(pick), len(rest)))
            for i in pick:
                texts[i] = crop_text(rows.texts[i], low, high, rng)
                ids[i] = f"balance:{rows.ids[i]}"
                sources[i] = f"{source}+shortened"
                taken.add(i)
            added.append(len(pick))
        if any(added):
            report[f"{classes[lang]}/{source}"] = added
    return Rows(texts, rows.labels, ids, sources), report


def length_bucketed_batches(texts: list[str], batch_size: int, rng: random.Random,
                            chunk_batches: int = 50, max_batch_bytes: int = 0,
                            max_bytes: int = 0) -> list[list[int]]:
    """Index batches of similar-length texts, to cut padding.

    Indices are shuffled, cut into chunks of ``chunk_batches`` batches, sorted by UTF-8
    length inside each chunk, batched, and the batches are shuffled again. With
    ``max_batch_bytes``, a batch also stops growing once rows x longest row (in bytes,
    capped at ``max_bytes``) would exceed it, so batches of long texts are smaller.
    """
    order = list(range(len(texts)))
    rng.shuffle(order)
    batches = []
    chunk = batch_size * chunk_batches
    for start in range(0, len(order), chunk):
        sized = sorted(((len(texts[i].encode("utf-8")), i) for i in order[start:start + chunk]))
        batch: list[int] = []
        for size, i in sized:
            width = min(size, max_bytes) + 1 if max_bytes else size + 1
            if batch and (len(batch) >= batch_size
                          or (max_batch_bytes and (len(batch) + 1) * width > max_batch_bytes)):
                batches.append(batch)
                batch = []
            batch.append(i)
        if batch:
            batches.append(batch)
    rng.shuffle(batches)
    return batches


OUTPUT_MODES = ("single", "none", "groups")
ID_PREFIXES = ("crop:", "balance:")


def out_of_scope_groups(config_path: str | Path, groups_cfg: dict) -> dict[str, str]:
    """Map each out-of-scope language code (e.g. bos_Latn) to its output group."""
    import tomllib
    languages = tomllib.loads(Path(config_path).read_text(encoding="utf-8"))["languages"]
    near_map, script_map = groups_cfg.get("near", {}), groups_cfg.get("script", {})
    result = {}
    for code, spec in languages.items():
        near = spec.get("near") or []
        if spec.get("group") == "neighbour" and near:
            if near[0] not in near_map:
                raise ValueError(f"no out-of-scope group for neighbours of {near[0]!r} ({code})")
            result[code] = near_map[near[0]]
        else:
            result[code] = script_map.get(code.rsplit("_", 1)[-1], "distant-other-script")
    return result


def row_groups(rows: "Rows", other_col: int, code_groups: dict[str, str], group_names: list[str],
               id_groups: dict[str, int]) -> np.ndarray:
    """Group index per row: >= 0 for an out-of-scope row whose language is known, -1 for rows
    that are not out of scope, -2 for out-of-scope rows of unknown language (mixes)."""
    out = np.full(len(rows), -1, dtype=np.int64)
    for i in np.flatnonzero(rows.labels[:, other_col] == 1):
        row_id = rows.ids[i]
        for prefix in ID_PREFIXES:
            while row_id.startswith(prefix):
                row_id = row_id[len(prefix):]
        out[i] = id_groups.get(row_id, -2)
    return out


def internal_targets(labels: np.ndarray, groups: np.ndarray, mode: str, other_col: int,
                     group_count: int) -> np.ndarray:
    """Training targets for the model's own outputs, from the 35-column public labels."""
    if mode == "single":
        return labels
    in_scope = np.delete(labels, other_col, axis=1)
    if mode == "none":
        return in_scope
    extra = np.zeros((len(labels), group_count), dtype=labels.dtype)
    known = groups >= 0
    extra[np.flatnonzero(known), groups[known]] = 1
    extra[groups == -2] = -1             # out of scope, language unknown: groups not trained
    extra[labels[:, other_col] < 0] = -1
    return np.concatenate([in_scope, extra], axis=1)


def tune_validation(raw: np.ndarray, hyper: dict, labels: np.ndarray, sources: list[str],
                    presence_labels: np.ndarray, target_fpr: float, bounds: tuple[float, float],
                    allowance: float) -> tuple[np.ndarray, np.ndarray, list, dict]:
    """Reported scores, thresholds, cluster cut-offs and lean cut-offs from validation outputs.

    Cluster presence cut-offs follow the languages' false-positive rule. With an allowance, an
    in-scope member of a cluster with out-of-scope members (hr in hr|bos_Latn|srp_Latn) is
    reported when the cluster is present and its lean passes a cut-off that calls at most
    `allowance` of the out-of-scope members' texts that member; its threshold is that cut-off.
    """
    clusters = hyper.get("clusters") or []
    if not clusters:
        scores = public_scores(raw, hyper)
        return scores, tune_thresholds(scores, labels, target_fpr, *bounds), [], {}
    cluster_thresholds = tune_thresholds(clustering.split(raw, hyper)[1], presence_labels,
                                         target_fpr, *bounds).tolist()
    cuts = clustering.lean_cutoffs(raw, hyper, sources, cluster_thresholds, allowance)
    scores = public_scores(raw, hyper, {"cluster_thresholds": cluster_thresholds, "lean_cutoffs": cuts})
    thresholds = tune_thresholds(scores, labels, target_fpr, *bounds)
    for column, cut in cuts.items():
        thresholds[int(column)] = cut
    return scores, thresholds, cluster_thresholds, cuts


def masked_bce(logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    """Binary cross-entropy over known cells only; -1 marks a language left untrained for a row."""
    known = target >= 0
    loss = F.binary_cross_entropy_with_logits(logits, target.clamp(min=0), reduction="none")
    return (loss * known).sum() / known.sum().clamp(min=1)


def make_scheduler(optimizer, schedule: str, warmup_steps: int, total_steps: int):
    if schedule == "plateau":
        return torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", factor=0.5, patience=1)
    if schedule == "warmup_cosine":
        def factor(step):
            if step < warmup_steps:
                return (step + 1) / max(1, warmup_steps)
            progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
            return 0.5 * (1.0 + math.cos(math.pi * min(1.0, progress)))
        return torch.optim.lr_scheduler.LambdaLR(optimizer, factor)
    return None


def train(args):
    seed = int(args.seed)
    random.seed(seed)
    torch.manual_seed(seed)
    device = pick_device(args.device)
    max_epochs = int(_option(args, "max_epochs", _option(args, "epochs", 1)))
    patience = int(_option(args, "patience", 3))
    min_delta = float(_option(args, "min_delta", 0.001))
    fresh = bool(_option(args, "fresh_mixing", True))
    mix_share = float(_option(args, "mix_share", 0.30))
    crop_share = float(_option(args, "short_crop_share", 0.0))
    crop_bounds = (int(_option(args, "short_crop_min_characters", 10)),
                   int(_option(args, "short_crop_max_characters", 60)))
    length_bands = [(int(lo), int(hi), float(share))
                    for lo, hi, share in (_option(args, "length_balance_bands", None) or [])]
    schedule = str(_option(args, "schedule", "constant"))
    warmup_steps = int(_option(args, "warmup_steps", 0))
    target_fpr = float(_option(args, "target_fpr", 0.001))
    threshold_bounds = (float(_option(args, "threshold_min", 0.05)), float(_option(args, "threshold_max", 0.95)))
    default_threshold = float(_option(args, "threshold", 0.5))
    hyper = {key: getattr(args, key) for key in HYPER_KEYS if getattr(args, key, None) is not None}

    data_dir = Path(args.data)
    manifest, classes, splits = load_prepared(data_dir)
    builder = manifest.get("builder", {})
    bounds = (int(builder.get("minimum_sentence_characters", 20)),
              int(builder.get("maximum_sentence_characters", 180)),
              int(builder.get("maximum_sentence_utf8_bytes", 80)))
    shares = {int(k): float(v) for k, v in
              builder.get("language_count_shares", {"2": .5, "3": .3, "4": .15, "5": .05}).items()}

    train_all = splits["train"]
    train_mono = limit_per_language(
        train_all.take(np.flatnonzero(train_all.language_counts <= 1)),
        int(_option(args, "max_train_per_language", 0)), float(_option(args, "train_fraction", 1.0)), seed)
    # "Monolingual" here means at most one language: name-only rows (none present) train too.
    fixed_train_mixes = train_all.take(np.flatnonzero(train_all.language_counts > 1))
    del train_all
    valid = splits.pop("validation")
    splits.clear()
    # Monitor slice (see adaptive.py): carved out of the training rows, never trained on.
    monitor_per_language = int(_option(args, "monitor_rows_per_language", 0) or 0)
    adaptive_sampling = bool(_option(args, "adaptive_sampling", False))
    if adaptive_sampling and monitor_per_language <= 0:
        raise ValueError("--adaptive-sampling needs --monitor-rows-per-language > 0")
    monitor = None
    if monitor_per_language > 0:
        always_codes = tuple(_option(args, "other_always", None) or [])
        picked = adaptive.monitor_indices(train_mono.labels, train_mono.ids, train_mono.sources, classes,
                                          classes.index(OTHER) if OTHER in classes else -1,
                                          monitor_per_language, always_codes, seed, AUGMENTED_SOURCES)
        monitor = train_mono.take(picked)
        train_mono = train_mono.take(np.setdiff1d(np.arange(len(train_mono)), picked))
        print(json.dumps({"monitor_rows": len(monitor)}), flush=True)
    if not len(train_mono) or not len(valid):
        raise ValueError("train and validation splits must both be non-empty")
    pools: dict[str, list[dict]] = {language: [] for language in classes}
    for text, row_id, row_labels, source in zip(train_mono.texts, train_mono.ids, train_mono.labels,
                                                train_mono.sources):
        # Only clean single-language rows are mixed: no ignored cells, no augmented copies.
        if ((row_labels == 1).sum() == 1 and not (row_labels < 0).any()
                and source not in AUGMENTED_SOURCES and is_mixable(text, *bounds)):
            pools[classes[int(row_labels.argmax())]].append({"text": text, "id": row_id})
    # Out-of-scope rows: at most other_rows_per_epoch of them per epoch, drawn afresh each time,
    # so a large "other" set keeps its share of the epoch while every row is still used.
    other_cap = int(_option(args, "other_rows_per_epoch", 0))
    is_other = (train_mono.labels[:, classes.index(OTHER)] == 1) if OTHER in classes else np.zeros(len(train_mono), bool)
    # Languages listed in other_always (e.g. bos_Latn) train every epoch, outside the cap.
    always = tuple(f"oos:{code}:" for code in (_option(args, "other_always", None) or []))
    is_always = (np.array([row_id.startswith(always) for row_id in train_mono.ids], dtype=bool)
                 if always else np.zeros(len(train_mono), bool)) & is_other
    all_other_rows = train_mono.take(np.flatnonzero(is_other))
    other_rows = train_mono.take(np.flatnonzero(is_other & ~is_always))
    base_rows = train_mono.take(np.flatnonzero(~is_other | is_always))
    if always:
        print(f"out-of-scope rows trained every epoch ({', '.join(c[4:-1] for c in always)}): "
              f"{int(is_always.sum())}", flush=True)
    other_per_epoch = min(len(other_rows), other_cap) if other_cap > 0 else len(other_rows)
    mono_per_epoch = len(base_rows) + other_per_epoch
    mixes_per_epoch = round(mono_per_epoch * mix_share / (1.0 - mix_share)) if mix_share > 0 else 0
    counts = per_anchor_counts(max(1, round(mixes_per_epoch / len(classes))), shares) if mixes_per_epoch else {}

    if monitor is not None:
        # Fixed mixed texts from the monitor's own rows (bs/sr as "other", as in training), so
        # in-mix detection is followed too.
        monitor_pools = {language: [] for language in classes}
        for text, row_id, row_labels in zip(monitor.texts, monitor.ids, monitor.labels):
            if is_mixable(text, *bounds):
                monitor_pools[classes[int(row_labels.argmax())]].append({"text": text, "id": row_id})
        if all(monitor_pools.values()):
            monitor_mixes = Rows.from_dicts(
                make_mixtures(monitor_pools, classes, per_anchor_counts(20, shares), random.Random(seed + 77),
                              split="train", seed_tag=f"{seed}:monitor"), len(classes))
            monitor = Rows.concat(monitor, monitor_mixes)
    valid_texts, valid_labels, valid_lengths, valid_sources = valid.texts, valid.labels, valid.lengths, valid.sources
    # How "other" is represented (see config training.out_of_scope.output).
    mode = str(_option(args, "out_of_scope_output", "single") or "single")
    if mode not in OUTPUT_MODES:
        raise ValueError(f"out_of_scope_output must be one of {OUTPUT_MODES}, not {mode!r}")
    if mode != "single" and OTHER not in classes:
        raise ValueError("out_of_scope_output none/groups needs an 'other' column in the prepared data")
    other_col = classes.index(OTHER) if OTHER in classes else -1
    group_names: list[str] = []
    id_groups: dict[str, int] = {}
    code_groups: dict[str, str] = {}
    if mode == "groups":
        code_groups = out_of_scope_groups(_option(args, "out_of_scope_config", "config/out-of-scope.toml"),
                                          _option(args, "out_of_scope_groups", {}) or {})
        group_names = sorted(set(code_groups.values()))
        for row_id, source in zip(all_other_rows.ids, all_other_rows.sources):
            code = source.split(":", 1)[1].split("+", 1)[0] if ":" in source else ""
            if code in code_groups:
                id_groups[row_id] = group_names.index(code_groups[code])
    if mode != "single":
        hyper.update({"oos_output": mode, "other_index": other_col, "oos_groups": group_names})
    # Clusters of close languages (see clusters.py): one presence output each, members lean.
    clusters = clustering.resolve(list(_option(args, "clusters", None) or []), classes, mode, other_col)
    if clusters:
        hyper.update({"clusters": clusters, "cluster_threshold": 0.5})
        print(json.dumps({"clusters": [c["name"] for c in clusters]}), flush=True)
    # Stage 1 of two-stage training: clusters learnt as wholes, member leans left untrained.
    cluster_leans = bool(_option(args, "cluster_leans", True))
    if not cluster_leans:
        if not clusters:
            raise ValueError("--no-cluster-leans needs --clusters")
        hyper["cluster_leans"] = False
    if hyper.get("branch_taps") and (args.route not in ("b", "b2") or not clusters):
        raise ValueError("--branch-taps needs route b or b2 and --clusters")
    # Stage 2: a frozen trunk, only the cluster branch trains, on texts with a known lean.
    freeze_trunk = bool(_option(args, "freeze_trunk", False))
    if freeze_trunk and not (hyper.get("branch_taps") and _option(args, "init_from", None)):
        raise ValueError("--freeze-trunk needs --branch-taps and --init-from")
    lean_cols = [c for cluster in clusters for c in cluster["internal"]]
    lean_allowance = float(_option(args, "lean_allowance", 0.05))
    valid_presence = clustering.presence_labels(valid_labels, valid_sources, clusters, other_col)
    outputs = len(classes) - (mode != "single") + len(group_names) + len(clusters)
    model = build_model(args.route, hyper, outputs).to(device)
    init_from = _option(args, "init_from", None)
    if init_from:
        # Fine-tune: start from a trained checkpoint of the same route, classes and size.
        start = torch.load(Path(init_from), map_location="cpu", weights_only=False)
        if start["route"] != args.route or list(start["classes"]) != list(classes):
            raise ValueError("--init-from: checkpoint route or classes differ from this run")
        size_keys = [k for k in hyper if k not in FINE_TUNE_FREE_KEYS]
        if any(start["hyper"].get(k) != hyper[k] for k in size_keys):
            raise ValueError(f"--init-from: model settings differ: {start['hyper']} vs {hyper}")
        state = start["model_state"]
        if start["hyper"].get("clusters") != hyper.get("clusters"):
            if start["hyper"].get("clusters"):
                raise ValueError("--init-from: the checkpoint has other clusters")
            state = clustering.grow_state(state, model.state_dict(), clusters)
        if hyper.get("branch_taps") and not start["hyper"].get("branch_taps"):
            # A new cluster branch starts from scratch; everything else comes from the checkpoint.
            missing, unexpected = model.load_state_dict(state, strict=False)
            if unexpected or any(not key.startswith("branch.") for key in missing):
                raise ValueError(f"--init-from: unexpected {unexpected}, missing {missing}")
        else:
            model.load_state_dict(state)
        print(f"fine-tuning from {init_from} (epoch {start.get('epoch')})", flush=True)
    if freeze_trunk:
        for name, parameter in model.named_parameters():
            parameter.requires_grad = name.startswith("branch.")
    # Distillation: a trained teacher's output probabilities are blended into the known cells of
    # the training targets, target = (1 - w) * label + w * teacher. Cells left untrained (-1) stay
    # untrained. The teacher must have the same classes and clusters; a teacher with an "other"
    # output (out_of_scope_output single) teaching a student without one (none) loses that column.
    teacher_path = _option(args, "teacher", None)
    distill_weight = float(_option(args, "distill_weight", 0.5))
    teacher = teacher_columns = None
    teacher_cache: dict[str, np.ndarray] = {}
    if teacher_path:
        if not 0.0 < distill_weight <= 1.0:
            raise ValueError("--distill-weight must be in (0, 1]")
        if freeze_trunk:
            raise ValueError("--teacher cannot be combined with --freeze-trunk")
        tcheck = torch.load(Path(teacher_path), map_location="cpu", weights_only=False)
        if list(tcheck["classes"]) != list(classes):
            raise ValueError("--teacher: classes differ from this run")
        thyper = tcheck["hyper"]
        if [c.get("internal") for c in thyper.get("clusters") or []] != [c["internal"] for c in clusters]:
            raise ValueError("--teacher: clusters differ from this run")
        tmode = thyper.get("oos_output") or "single"
        if tmode == mode:
            teacher_columns = np.arange(outputs)
        elif tmode == "single" and mode == "none":
            teacher_columns = np.delete(np.arange(outputs + 1), other_col)
        else:
            raise ValueError(f"--teacher: out-of-scope output {tmode!r} cannot teach {mode!r}")
        teacher = build_model(tcheck["route"], thyper, len(teacher_columns) + (tmode != mode)).to(device)
        teacher.load_state_dict(tcheck["model_state"])
        teacher.eval()
        teacher_route, teacher_hyper = tcheck["route"], thyper
        print(json.dumps({"teacher": str(teacher_path), "teacher_route": teacher_route,
                          "distill_weight": distill_weight}), flush=True)

    def teacher_outputs(rows, cache_first: int) -> np.ndarray:
        # Teacher probabilities for every row, in this run's output layout. Texts seen before
        # are reused; only the first cache_first rows (monolingual text, which recurs across
        # epochs) are kept, so fresh mixes and crops do not fill memory.
        missing = sorted({t for t in rows.texts if t not in teacher_cache})
        fresh_out = (predict_outputs(teacher, missing, teacher_route, teacher_hyper, device,
                                     int(_option(args, "eval_batch_size", 512)))[:, teacher_columns]
                     if missing else np.zeros((0, len(teacher_columns)), np.float32))
        found = dict(zip(missing, fresh_out))
        out = np.stack([teacher_cache.get(t) if t in teacher_cache else found[t] for t in rows.texts])
        keep = set(rows.texts[:cache_first])
        teacher_cache.update({t: v for t, v in found.items() if t in keep})
        return out.astype(np.float32)
    # bf16 mixed precision (CUDA only): the forward pass and loss run under bfloat16 autocast,
    # weights, optimiser and saved checkpoint stay FP32; validation scoring stays FP32.
    precision = str(_option(args, "mixed_precision", "") or "")
    if precision not in ("", "bf16"):
        raise ValueError(f"mixed_precision must be empty or bf16, not {precision!r}")
    use_bf16 = precision == "bf16" and device.type == "cuda" and torch.cuda.is_bf16_supported()
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=float(args.learning_rate))
    batch_size = int(args.batch_size)
    max_batch_bytes = int(_option(args, "max_batch_bytes", 0))
    steps_per_epoch = math.ceil((mono_per_epoch * (1 + crop_share)
                                 + (mixes_per_epoch if fresh else len(fixed_train_mixes))) / batch_size)
    # With a frozen trunk the epoch is only the lean-bearing rows: the schedule is set at epoch 1.
    scheduler = None if freeze_trunk else make_scheduler(optimizer, schedule, warmup_steps,
                                                         max_epochs * steps_per_epoch)

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    evaluation_cfg = getattr(args, "evaluation_cfg", None) or {}
    stop_metric = str(_option(args, "stop_metric", "macro_f1") or "macro_f1")
    if stop_metric not in ("macro_f1", "validation_loss", "cluster_f1"):
        raise ValueError(f"stop_metric must be macro_f1, validation_loss or cluster_f1, not {stop_metric!r}")
    if stop_metric == "cluster_f1" and not clusters:
        raise ValueError("stop_metric cluster_f1 needs --clusters")
    loss_delta = float(_option(args, "loss_min_relative_delta", 0.002))
    history, best, best_epoch, waited, stop_reason = [], -1.0, None, 0, "max_epochs"
    best_loss = math.inf
    shortened_first_epoch: dict = {}
    best_report, best_thresholds = None, None
    # plateau_action "alternate": when the plateau schedule would halve the learning rate, every
    # other time it instead replaces the weights by the average of the epochs since the last
    # improvement and keeps the rate (average, halve, average, ...). "halve" is the plain schedule.
    plateau_action = str(_option(args, "plateau_action", "halve") or "halve")
    if plateau_action not in ("halve", "alternate"):
        raise ValueError(f"plateau_action must be halve or alternate, not {plateau_action!r}")
    average_next, best_file = True, None

    def validate():
        raw = predict_outputs(model, valid_texts, args.route, hyper, device,
                              int(_option(args, "eval_batch_size", 512)))
        clipped = np.clip(public_scores(raw, hyper), 1e-7, 1 - 1e-7)
        known = valid_labels >= 0
        cell_loss = -(valid_labels * np.log(clipped) + (1 - valid_labels) * np.log(1 - clipped))
        # The loss uses presence x lean; detection uses the gated scores (see tune_validation).
        tuned = tune_validation(raw, hyper, valid_labels, valid_sources, valid_presence, target_fpr,
                                threshold_bounds, lean_allowance)
        return (float(cell_loss[known].mean()), *tuned, macro_f1(tuned[0], valid_labels, tuned[1]))

    def member_score(scores, thresholds):
        return clustering.member_f1(scores, valid_labels, thresholds, valid_presence, clusters) if clusters else None

    def checkpoint_for(epoch, thresholds, cluster_thresholds, lean_cuts, score, **extra):
        return {"route": args.route, "classes": classes, "hyper": hyper,
                "thresholds": thresholds.tolist(), "cluster_thresholds": cluster_thresholds,
                "lean_cutoffs": lean_cuts, "epoch": epoch, "validation_macro_f1": score,
                "target_type": "multi_label_language_presence",
                "model_state": model.state_dict(), **extra,
                "config": {k: v for k, v in vars(args).items() if k != "evaluation_cfg"}}

    best_cluster = -1.0

    def gained(score, scores, thresholds, valid_loss):
        if stop_metric == "cluster_f1":
            return member_score(scores, thresholds) > best_cluster + min_delta
        if stop_metric == "macro_f1":
            return score > best + min_delta
        return valid_loss < best_loss * (1.0 - loss_delta)

    language_columns = [i for i, c in enumerate(classes) if c != OTHER]
    language_weights: dict[int, float] = {}
    monitor_loss_before: dict[int, float] | None = None
    owner_counts: dict[int, int] = {}
    if adaptive_sampling:
        base_owner = adaptive.owners(train_mono.labels, train_mono.ids, classes, other_col, clusters)
        owner_counts = {c: int((base_owner == c).sum()) for c in language_columns}

    for epoch in range(1, max_epochs + 1):
        started = time.perf_counter()
        if fresh and counts:
            epoch_mixes = Rows.from_dicts(
                make_mixtures(pools, classes, counts, random.Random(seed * 1000 + epoch),
                              split="train", seed_tag=f"{seed}:{epoch}"), len(classes))
        else:
            epoch_mixes = fixed_train_mixes
        if other_per_epoch < len(other_rows):
            pick = random.Random(seed * 1000 + epoch + 700).sample(range(len(other_rows)), other_per_epoch)
            epoch_mono = Rows.concat(base_rows, other_rows.take(sorted(pick)))
        else:
            epoch_mono = train_mono
        if adaptive_sampling and language_weights:
            owner = adaptive.owners(epoch_mono.labels, epoch_mono.ids, classes, other_col, clusters)
            epoch_mono = epoch_mono.take(adaptive.resample(owner, language_weights,
                                                           random.Random(seed * 1000 + epoch + 300)))
        epoch_mono, shortened = balance_source_lengths(
            epoch_mono, length_bands, random.Random(seed * 1000 + epoch + 900), classes)
        if epoch == 1:
            shortened_first_epoch = shortened
        epoch_crops = short_crops(epoch_mono, crop_share, *crop_bounds, random.Random(seed * 1000 + epoch + 500))
        epoch_rows = Rows.concat(epoch_mono, epoch_mixes, epoch_crops)
        epoch_codes = clustering.row_oos_codes(epoch_rows.ids) if clusters else []
        if freeze_trunk:
            full = clustering.targets(
                internal_targets(epoch_rows.labels, np.full(len(epoch_rows), -1, dtype=np.int64), mode,
                                 other_col, len(group_names)),
                epoch_rows.labels, epoch_codes, clusters, other_col)
            keep = np.flatnonzero((full[:, lean_cols] >= 0).any(1))
            epoch_rows = epoch_rows.take(keep)
            epoch_codes = [epoch_codes[i] for i in keep]
            if scheduler is None:
                steps_per_epoch = math.ceil(len(epoch_rows) / batch_size)
                scheduler = make_scheduler(optimizer, schedule, warmup_steps, max_epochs * steps_per_epoch)
            print(json.dumps({"epoch": epoch, "lean_rows": len(epoch_rows)}), flush=True)
        epoch_teacher = teacher_outputs(epoch_rows, len(epoch_mono)) if teacher is not None else None
        epoch_groups = (row_groups(epoch_rows, other_col, code_groups, group_names, id_groups)
                        if mode == "groups" else np.full(len(epoch_rows), -1, dtype=np.int64))
        if epoch == 1 and mode == "groups":
            unknown = int((epoch_groups == -2).sum())
            print(json.dumps({"groups": group_names, "out_of_scope_rows_without_group": unknown}), flush=True)
        model.train()
        if freeze_trunk:
            # The frozen trunk runs as at inference (no dropout); only the branch trains.
            for name, module in model.named_children():
                if name != "branch":
                    module.eval()
        loss_sum, batches = 0.0, 0
        for batch in length_bucketed_batches(epoch_rows.texts, batch_size, random.Random(seed + epoch),
                                             max_batch_bytes=max_batch_bytes,
                                             max_bytes=int(hyper.get("max_bytes", 0))):
            inputs = encode([epoch_rows.texts[i] for i in batch], args.route, hyper, device)
            target = internal_targets(epoch_rows.labels[batch], epoch_groups[batch], mode, other_col,
                                      len(group_names))
            if clusters:
                target = clustering.targets(target, epoch_rows.labels[batch],
                                            [epoch_codes[i] for i in batch], clusters, other_col,
                                            leans=cluster_leans)
            if epoch_teacher is not None:
                target = np.where(target >= 0, (1.0 - distill_weight) * target
                                  + distill_weight * epoch_teacher[batch], target)
            target = torch.from_numpy(target.astype(np.float32)).to(device)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=use_bf16):
                logits = forward(model, inputs)
            loss = masked_bce(logits.float(), target)
            loss.backward()
            optimizer.step()
            if schedule == "warmup_cosine":
                scheduler.step()
            loss_sum += loss.item()
            batches += 1

        release_cache(device)
        valid_loss, scores, thresholds, cluster_thresholds, lean_cuts, score = validate()
        rate_before = optimizer.param_groups[0]["lr"]
        if schedule == "plateau":
            scheduler.step(-valid_loss if stop_metric == "validation_loss" else
                           member_score(scores, thresholds) if stop_metric == "cluster_f1" else score)
        plateau = optimizer.param_groups[0]["lr"] < rate_before and plateau_action == "alternate"
        average_now = plateau and average_next and best_epoch is not None and epoch > best_epoch
        if plateau:
            average_next = not average_next
        if average_now:
            optimizer.param_groups[0]["lr"] = rate_before   # keep the rate: average instead of halving
        row = {"epoch": epoch, "train_rows": len(epoch_rows), "train_mixes": len(epoch_mixes),
               "train_short_crops": len(epoch_crops),
               "train_shortened_rows": sum(sum(v) for v in shortened.values()), "train_other_rows": other_per_epoch,
               "train_loss": loss_sum / max(1, batches), "validation_loss": valid_loss,
               "validation_macro_f1": score,
               **({"validation_cluster_f1": member_score(scores, thresholds)} if clusters else {}),
               "validation_macro_f1_default_threshold": macro_f1(scores, valid_labels, default_threshold),
               "learning_rate": optimizer.param_groups[0]["lr"],
               **({"cluster_thresholds": cluster_thresholds, "lean_cutoffs": lean_cuts} if clusters else {}),
               "epoch_seconds": time.perf_counter() - started}
        if monitor is not None:
            # Per-language progress on the monitor slice, with this epoch's validation-tuned gates.
            monitor_raw = predict_outputs(model, monitor.texts, args.route, hyper, device,
                                          int(_option(args, "eval_batch_size", 512)))
            gates = {"cluster_thresholds": cluster_thresholds, "lean_cutoffs": lean_cuts} if clusters else None
            monitor_scores = public_scores(monitor_raw, hyper, gates) if gates else public_scores(monitor_raw, hyper)
            f1s, losses = adaptive.per_language(monitor_scores, monitor.labels, thresholds, language_columns)
            row["monitor_f1"] = {classes[c]: round(v, 5) for c, v in f1s.items()}
            row["monitor_loss"] = {classes[c]: round(v, 6) for c, v in losses.items()}
            if adaptive_sampling:
                language_weights, saturated = adaptive.next_weights(
                    f1s, losses, monitor_loss_before, language_weights, owner_counts)
                row["next_epoch_weights"] = {classes[c]: round(w, 3) for c, w in language_weights.items()}
                row["saturated"] = [classes[c] for c in saturated]
            monitor_loss_before = losses
        history.append(row)
        print(json.dumps(row), flush=True)
        checkpoint = checkpoint_for(epoch, thresholds, cluster_thresholds, lean_cuts, score)
        # Every epoch is kept (a few MB each) so epochs can be compared after the run.
        torch.save(checkpoint, output / f"epoch-{epoch:02d}.pt")
        saved_as = output / f"epoch-{epoch:02d}.pt"
        improved = gained(score, scores, thresholds, valid_loss)
        if average_now:
            # Continue from the mean of the epochs since the last improvement.
            window = [best_file] + [output / f"epoch-{e:02d}.pt" for e in range(best_epoch + 1, epoch + 1)]
            states = [torch.load(path, map_location="cpu", weights_only=False)["model_state"] for path in window]
            model.load_state_dict({k: (sum(st[k].double() for st in states) / len(states)).to(v.dtype)
                                   for k, v in states[-1].items()})
            valid_loss, scores, thresholds, cluster_thresholds, lean_cuts, score = validate()
            averaged = {"epoch": epoch, "averaged_epochs": [best_epoch, epoch], "validation_loss": valid_loss,
                        "validation_macro_f1": score, "learning_rate": rate_before,
                        **({"cluster_thresholds": cluster_thresholds, "lean_cutoffs": lean_cuts}
                           if clusters else {})}
            history.append(averaged)
            print(json.dumps(averaged), flush=True)
            checkpoint = checkpoint_for(epoch, thresholds, cluster_thresholds, lean_cuts, score,
                                        averaged_epochs=[best_epoch, epoch])
            torch.save(checkpoint, output / f"epoch-{epoch:02d}-averaged.pt")
            saved_as = output / f"epoch-{epoch:02d}-averaged.pt"
            improved = gained(score, scores, thresholds, valid_loss)
        if improved:
            best_cluster = member_score(scores, thresholds)
            best, best_loss, best_epoch, waited, best_thresholds = score, valid_loss, epoch, 0, thresholds
            best_file = saved_as
            best_report = report(scores, valid_labels, thresholds, classes, valid_lengths,
                                 valid_sources, evaluation_cfg)
            torch.save(checkpoint, output / "best.pt")
        else:
            waited += 1
            if waited >= patience:
                stop_reason = (f"no validation macro-F1 gain >= {min_delta} for {patience} epochs"
                               if stop_metric == "macro_f1" else
                               f"no validation cluster-member F1 gain >= {min_delta} for {patience} epochs"
                               if stop_metric == "cluster_f1" else
                               f"no validation-loss fall >= {loss_delta:.1%} for {patience} epochs")
                break

    result = {
        "route": args.route, "classes": classes,
        "target_type": "multi_label_language_presence_independent_sigmoid",
        "device": str(device), "parameter_count": parameter_count(model),
        "parameter_bytes_fp32": parameter_count(model) * 4,
        "train_single_language_rows": len(train_mono), "train_mixes_per_epoch": len(epoch_mixes),
        "fresh_mixes_each_epoch": fresh, "short_crops_per_epoch_share": crop_share,
        "other_rows_per_epoch": other_per_epoch, "other_rows_available": len(other_rows),
        "short_crop_characters": list(crop_bounds),
        "length_balance_bands": [list(b) for b in length_bands],
        "mixed_precision": "bf16" if use_bf16 else "fp32",
        "length_balance_first_epoch": shortened_first_epoch, "best_epoch": best_epoch,
        "best_validation_macro_f1": best, "best_validation_loss": best_loss,
        "stop_metric": stop_metric, "best_validation_cluster_f1": best_cluster if clusters else None,
        "out_of_scope_output": mode, "out_of_scope_groups": group_names,
        "clusters": [c["name"] for c in clusters], "cluster_leans": cluster_leans,
        "branch": ({"taps": list(hyper["branch_taps"]), "layers": int(hyper.get("branch_layers") or 1),
                    "frozen_trunk": freeze_trunk, "init_from": _option(args, "init_from", None)}
                   if hyper.get("branch_taps") else None),
        "stop_reason": stop_reason,
        "distillation": ({"teacher": str(teacher_path), "teacher_route": teacher_route,
                          "distill_weight": distill_weight} if teacher is not None else None),
        "monitor": ({"rows": len(monitor), "rows_per_language": monitor_per_language,
                     "adaptive_sampling": adaptive_sampling,
                     **({"floor": adaptive.FLOOR, "cap": adaptive.CAP, "smoothing": adaptive.SMOOTHING,
                         "saturation_factor": adaptive.SATURATION_FACTOR,
                         "saturation_progress": adaptive.SATURATION_PROGRESS} if adaptive_sampling else {})}
                    if monitor is not None else None),
        "thresholds": dict(zip(classes, map(float, best_thresholds))),
        "validation_at_best_epoch": best_report, "history": history,
    }
    (output / "training-report.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def args_from_config(cli: argparse.Namespace) -> argparse.Namespace:
    config = load_config(cli.config)
    training = config["training"]
    route = training["routes"][cli.route]
    args = argparse.Namespace(**vars(cli))
    defaults = {
        "max_epochs": route["max_epochs"], "batch_size": route["batch_size"],
        "learning_rate": route["learning_rate"], "schedule": route["schedule"],
        "warmup_steps": route.get("warmup_steps", 0), "max_bytes": training["max_bytes"],
        "seed": training["seed"], "device": training["device"],
        "threshold": training["prediction_threshold"],
        "patience": training["stopping"]["patience"], "min_delta": training["stopping"]["min_delta"],
        "fresh_mixing": training["mixing"]["fresh_each_epoch"], "mix_share": training["mixing"]["epoch_share"],
        "target_fpr": training["thresholds"]["target_false_positive_rate"],
        "threshold_min": training["thresholds"]["minimum"], "threshold_max": training["thresholds"]["maximum"],
        "max_train_per_language": training["max_train_sentences_per_language"],
        "max_batch_bytes": route.get("max_batch_bytes", 0),
        "mixed_precision": route.get("mixed_precision", ""),
        "other_rows_per_epoch": training.get("out_of_scope", {}).get("max_rows_per_epoch", 0),
        "length_balance_bands": training.get("length_balance", {}).get("bands", []),
        "stop_metric": training["stopping"].get("metric", "macro_f1"),
        "loss_min_relative_delta": training["stopping"].get("loss_min_relative_delta", 0.002),
        "out_of_scope_output": route.get("out_of_scope_output",
                                         training.get("out_of_scope", {}).get("output", "single")),
        "out_of_scope_config": training.get("out_of_scope", {}).get("config", "config/out-of-scope.toml"),
        "out_of_scope_groups": training.get("out_of_scope", {}).get("groups", {}),
    }
    crops = training.get("short_crops", {})
    if cli.route in crops.get("routes", []):
        defaults.update({"short_crop_share": crops["epoch_share"],
                         "short_crop_min_characters": crops["min_characters"],
                         "short_crop_max_characters": crops["max_characters"]})
    for key, value in defaults.items():
        if getattr(args, key, None) is None:
            setattr(args, key, value)
    for key in HYPER_KEYS:
        if key in route and getattr(args, key, None) is None:
            setattr(args, key, route[key])
    args.evaluation_cfg = config["evaluation"]
    return args


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", choices=("a1", "a2", "b", "b1", "b2"), required=True)
    parser.add_argument("--data", required=True, help="Directory with the five prepared Parquet files")
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", help="TOML profile; defaults to config/langid32.toml")
    parser.add_argument("--max-epochs", type=int)
    parser.add_argument("--batch-size", type=int)
    parser.add_argument("--learning-rate", type=float)
    parser.add_argument("--warmup-steps", type=int, help="warm-up steps of the warmup_cosine schedule")
    parser.add_argument("--max-train-per-language", type=int)
    parser.add_argument("--max-batch-bytes", type=int,
                        help="Cap rows x longest row (bytes) per batch; 0 = no cap")
    parser.add_argument("--train-fraction", type=float, default=1.0,
                        help="Share of training sentences per language (learning curves)")
    parser.add_argument("--short-crop-share", type=float,
                        help="Short excerpts per epoch, as a share of training sentences (0 = none)")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--out-of-scope-output", choices=OUTPUT_MODES,
                        help="how 'other' is represented (default: config training.out_of_scope.output)")
    parser.add_argument("--stop-metric", choices=("macro_f1", "validation_loss", "cluster_f1"))
    parser.add_argument("--other-always", nargs="*",
                        help="out-of-scope languages (e.g. bos_Latn) trained every epoch, outside the per-epoch cap")
    parser.add_argument("--init-from", help="checkpoint to start from (fine-tuning; same route, classes and size)")
    parser.add_argument("--clusters", nargs="*",
                        help="clusters of close languages, e.g. nb,nn hr,bos_Latn,srp_Latn (presence + lean)")
    parser.add_argument("--lean-allowance", type=float,
                        help="share of out-of-scope cluster members (bs/sr) that may be called the in-scope "
                             "member (hr); 0 = no lean cut-off (default 0.05)")
    parser.add_argument("--no-cluster-leans", dest="cluster_leans", action="store_false", default=None,
                        help="stage 1 of two-stage training: clusters as wholes, member leans untrained")
    parser.add_argument("--branch-taps", type=int, nargs="+",
                        help="routes B/B2: cluster branch reading the trunk after these blocks (0 = embeddings)")
    parser.add_argument("--branch-layers", type=int, help="Transformer blocks in the cluster branch (default 1)")
    parser.add_argument("--freeze-trunk", action="store_true", default=None,
                        help="stage 2: train only the cluster branch, on texts with a known lean (needs --init-from)")
    parser.add_argument("--plateau-action", choices=["halve", "alternate"],
                        help="plateau schedule: halve the rate, or alternate weight averaging and halving")
    parser.add_argument("--patience", type=int, help="epochs without improvement before stopping")
    parser.add_argument("--device", help="cpu, cuda, mps or auto")
    parser.add_argument("--ngram-buckets", type=int, help="hash buckets (routes A1, A2)")
    parser.add_argument("--embedding-dimension", type=int, help="embedding width (route A2)")
    parser.add_argument("--hidden-dimension", type=int,
                        help="route A2: width of the ReLU hidden layers before the head (0 = linear head)")
    parser.add_argument("--monitor-rows-per-language", type=int,
                        help="hold this many training rows per language out as a monitor slice and report "
                             "per-language F1 and loss on it every epoch (0 = none)")
    parser.add_argument("--adaptive-sampling", action="store_true", default=None,
                        help="set each language's share of the next epoch from its monitor progress "
                             "(see langid32.adaptive); needs --monitor-rows-per-language")
    parser.add_argument("--teacher", help="checkpoint whose output probabilities are blended into the "
                        "training targets (distillation); same classes and clusters")
    parser.add_argument("--distill-weight", type=float,
                        help="share of the teacher in the blended targets, in (0, 1] (default 0.5)")
    parser.add_argument("--hidden-layers", type=int,
                        help="route A2: number of ReLU hidden layers of --hidden-dimension (default 1)")
    parser.add_argument("--pooling", choices=("mean", "mean_max"),
                        help="route A2: mean of the n-gram embeddings, or mean and max concatenated")
    size = parser.add_argument_group("model size overrides (route B)")
    size.add_argument("--layers", type=int)
    size.add_argument("--dimension", type=int)
    size.add_argument("--heads", type=int)
    size.add_argument("--feedforward-dimension", type=int)
    size.add_argument("--dropout", type=float)
    train(args_from_config(parser.parse_args()))


if __name__ == "__main__":
    main()
