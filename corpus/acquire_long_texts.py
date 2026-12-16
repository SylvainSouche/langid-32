#!/usr/bin/env python3
"""Long web passages for the languages that had none: every out-of-scope language, and English.

    acquire  For each language (or a chunk of them): read web pages (FineWeb-2; FineWeb for
             English) at a pinned revision and keep at most one passage per page: consecutive
             sentences, 300 to 500 English-equivalent characters in all (config/text-lengths.toml).
             Every sentence passes the length, noise and privacy filters, and GlotLID must name the
             expected language for the passage and for each sentence long enough to be checked.
    bundle   Merge the chunks into one folder with long-texts-manifest.json.

Run on GitHub Actions by .github/workflows/even-lengths.yml. Counts are printed, never text.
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
from acquire_out_of_scope import chunk, documents, drop_plain, sha256  # noqa: E402
from langid32.common.out_of_scope import (  # noqa: E402
    TRANSFORMS, GlotLID, has_required_marker, load_config, normalized_hash, plausible_sentence, split_sentences, target_for,
)
from langid32.common.text_lengths import factor, load_lengths  # noqa: E402
from langid32.corpus.privacy import screen_text  # noqa: E402

ENGLISH = "en"
SCHEMA = pa.schema([("sentence", pa.string()), ("id", pa.string()), ("code", pa.string()), ("group_id", pa.string()),
                    ("source", pa.string())])


def runs(sentences: list[str | None], low: float, high: float, minimum: int) -> list[list[str]]:
    """Every run of at least `minimum` consecutive usable sentences (None = not usable) whose
    joined length is in [low, high]."""
    found = []
    for start in range(len(sentences)):
        length = -1
        for end in range(start, len(sentences)):
            if sentences[end] is None:
                break
            length += len(sentences[end]) + 1
            if length > high:
                break
            if length >= low and end - start + 1 >= minimum:
                found.append(sentences[start:end + 1])
    return found


def english_documents(settings: dict, seed: int):
    """FineWeb pages of one crawl: documents() reads the folder data/<name>/train/ of FineWeb-2,
    so the English files are listed here and read the same way."""
    import fsspec
    from huggingface_hub import HfApi, hf_hub_url
    repo, revision = settings["fineweb_repo"], settings["fineweb_revision"]
    files = sorted(f.path for f in HfApi().list_repo_tree(repo, settings["fineweb_folder"].rstrip("/"), repo_type="dataset", revision=revision)
                   if f.path.endswith(".parquet"))
    random.Random(seed).shuffle(files)
    http = fsspec.filesystem("https")
    for name in files[:4]:                     # about a million pages each: the first is enough
        with http.open(hf_hub_url(repo, name, repo_type="dataset", revision=revision), "rb", block_size=8 << 20,
                       cache_type="readahead") as remote:
            for batch in pq.ParquetFile(remote).iter_batches(batch_size=256, columns=["text", "id", "language_score"]):
                for row in batch.to_pylist():
                    yield name, row


def acquire(code: str, config: dict, lengths: dict, lid: GlotLID, out: Path) -> dict:
    long = lengths["long_texts"]
    web = config["acquisition"]
    entry = {"require_any": "", "near": []} if code == ENGLISH else config["languages"][code]
    unit = factor(lengths, code, entry["near"])
    low, high = (edge * unit for edge in lengths["bands"]["edges"][-2:])
    wanted = int(long["english"]) if code == ENGLISH else max(int(long["minimum"]), round(long["share_of_target"] * target_for(config, code)))
    expected = "eng_Latn" if code == ENGLISH else entry.get("glotlid", code)
    transform = TRANSFORMS[entry["transform"]] if entry.get("transform") else None
    seed = int(web["seed"]) + int.from_bytes(hashlib.sha256(f"long|{code}".encode()).digest()[:4], "big")
    rng = random.Random(seed)
    root = Path(__file__).resolve().parents[1]
    excluded = {line.strip() for name in web.get("exclude_hash_files", [])
                for line in (root / name).read_text(encoding="utf-8").splitlines() if len(line.strip()) == 64}
    reasons: Counter = Counter()
    stream = english_documents(long, seed) if code == ENGLISH else documents(code, web["dataset"], web["dataset_revision"], seed)
    kept, seen, read = [], set(), 0
    started = time.perf_counter()
    for filename, row in stream:
        if read >= int(long["max_documents"]) or len(kept) >= wanted * 1.1:
            break
        read += 1
        score = row.get("language_score")
        if score is not None and score < float(web["fineweb2_min_language_score"]):
            reasons["document_language_score"] += 1
            continue
        usable = []
        for sentence in split_sentences(row.get("text"))[:200]:
            sentence = transform(sentence) if transform else sentence
            good = (sentence is not None and plausible_sentence(sentence, 10, int(high))
                    and normalized_hash(sentence) not in excluded and screen_text(sentence).accepted)
            usable.append(sentence if good else None)
        options = runs(usable, low, high, int(long["min_sentences"]))
        if not options:
            reasons["no_passage"] += 1
            continue
        rng.shuffle(options)
        for sentences in options[:3]:
            text = " ".join(sentences) if code[-4:] != "Hani" else "".join(sentences)
            digest = normalized_hash(text)
            long_enough = [s for s in sentences if len(s) / unit >= float(long["check_sentences_from"])]
            answers = lid.predict([text, *long_enough])
            if digest in seen:
                reasons["duplicate"] += 1
            elif not has_required_marker(text, entry["require_any"]):
                reasons["missing_required_marker"] += 1
            elif not screen_text(text).accepted:
                reasons["privacy"] += 1
            elif answers[0][0] != expected or answers[0][1] < float(long["min_probability"]):
                reasons["glotlid_passage"] += 1
            elif any(label != expected for label, _ in answers[1:]):
                reasons["glotlid_sentence"] += 1
            else:
                seen.add(digest)
                document = str(row.get("id") or row.get("url") or f"{filename}:{read}")
                kept.append({"sentence": text, "digest": digest, "document": document})
                reasons["accepted"] += 1
                break
    if code != ENGLISH:
        kept = drop_plain(code, kept, config, reasons)
    kept = kept[:wanted]
    prefix = "fineweb" if code == ENGLISH else f"oos:{code}"
    rows = [{"sentence": k["sentence"], "id": f"{prefix}:long-{k['digest'][:24]}", "code": code,
             # As in the published sets, so a page falls in the same split there and here.
             "group_id": f"{code}:{k['document']}",
             "source": "fineweb" if code == ENGLISH else f"fineweb2:{code}"} for k in kept]
    out.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), out / f"{code}.parquet", compression="zstd")
    report = {"language": code, "rows": len(rows), "wanted": wanted, "documents_read": read, "reasons": dict(reasons),
              "seconds": round(time.perf_counter() - started, 1), "sha256": sha256(out / f"{code}.parquet")}
    (out / f"{code}.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"{code}: {len(rows)}/{wanted} passages from {read} pages in {report['seconds']} s", flush=True)
    return report


def cmd_acquire(args):
    config, lengths = load_config(args.config), load_lengths(args.lengths)
    codes = args.languages or chunk([ENGLISH, *sorted(config["languages"])], args.chunk)
    settings = config["acquisition"]
    lid = GlotLID(settings["glotlid_repo"], settings["glotlid_file"], settings["glotlid_revision"])
    failed = []
    for code in codes:
        try:
            acquire(code, config, lengths, lid, args.out)
        except Exception as error:  # one unreachable language must not lose the chunk
            failed.append(code)
            print(f"{code}: FAILED {type(error).__name__}: {error}", flush=True)
    if failed and len(failed) == len(codes):
        raise SystemExit("every language failed")


def cmd_bundle(args):
    args.out.mkdir(parents=True, exist_ok=True)
    reports = {}
    for path in sorted(p for folder in args.inputs for p in Path(folder).glob("*.json")):
        report = json.loads(path.read_text(encoding="utf-8"))
        source = path.with_suffix(".parquet")
        if sha256(source) != report["sha256"]:
            raise SystemExit(f"{report['language']}: Parquet does not match its report")
        (args.out / source.name).write_bytes(source.read_bytes())
        reports[report["language"]] = report
    missing = sorted({ENGLISH, *load_config(args.config)["languages"]} - set(reports))
    manifest = {"rows": sum(r["rows"] for r in reports.values()), "missing": missing, "languages": dict(sorted(reports.items()))}
    (args.out / "long-texts-manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    short = {c: f"{r['rows']}/{r['wanted']}" for c, r in reports.items() if r["rows"] < r["wanted"]}
    print(json.dumps({"rows": manifest["rows"], "languages": len(reports), "missing": missing, "short": short}))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", help="Default: config/out-of-scope.toml")
    parser.add_argument("--lengths", type=Path, help="Default: config/text-lengths.toml")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("acquire")
    one.add_argument("--languages", nargs="*")
    one.add_argument("--chunk", help="i/n: every n-th language starting at i")
    one.add_argument("--out", type=Path, required=True)
    one.set_defaults(func=cmd_acquire)
    two = sub.add_parser("bundle")
    two.add_argument("--inputs", nargs="+", required=True)
    two.add_argument("--out", type=Path, required=True)
    two.set_defaults(func=cmd_bundle)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
