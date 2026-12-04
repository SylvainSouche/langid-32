#!/usr/bin/env python3
"""Build leak-resistant monolingual and 2–5-language training Parquets."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from langid32.settings import load_config


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def split_for(key: str, seed: str, validation: float, test: float) -> str:
    digest = hashlib.sha256((seed + "\0" + key).encode("utf-8")).digest()[:8]
    value = int.from_bytes(digest, "big") / 2**64
    if value < test:
        return "test"
    if value < test + validation:
        return "validation"
    return "train"


def _write_parquet(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError("Refusing to write an empty training Parquet: " + path.name)
    pq.write_table(pa.Table.from_pylist(rows), path, compression="zstd")


def prepare(input_dir: Path, output_dir: Path, config_path: Path | None = None) -> dict:
    cfg = load_config(config_path)
    split_cfg = cfg["candidate"]["splits"]
    builder = cfg["training"]["multilingual_builder"]
    languages = list(cfg["project"]["languages"])
    language_index = {language: i for i, language in enumerate(languages)}
    privacy_path = input_dir / "post-treatment-manifest.json"
    if not privacy_path.is_file():
        raise ValueError("Missing post-treatment-manifest.json; training requires the privacy-treated export")
    privacy = json.loads(privacy_path.read_text(encoding="utf-8"))
    if privacy.get("language_count") != len(languages) or not privacy.get("policy", {}).get("action"):
        raise ValueError("Privacy manifest is missing its language count or row-removal policy")
    privacy_languages = privacy.get("languages", {})
    if set(privacy_languages) != set(languages):
        raise ValueError("Privacy manifest language inventory does not match configured languages")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError("Output directory must be empty: " + str(output_dir))
    paths = {p.stem: p for p in input_dir.glob("*.parquet")}
    if set(paths) != set(languages):
        raise ValueError("Expected exactly one Parquet per language; missing="
                         + str(sorted(set(languages) - set(paths))) + ", extra="
                         + str(sorted(set(paths) - set(languages))))
    output_dir.mkdir(parents=True, exist_ok=True)

    validation = float(split_cfg["validation_fraction"])
    test_fraction = float(split_cfg["test_fraction"])
    if validation <= 0 or test_fraction <= 0 or validation + test_fraction >= 1:
        raise ValueError("Training split fractions must be positive and sum to less than one")
    min_chars = int(builder["min_sentence_characters"])
    max_chars = int(builder["max_sentence_characters"])
    max_sentence_bytes = int(builder["max_sentence_utf8_bytes"])
    if min_chars < 1 or max_chars < min_chars or max_sentence_bytes < 1:
        raise ValueError("Invalid multilingual sentence length bounds")

    by_split: dict[str, dict[str, list[dict]]] = {
        split: {language: [] for language in languages}
        for split in ("train", "validation", "test")
    }
    group_columns = {}
    for language in languages:
        path = paths[language]
        entry = privacy_languages[language]
        if entry.get("file") != path.name:
            raise ValueError(language + ": privacy manifest points to a different Parquet")
        parquet = pq.ParquetFile(path)
        if parquet.metadata.num_rows != int(entry.get("output_rows", -1)):
            raise ValueError(language + ": Parquet row count does not match privacy manifest")
        if file_sha256(path) != entry.get("output_sha256"):
            raise ValueError(language + ": Parquet checksum does not match privacy manifest")
        names = set(parquet.schema_arrow.names)
        if not {"sentence", "id", "lang"} <= names:
            raise ValueError(language + ": Parquet must contain sentence, id and lang")
        group_col = next((name for name in
                          ("split_group_id", "group_id", "source_document_id", "document_id")
                          if name in names), None)
        group_columns[language] = group_col
        columns = ["sentence", "id", "lang"] + ([group_col] if group_col else [])
        for batch in parquet.iter_batches(columns=columns, batch_size=8192):
            values = {name: batch.column(i).to_pylist() for i, name in enumerate(columns)}
            for i, (sentence, row_id, row_lang) in enumerate(
                    zip(values["sentence"], values["id"], values["lang"])):
                if row_lang != language:
                    raise ValueError(language + ": mismatched language label " + repr(row_lang))
                if not isinstance(sentence, str) or not sentence.strip() or row_id is None:
                    raise ValueError(language + ": empty sentence or missing stable row ID")
                sentence = sentence.strip()
                if (not min_chars <= len(sentence) <= max_chars
                        or len(sentence.encode("utf-8")) > max_sentence_bytes):
                    continue
                group = values[group_col][i] if group_col else None
                key = str(group) if group is not None else language + ":" + str(row_id)
                split = split_for(key, str(split_cfg["seed"]), validation, test_fraction)
                by_split[split][language].append({
                    "text": sentence.strip(), "language": language, "id": str(row_id)
                })

    monolingual_rows = []
    for split, language_rows in by_split.items():
        for language in languages:
            for row in language_rows[language]:
                labels = [0] * len(languages)
                labels[language_index[language]] = 1
                monolingual_rows.append({
                    "id": row["id"], "text": row["text"], "split": split,
                    "languages": [language], "labels": labels,
                    "source_ids": [row["id"]], "language_count": 1,
                })

    seed = int(builder["seed"])
    target_per_language = int(builder["mixtures_per_language_per_split"])
    shares = {int(k): float(v) for k, v in builder["language_count_shares"].items()}
    if set(shares) != {2, 3, 4, 5} or any(v <= 0 for v in shares.values()):
        raise ValueError("Builder must configure positive shares for exactly 2, 3, 4 and 5 languages")
    if abs(sum(shares.values()) - 1.0) > 1e-9:
        raise ValueError("Multilingual cardinality shares must sum to 1.0")
    mixture_rows: dict[int, list[dict]] = {k: [] for k in shares}
    split_counts = Counter()
    for split in ("train", "validation", "test"):
        pools = by_split[split]
        missing = [language for language in languages if not pools[language]]
        if missing:
            raise ValueError(split + " split has no eligible short sentences for: " + ", ".join(missing))
        rng = random.Random(seed + {"train": 0, "validation": 1, "test": 2}[split])
        shuffled = {}
        cursors = defaultdict(int)
        for language in languages:
            values = list(pools[language])
            rng.shuffle(values)
            shuffled[language] = values
        for cardinality, share in sorted(shares.items()):
            per_anchor = max(1, round(target_per_language * share))
            for anchor in languages:
                for _ in range(per_anchor):
                    partners = rng.sample([language for language in languages if language != anchor],
                                          cardinality - 1)
                    chosen = [anchor] + partners
                    rng.shuffle(chosen)
                    components = []
                    source_ids = []
                    for language in chosen:
                        pool = shuffled[language]
                        cursor = cursors[(split, language)]
                        row = pool[cursor % len(pool)]
                        cursors[(split, language)] += 1
                        components.append(row["text"])
                        source_ids.append(row["id"])
                    text = " ".join(components)
                    labels = [int(language in chosen) for language in languages]
                    digest = hashlib.sha256(
                        (str(seed) + "\0" + split + "\0" + "\0".join(source_ids)).encode("utf-8")
                    ).hexdigest()
                    mixture_rows[cardinality].append({
                        "id": digest, "text": text, "split": split,
                        "languages": sorted(chosen), "labels": labels,
                        "source_ids": source_ids, "language_count": cardinality,
                    })
                    split_counts[(split, cardinality)] += 1

    monolingual_path = output_dir / "monolingual.parquet"
    _write_parquet(monolingual_path, monolingual_rows)
    outputs = {"monolingual.parquet": {
        "rows": len(monolingual_rows), "sha256": file_sha256(monolingual_path)
    }}
    for cardinality in (2, 3, 4, 5):
        path = output_dir / ("multilingual_" + str(cardinality) + ".parquet")
        rows = mixture_rows[cardinality]
        _write_parquet(path, rows)
        outputs[path.name] = {"rows": len(rows), "sha256": file_sha256(path),
                              "by_split": {split: sum(row["split"] == split for row in rows)
                                           for split in ("train", "validation", "test")}}

    manifest = {
        "schema_version": 2,
        "status": "prepared_for_training_not_release_cleared",
        "target_type": "multi_label_language_presence_independent_sigmoid",
        "language_order": languages,
        "privacy_manifest_sha256": file_sha256(privacy_path),
        "split_policy": {
            "seed": split_cfg["seed"], "validation_fraction": validation,
            "test_fraction": test_fraction,
            "group_columns_by_language": group_columns,
            "method": "deterministic SHA-256 source-group assignment before synthesis",
        },
        "builder": {
            "seed": seed, "minimum_sentence_characters": min_chars,
            "maximum_sentence_characters": max_chars,
            "maximum_sentence_utf8_bytes": max_sentence_bytes,
            "maximum_excerpt_utf8_bytes": int(cfg["training"]["max_bytes"]) - 1,
            "mixtures_per_language_per_split": target_per_language,
            "language_count_shares": {str(k): v for k, v in shares.items()},
            "mixing": "one complete short sentence per included language; randomized order",
        },
        "outputs": outputs,
        "monolingual_rows_by_split": {
            split: sum(row["split"] == split for row in monolingual_rows)
            for split in ("train", "validation", "test")
        },
    }
    (output_dir / "dataset-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    result = prepare(args.input_dir, args.output_dir, args.config)
    print(json.dumps({name: value["rows"] for name, value in result["outputs"].items()},
                     indent=2))


if __name__ == "__main__":
    main()
