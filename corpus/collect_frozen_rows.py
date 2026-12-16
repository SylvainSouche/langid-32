#!/usr/bin/env python3
"""Collect the validation and test sentences that are frozen but not in the published dataset.

Rounds 6 to 14 tested Bosnian and Latin-script Serbian on sentences of FineWeb-2 and
of public Leipzig archives that are not all published. So that anyone can rebuild the same tests, config/frozen-rows/ lists
their fingerprints, by language and source, without any text. This reads the sources again and writes
exactly those rows. It stops if one is missing: a frozen test is complete or it is not the test.

    list     From a local out-of-scope set, write the lists (done once).
    collect  From the lists, write <out>/<code>.parquet with the columns of the published files.
    complete Copy the published out-of-scope set and add the collected rows: the set whose
             validation and test parts are those of rounds 6 to 14.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from acquire_out_of_scope import SCHEMA, documents, leipzig_documents  # noqa: E402
from langid32.common.out_of_scope import OTHER, TRANSFORMS, load_config, normalized_hash, split_sentences  # noqa: E402
from langid32.corpus.merge import split_for  # noqa: E402

LISTS = REPO_ROOT / "config/frozen-rows"


def split_of(group_id: str, splits: dict) -> str:
    return split_for(group_id, str(splits["seed"]), float(splits["validation_fraction"]), float(splits["test_fraction"]))


def fingerprint(group_id: str, sentence: str) -> str:
    """Page and exact text: the same sentence can be on several pages, or in capitals on one of them."""
    return hashlib.sha256(f"{group_id}\0{sentence}".encode("utf-8")).hexdigest()[:24]


def read_list(path: Path) -> dict[str, set[str]]:
    """{source: fingerprints}: a line with a source name opens its fingerprints."""
    found: dict[str, set[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if ":" in line and not line.startswith("#"):
            ids = found.setdefault(line.strip(), set())
        elif line and not line.startswith("#"):
            ids.add(line.strip())
    return found


def collect(code: str, wanted: dict[str, set[str]], config: dict, pages) -> list[dict]:
    """pages(source) yields (page, sentences) in the order the rows were first drawn."""
    entry = config["languages"][code]
    transform = TRANSFORMS[entry["transform"]] if entry.get("transform") else None
    rows = []
    for source, ids in wanted.items():
        left = set(ids)
        read = 0
        for page, sentences in pages(source):
            if not left:
                break
            read += 1
            group_id = f"{code}:{page}"
            if split_of(group_id, config["splits"]) == "train":
                continue
            for sentence in sentences:
                sentence = transform(sentence) if transform else sentence
                if sentence is None or (key := fingerprint(group_id, sentence)) not in left:
                    continue
                left.discard(key)
                rows.append({"sentence": sentence, "id": f"oos:{code}:{normalized_hash(sentence)[:24]}", "lang": OTHER, "oos_language": code,
                             "group_id": group_id, "source": source, "held_out": bool(entry["held_out"]),
                             "mask": list(entry["mask"]), "glotlid_probability": None})
        if left:
            raise SystemExit(f"{code}: {len(left)} of {len(ids)} frozen sentences not found in {source}")
        print(f"{code} {source}: {len(ids)} sentences from {read} pages", flush=True)
    return sorted(rows, key=lambda r: r["id"])


def cmd_list(args):
    config = load_config(args.config)
    args.lists.mkdir(parents=True, exist_ok=True)
    for code in args.languages:
        found: dict[str, list[str]] = {}
        for row in pq.read_table(args.data / f"{code}.parquet", columns=["sentence", "group_id", "source"]).to_pylist():
            if split_of(row["group_id"], config["splits"]) != "train":
                found.setdefault(row["source"], []).append(fingerprint(row["group_id"], row["sentence"]))
        lines = [f"# Validation and test sentences of {code} frozen since round 6: start of the SHA-256 of page and text.",
                 "# Read by corpus/collect_frozen_rows.py. Do not edit."]
        for source, ids in sorted(found.items()):
            lines += [source, *sorted(ids)]
        (args.lists / f"{code}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(code, {source: len(ids) for source, ids in found.items()})


def cmd_collect(args):
    config = load_config(args.config)
    args.out.mkdir(parents=True, exist_ok=True)
    for path in sorted(args.lists.glob("*.txt")):
        code = path.stem

        def pages(source):
            settings = config["acquisition"]
            name = "fineweb2" if source.startswith("fineweb2:") else source      # as in the configuration
            seed = int(settings["seed"]) + int.from_bytes(hashlib.sha256(f"{code}|{name}".encode()).digest()[:4], "big")
            if name != "fineweb2":
                return leipzig_documents(source.removeprefix("leipzig:").split("+"), args.leipzig_cache, seed)
            return ((str(r.get("id") or r.get("url") or f"{f}:{i}"), split_sentences(r.get("text")))
                    for i, (f, r) in enumerate(documents(code, settings["dataset"], settings["dataset_revision"], seed)))

        rows = collect(code, read_list(path), config, pages)
        pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), args.out / path.with_suffix(".parquet").name, compression="zstd")


def cmd_complete(args):
    splits = load_config(args.config)["splits"]
    manifest = json.loads((args.published / "out-of-scope-manifest.json").read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    for code, entry in manifest["languages"].items():
        target = args.out / entry["file"]
        shutil.copyfile(args.published / entry["file"], target)
        extra = args.rows / f"{code}.parquet"
        if extra.is_file():
            # Published sentences outside the frozen test stay out of validation and test.
            rows = [r for r in pq.read_table(target).to_pylist() if split_of(r["group_id"], splits) == "train"]
            rows += pq.read_table(extra).to_pylist()
            rows.sort(key=lambda r: r["id"])
            pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), target, compression="zstd")
            entry |= {"rows": len(rows), "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
            print(code, len(rows), "rows")
    manifest["rows"] = sum(entry["rows"] for entry in manifest["languages"].values())
    (args.out / "out-of-scope-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, help="Default: config/out-of-scope.toml")
    parser.add_argument("--lists", type=Path, default=LISTS)
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("list")
    one.add_argument("--data", type=Path, required=True)
    one.add_argument("--languages", nargs="+", required=True)
    one.set_defaults(func=cmd_list)
    two = sub.add_parser("collect")
    two.add_argument("--out", type=Path, required=True)
    two.add_argument("--leipzig-cache", type=Path, default=Path("out/leipzig-archives"))
    two.set_defaults(func=cmd_collect)
    three = sub.add_parser("complete")
    three.add_argument("--published", type=Path, required=True, help="The published out_of_scope/ folder")
    three.add_argument("--rows", type=Path, required=True, help="Output folder of collect")
    three.add_argument("--out", type=Path, required=True)
    three.set_defaults(func=cmd_complete)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
