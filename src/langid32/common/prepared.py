"""The prepared train/validation/test rows, as read by training and by evaluation."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq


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
        unnamed = "mix" if name.startswith("multilingual") else ""      # training tells mixes by it
        texts = table.column("text").to_pylist()
        ids = [str(i) for i in table.column("id").to_pylist()]
        sources = (table.column("source").to_pylist() if "source" in columns else [""] * table.num_rows)
        del table
        for split in parts:
            index = np.flatnonzero(splits == split)
            parts[split].append(Rows([texts[i] for i in index], labels[index],
                                     [ids[i] for i in index], [sources[i] or unnamed for i in index]))
    return manifest, classes, {split: Rows.concat(*rows) for split, rows in parts.items()}
