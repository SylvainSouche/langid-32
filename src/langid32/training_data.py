#!/usr/bin/env python3
"""Build leak-resistant train/validation/test JSONL from privacy-treated language Parquets."""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter
from pathlib import Path
import pyarrow.parquet as pq
from langid32.settings import load_config

def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def split_for(key: str, seed: str, validation: float, test: float) -> str:
    digest = hashlib.sha256(f"{seed}\0{key}".encode("utf-8")).digest()[:8]
    value = int.from_bytes(digest, "big") / 2**64
    if value < test: return "test"
    if value < test + validation: return "validation"
    return "train"

def prepare(input_dir: Path, output_dir: Path, config_path: Path | None = None) -> dict:
    cfg = load_config(config_path)
    split_cfg = cfg["candidate"]["splits"]
    languages = list(cfg["project"]["languages"])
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
        raise ValueError(f"Output directory must be empty: {output_dir}")
    paths = {p.stem: p for p in input_dir.glob("*.parquet")}
    if set(paths) != set(languages):
        raise ValueError(f"Expected exactly one Parquet per language; missing={sorted(set(languages)-set(paths))}, extra={sorted(set(paths)-set(languages))}")
    output_dir.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    language_counts = {lang: Counter() for lang in languages}
    streams = {name: (output_dir / f"{name}.jsonl").open("w", encoding="utf-8", newline="\n") for name in ("train", "validation", "test")}
    try:
        for language in languages:
            path = paths[language]
            entry = privacy_languages[language]
            if entry.get("file") != path.name:
                raise ValueError(f"{language}: privacy manifest points to a different Parquet")
            parquet = pq.ParquetFile(path)
            if parquet.metadata.num_rows != int(entry.get("output_rows", -1)):
                raise ValueError(f"{language}: Parquet row count does not match privacy manifest")
            if file_sha256(path) != entry.get("output_sha256"):
                raise ValueError(f"{language}: Parquet checksum does not match privacy manifest")
            names = set(parquet.schema_arrow.names)
            if not {"sentence", "id", "lang"} <= names:
                raise ValueError(f"{language}: Parquet must contain sentence, id and lang")
            group_col = next((n for n in ("split_group_id", "group_id", "source_document_id", "document_id") if n in names), None)
            columns = ["sentence", "id", "lang"] + ([group_col] if group_col else [])
            for batch in parquet.iter_batches(columns=columns, batch_size=8192):
                values = {name: batch.column(i).to_pylist() for i, name in enumerate(columns)}
                for i, (sentence, row_id, row_lang) in enumerate(zip(values["sentence"], values["id"], values["lang"])):
                    if row_lang != language:
                        raise ValueError(f"{language}: mismatched language label {row_lang!r}")
                    if not isinstance(sentence, str) or not sentence.strip() or row_id is None:
                        raise ValueError(f"{language}: empty sentence or missing stable row ID")
                    group = values[group_col][i] if group_col else None
                    key = str(group) if group is not None else f"{language}:{row_id}"
                    split = split_for(key, str(split_cfg["seed"]), float(split_cfg["validation_fraction"]), float(split_cfg["test_fraction"]))
                    record = {"text": sentence, "language": language, "id": str(row_id)}
                    streams[split].write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
                    counts[split] += 1
                    language_counts[language][split] += 1
    finally:
        for stream in streams.values(): stream.close()
    hashes = {}
    for name in ("train", "validation", "test"):
        path = output_dir / f"{name}.jsonl"
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    if any(not counts[name] for name in ("train", "validation", "test")):
        raise ValueError(f"All splits must be non-empty; got {dict(counts)}")
    manifest = {
        "schema_version": 1,
        "status": "prepared_for_training_not_release_cleared",
        "privacy_manifest_sha256": hashlib.sha256(privacy_path.read_bytes()).hexdigest(),
        "split_policy": {"seed": split_cfg["seed"], "validation_fraction": split_cfg["validation_fraction"],
                         "test_fraction": split_cfg["test_fraction"],
                         "group_column": group_col if 'group_col' in locals() else "stable row ID",
                         "method": "deterministic SHA-256 group assignment"},
        "counts": {"total": sum(counts.values()), **dict(counts)},
        "language_counts": {lang: dict(c) for lang, c in language_counts.items()},
        "output_sha256": hashes,
    }
    (output_dir / "dataset-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    result = prepare(args.input_dir, args.output_dir, args.config)
    print(json.dumps(result["counts"], indent=2))

if __name__ == "__main__": main()
