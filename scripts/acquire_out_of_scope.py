#!/usr/bin/env python3
"""Acquire and assemble the out-of-scope ("other") sentence set.

    acquire   For each language of config/out-of-scope.toml (or a chunk of them): read
              FineWeb-2 documents from the pinned revision, split them into sentences, keep
              sentences that pass the length/noise filter, the privacy screen (clean only),
              de-duplication and a sentence-level GlotLID check against the document's
              language, then sample the configured number per language, at most a few per
              document. Writes <out>/<config>.parquet and <out>/<config>.json.
    assemble  Merge acquired languages into one folder with out-of-scope-manifest.json
              (row counts, SHA-256, revisions, held-out languages and masks).

Run on GitHub Actions by .github/workflows/out-of-scope-corpus.yml; runs locally as well:

    python scripts/acquire_out_of_scope.py acquire --chunk 1/6 --out work/oos-1
    python scripts/acquire_out_of_scope.py assemble --inputs work/oos-* --out out/out_of_scope
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.out_of_scope import (  # noqa: E402
    OTHER, GlotLID, has_required_marker, load_config, normalized_hash, plausible_sentence,
    split_sentences, target_for,
)
from langid32.privacy import screen_text  # noqa: E402

SCHEMA = pa.schema([
    ("sentence", pa.string()), ("id", pa.string()), ("lang", pa.string()),
    ("oos_language", pa.string()), ("group_id", pa.string()), ("source", pa.string()),
    ("held_out", pa.bool_()), ("mask", pa.list_(pa.string())), ("glotlid_probability", pa.float32()),
])


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_revision(repo: str, repo_type: str, revision: str | None) -> str:
    from huggingface_hub import HfApi
    api = HfApi()
    info = api.dataset_info(repo, revision=revision) if repo_type == "dataset" else api.model_info(repo, revision=revision)
    return info.sha


def documents(config_name: str, dataset: str, revision: str, seed: int):
    """Yield FineWeb-2 rows of one configuration, shard order shuffled with the seed."""
    import fsspec
    from huggingface_hub import HfApi, hf_hub_url

    files = sorted(name for name in HfApi().list_repo_files(dataset, repo_type="dataset", revision=revision)
                   if name.startswith(f"data/{config_name}/train/") and name.endswith(".parquet"))
    if not files:
        raise RuntimeError(f"No FineWeb-2 train shards for {config_name} at {revision}")
    random.Random(seed).shuffle(files)
    http = fsspec.filesystem("https")
    for filename in files:
        url = hf_hub_url(dataset, filename, repo_type="dataset", revision=revision)
        for attempt in range(5):
            try:
                with http.open(url, "rb", block_size=8 << 20, cache_type="readahead") as remote:
                    parquet = pq.ParquetFile(remote)
                    columns = [c for c in ("text", "id", "url", "language_score") if c in parquet.schema_arrow.names]
                    for batch in parquet.iter_batches(batch_size=256, columns=columns):
                        for row in batch.to_pylist():
                            yield filename, row
                break
            except (OSError, TimeoutError) as error:
                if attempt == 4:
                    raise
                print(f"{config_name}: retrying {filename} after {type(error).__name__}", flush=True)
                time.sleep(10 * (attempt + 1))
            except GeneratorExit:
                return


def acquire_language(code: str, config: dict, lid: GlotLID, revision: str, out: Path) -> dict:
    settings = config["acquisition"]
    entry = config["languages"][code]
    target = target_for(config, code)
    wanted = int(target * float(settings["oversample"]))
    min_chars, max_chars = int(settings["min_sentence_characters"]), int(settings["max_sentence_characters"])
    per_document = int(settings["max_sentences_per_document"])
    min_score = float(settings["fineweb2_min_language_score"])
    min_probability = float(settings["glotlid_min_probability"])
    seed = int(settings["seed"]) + int.from_bytes(hashlib.sha256(code.encode()).digest()[:4], "big")
    rng = random.Random(seed)
    reasons: Counter = Counter()
    seen: set[str] = set()
    candidates = []
    started = time.perf_counter()
    read = 0
    for filename, row in documents(code, settings["dataset"], revision, seed):
        read += 1
        if read > int(entry.get("max_documents", settings["max_documents"])) or len(candidates) >= wanted:
            break
        score = row.get("language_score")
        if score is not None and score < min_score:
            reasons["document_language_score"] += 1
            continue
        document_id = str(row.get("id") or row.get("url") or f"{filename}:{read}")
        sentences = []
        for sentence in split_sentences(row.get("text")):
            if not plausible_sentence(sentence, min_chars, max_chars):
                reasons["length_or_noise"] += 1
                continue
            if not has_required_marker(sentence, entry["require_any"]):
                reasons["missing_required_marker"] += 1
                continue
            privacy = screen_text(sentence)
            if not privacy.accepted:
                reasons["privacy_" + privacy.status] += 1
                continue
            digest = normalized_hash(sentence)
            if digest in seen:
                reasons["duplicate"] += 1
                continue
            sentences.append((sentence, digest))
        if not sentences:
            continue
        predictions = lid.predict([s for s, _ in sentences])
        kept = []
        expected = entry.get("glotlid", code)
        for (sentence, digest), (label, probability) in zip(sentences, predictions):
            if label != expected or probability < min_probability:
                reasons["glotlid_" + ("other_language" if label != expected else "low_probability")] += 1
                continue
            kept.append((sentence, digest, probability))
        rng.shuffle(kept)
        for sentence, digest, probability in kept[:per_document]:
            seen.add(digest)
            candidates.append({"sentence": sentence, "digest": digest, "group_id": document_id,
                               "probability": probability})
        reasons["accepted"] += min(len(kept), per_document)
        if read % 2000 == 0:
            print(f"{code}: {read} documents, {len(candidates)} candidates", flush=True)
    rng.shuffle(candidates)
    chosen = sorted(candidates[:target], key=lambda c: c["digest"])
    rows = [{
        "sentence": c["sentence"], "id": f"oos:{code}:{c['digest'][:24]}", "lang": OTHER,
        "oos_language": code, "group_id": f"{code}:{c['group_id']}", "source": f"fineweb2:{code}",
        "held_out": bool(entry["held_out"]), "mask": list(entry["mask"]),
        "glotlid_probability": c["probability"],
    } for c in chosen]
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{code}.parquet"
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), path, compression="zstd")
    report = {"language": code, "group": entry["group"], "held_out": entry["held_out"], "mask": entry["mask"],
              "near": entry["near"], "target": target, "rows": len(rows), "documents_read": read,
              "candidates": len(candidates), "reasons": dict(reasons), "fineweb2_revision": revision,
              "seconds": round(time.perf_counter() - started, 1), "sha256": sha256(path),
              "short_of_target": len(rows) < target}
    (out / f"{code}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{code}: {len(rows)}/{target} sentences from {read} documents in {report['seconds']} s", flush=True)
    return report


def chunk(codes: list[str], spec: str | None) -> list[str]:
    if not spec:
        return codes
    index, total = (int(x) for x in spec.split("/"))
    if not 1 <= index <= total:
        raise SystemExit("--chunk must be i/n with 1 <= i <= n")
    return codes[index - 1::total]


def cmd_acquire(args):
    config = load_config(args.config)
    codes = args.languages or chunk(sorted(config["languages"]), args.chunk)
    unknown = sorted(set(codes) - set(config["languages"]))
    if unknown:
        raise SystemExit("Not in the out-of-scope config: " + ", ".join(unknown))
    if args.target:
        config["targets"] = {k: min(int(v), args.target) for k, v in config["targets"].items()}
    settings = config["acquisition"]
    revision = resolve_revision(settings["dataset"], "dataset", args.revision)
    lid_revision = resolve_revision(settings["glotlid_repo"], "model", args.glotlid_revision)
    lid = GlotLID(settings["glotlid_repo"], settings["glotlid_file"], lid_revision)
    failures = []
    for code in codes:
        if (args.out / f"{code}.json").is_file() and not args.force:
            print(f"{code}: already acquired", flush=True)
            continue
        try:
            report = acquire_language(code, config, lid, revision, args.out)
            report["glotlid_revision"] = lid_revision
            (args.out / f"{code}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        except Exception as error:  # keep going: one unreachable language must not lose the chunk
            failures.append(code)
            print(f"{code}: FAILED {type(error).__name__}: {error}", flush=True)
    if failures:
        message = "Failed languages: " + ", ".join(failures)
        if not args.allow_failures or len(failures) == len(codes):
            raise SystemExit(message)
        print("WARNING " + message + " (left out; assemble records them as missing)", flush=True)


def cmd_assemble(args):
    config = load_config(args.config)
    reports = {}
    args.out.mkdir(parents=True, exist_ok=True)
    for folder in args.inputs:
        for report_path in sorted(Path(folder).glob("*.json")):
            report = json.loads(report_path.read_text(encoding="utf-8"))
            code = report["language"]
            source = report_path.with_suffix(".parquet")
            if sha256(source) != report["sha256"]:
                raise SystemExit(f"{code}: Parquet does not match its report")
            target = args.out / source.name
            target.write_bytes(source.read_bytes())
            reports[code] = report
    missing = sorted(set(config["languages"]) - set(reports))
    if missing and not args.allow_missing:
        raise SystemExit("Missing languages: " + ", ".join(missing))
    short = {c: f"{r['rows']}/{r['target']}" for c, r in reports.items() if r["short_of_target"]}
    config_path = Path(args.config) if args.config else Path(__file__).resolve().parents[1] / "config/out-of-scope.toml"
    manifest = {
        "schema_version": 1,
        "label": OTHER,
        "config_sha256": sha256(config_path),
        "fineweb2_revisions": sorted({r["fineweb2_revision"] for r in reports.values()}),
        "glotlid_revisions": sorted({r.get("glotlid_revision", "") for r in reports.values()}),
        "rows": sum(r["rows"] for r in reports.values()),
        "held_out_languages": sorted(c for c, r in reports.items() if r["held_out"]),
        "masks": {c: r["mask"] for c, r in reports.items() if r["mask"]},
        "missing_languages": missing,
        "short_of_target": short,
        "splits": config["splits"],
        "license": "FineWeb-2 is released under ODC-BY 1.0; sentence provenance is kept per row.",
        "languages": {c: {k: r[k] for k in ("group", "held_out", "mask", "near", "target", "rows", "sha256")}
                      | {"file": f"{c}.parquet"} for c, r in sorted(reports.items())},
    }
    (args.out / "out-of-scope-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("rows", "missing_languages", "short_of_target")}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    acquire = sub.add_parser("acquire")
    acquire.add_argument("--config")
    acquire.add_argument("--languages", nargs="*")
    acquire.add_argument("--chunk", help="i/n: every n-th language starting at i (sorted order)")
    acquire.add_argument("--target", type=int, help="Cap every per-language target (smoke runs)")
    acquire.add_argument("--revision", help="FineWeb-2 revision (default: current main, recorded)")
    acquire.add_argument("--glotlid-revision")
    acquire.add_argument("--out", type=Path, required=True)
    acquire.add_argument("--force", action="store_true")
    acquire.add_argument("--allow-failures", action="store_true",
                         help="Exit 0 when some (not all) languages fail; they are reported as missing")
    acquire.set_defaults(func=cmd_acquire)
    assemble = sub.add_parser("assemble")
    assemble.add_argument("--config")
    assemble.add_argument("--inputs", nargs="+", required=True)
    assemble.add_argument("--out", type=Path, required=True)
    assemble.add_argument("--allow-missing", action="store_true")
    assemble.set_defaults(func=cmd_assemble)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
