"""Shared pieces of the federated B trial: model, a client's own partition, local training.

Federated rule: a client reads only its own partition file (see training/make_fl_partitions.py)
and builds its mixes from its own rows. Nothing here reads another partition.
"""
from __future__ import annotations

import json
import math
import random
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import torch

from langid32.training.inference import build_model, encode, forward
from langid32.training.mixing import is_mixable, make_mixtures, per_anchor_counts
from langid32.common.prepared import Rows
from langid32.training.train import length_bucketed_batches, masked_bce
from langid32.training.training_data import AUGMENTED_SOURCES

ROUTE = "b2"


def hyper_from(config) -> dict:
    """Model size from the run config (keys as in [tool.flwr.app.config])."""
    return {"max_bytes": int(config["max-bytes"]), "dimension": int(config["dimension"]),
            "layers": int(config["layers"]), "heads": int(config["heads"]),
            "feedforward_dimension": int(config["feedforward-dimension"]), "dropout": float(config["dropout"])}


def new_model(hyper: dict, classes: list[str]) -> torch.nn.Module:
    # "other" is one of the model's outputs, as in central B training ("single" mode).
    return build_model(ROUTE, hyper, len(classes))


def partition_info(directory: Path) -> dict:
    return json.loads((Path(directory) / "partitions.json").read_text(encoding="utf-8"))


def load_partition(directory: Path, partition: int) -> Rows:
    """This client's rows only."""
    table = pq.read_table(Path(directory) / f"partition-{partition:03d}.parquet")
    labels = np.asarray([row for row in table.column("labels").to_pylist()], dtype=np.int8)
    return Rows(table.column("text").to_pylist(), labels, [str(i) for i in table.column("id").to_pylist()],
                [s or "" for s in table.column("source").to_pylist()])


def bf16_capable() -> bool:
    """CPU with bfloat16 instructions (Linux flags avx512_bf16 or amx_bf16)."""
    try:
        flags = Path("/proc/cpuinfo").read_text()
    except OSError:
        return False
    return " avx512_bf16" in flags or " amx_bf16" in flags


class LocalData:
    """A client's own rows and the pools its mixes are drawn from."""

    def __init__(self, rows: Rows, classes: list[str], builder: dict, mix_share: float):
        self.rows, self.classes = rows, classes
        bounds = (int(builder.get("minimum_sentence_characters", 20)),
                  int(builder.get("maximum_sentence_characters", 180)),
                  int(builder.get("maximum_sentence_utf8_bytes", 80)))
        shares = {int(k): float(v) for k, v in
                  builder.get("language_count_shares", {"2": .5, "3": .3, "4": .15, "5": .05}).items()}
        self.pools: dict[str, list[dict]] = {language: [] for language in classes}
        for text, row_id, labels, source in zip(rows.texts, rows.ids, rows.labels, rows.sources):
            if ((labels == 1).sum() == 1 and not (labels < 0).any()
                    and source not in AUGMENTED_SOURCES and is_mixable(text, *bounds)):
                self.pools[classes[int(labels.argmax())]].append({"text": text, "id": row_id})
        mixes = round(len(rows) * mix_share / (1.0 - mix_share)) if mix_share > 0 else 0
        self.counts = per_anchor_counts(max(1, round(mixes / len(classes))), shares) if mixes else {}
        # A language with no clean row in this partition cannot anchor a mix here.
        self.languages = [c for c in classes if self.pools[c]]

    def epoch(self, rng_seed: int) -> Rows:
        if not self.counts or len(self.languages) < 2:
            return self.rows
        pools = {c: self.pools[c] for c in self.languages}
        mixes = make_mixtures(pools, self.languages, self.counts, random.Random(rng_seed),
                              split="train", seed_tag=f"fl:{rng_seed}")
        # make_mixtures labels over the languages it was given: widen to all classes.
        for row in mixes:
            wide = [0] * len(self.classes)
            for language, value in zip(self.languages, row["labels"]):
                wide[self.classes.index(language)] = value
            row["labels"] = wide
        return Rows.concat(self.rows, Rows.from_dicts(mixes, len(self.classes)))


def train_locally(model: torch.nn.Module, data: LocalData, hyper: dict, *, learning_rate: float,
                  batch_size: int, max_batch_bytes: int, seconds: float, max_steps: int,
                  seed: int, use_bf16: bool) -> dict:
    """One pass over the client's rows plus fresh mixes, cut at `seconds` or `max_steps`."""
    device = torch.device("cpu")
    model.to(device).train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    rows = data.epoch(seed)
    batches = length_bucketed_batches(rows.texts, batch_size, random.Random(seed),
                                      max_batch_bytes=max_batch_bytes, max_bytes=int(hyper["max_bytes"]))
    started, steps, texts, nbytes, loss_sum = time.perf_counter(), 0, 0, 0, 0.0
    for batch in batches:
        if steps >= max_steps or time.perf_counter() - started >= seconds:
            break
        inputs = encode([rows.texts[i] for i in batch], ROUTE, hyper, device)
        target = torch.from_numpy(rows.labels[batch].astype(np.float32))
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type="cpu", dtype=torch.bfloat16, enabled=use_bf16):
            logits = forward(model, inputs)
        loss = masked_bce(logits.float(), target)
        loss.backward()
        optimizer.step()
        steps, texts = steps + 1, texts + len(batch)
        nbytes += sum(len(rows.texts[i].encode("utf-8")) for i in batch)
        loss_sum += loss.item()
    return {"num-examples": texts, "bytes": nbytes, "steps": steps,
            "train-loss": loss_sum / max(1, steps), "seconds": time.perf_counter() - started,
            "bf16": int(use_bf16), "passes": steps / max(1, len(batches))}
