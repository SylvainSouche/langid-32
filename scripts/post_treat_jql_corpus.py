#!/usr/bin/env python3
"""Remove privacy-sensitive complete sentence rows from selected language Parquets."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

# A handle/email-like token: @ followed by at least two permitted characters.
AT_ID = re.compile(r"@[A-Za-z0-9_-]{2,}")
FOUR_DIGITS = re.compile(r"\d{4,}")
# Phone-like runs, allowing common international and domestic separators.
PHONE = re.compile(r"(?<![A-Za-z0-9])\+?\d[\d\s()./-]{5,}\d(?![A-Za-z0-9])")
# Postal formats not necessarily containing four consecutive digits (e.g. UK postcodes).
POSTAL = re.compile(
    r"(?i)(?<![A-Z0-9])(?:"
    r"[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}|"
    r"\d{5}(?:-\d{4})?|"
    r"[A-Z]\d[A-Z]\s*\d[A-Z]\d|"
    r"\d{3}-\d{4}|"
    r"[A-Z]{1,2}\d{1,2}\s*\d{1,2}[A-Z]{1,2}"
    r")(?![A-Z0-9])"
)


def reasons(text: str) -> tuple[str, ...]:
    value = str(text or "")
    found = []
    if AT_ID.search(value):
        found.append("at_handle_or_email")
    if FOUR_DIGITS.search(value):
        found.append("four_or_more_consecutive_digits")
    if PHONE.search(value):
        digits = re.sub(r"\D", "", PHONE.search(value).group())
        if len(digits) >= 7:
            found.append("phone_number")
    if POSTAL.search(value):
        found.append("postal_code")
    return tuple(found)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def process(input_dir: Path, output_dir: Path, exclude_ids: set[str] | None = None) -> dict:
    exclude_ids = exclude_ids or set()
    import pyarrow as pa

    files = sorted(input_dir.glob("*.parquet"))
    if not files:
        raise SystemExit(f"No language Parquet files in {input_dir}")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise SystemExit(f"Output directory must be empty: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    languages = {}
    total_in = total_out = 0
    for source in files:
        table = pq.read_table(source)
        if "sentence" not in table.column_names or "id" not in table.column_names:
            raise SystemExit(f"{source.name}: expected sentence and id columns")
        sentences = table["sentence"].to_pylist()
        keep = []
        counts: Counter[str] = Counter()
        row_ids = table["id"].to_pylist()
        for index, sentence in enumerate(sentences):
            matched = reasons(sentence)
            if str(row_ids[index]) in exclude_ids:
                matched = tuple(sorted(set(matched) | {"manual_review_exclusion"}))
            if matched:
                counts.update(matched)
            else:
                keep.append(index)
        filtered = table.take(pa.array(keep, type=pa.int64()))
        target = output_dir / source.name
        pq.write_table(filtered, target, compression="zstd")
        ids = table["id"].to_pylist()
        keep_set = set(keep)
        removed_ids = [str(ids[i]) for i in range(len(ids)) if i not in keep_set]
        entry = {
            "file": source.name,
            "input_rows": table.num_rows,
            "removed_rows": table.num_rows - filtered.num_rows,
            "output_rows": filtered.num_rows,
            "rejection_counts_by_reason": dict(sorted(counts.items())),
            "removed_ids": removed_ids,
            "output_sha256": sha256(target),
        }
        languages[source.stem] = entry
        total_in += table.num_rows
        total_out += filtered.num_rows
    manifest = {
        "policy": {
            "at_token": "@ followed by at least two characters from [A-Za-z0-9_-]",
            "numeric_run": "four or more consecutive digits",
            "phone": "phone-like numeric run containing at least seven digits",
            "postal_code": "common international postal-code formats",
            "action": "remove the entire sentence row; never truncate or redact",
        },
        "language_count": len(languages),
        "input_rows": total_in,
        "removed_rows": total_in - total_out,
        "output_rows": total_out,
        "languages": languages,
    }
    (output_dir / "post-treatment-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--exclude-ids-file", type=Path)
    args = parser.parse_args()
    exclude_ids = set()
    if args.exclude_ids_file:
        payload = json.loads(args.exclude_ids_file.read_text(encoding="utf-8"))
        exclude_ids = set(payload["row_ids"])
    result = process(args.input_dir, args.output_dir, exclude_ids)
    print(json.dumps({k: result[k] for k in ("language_count", "input_rows", "removed_rows", "output_rows")}, indent=2))


if __name__ == "__main__":
    main()
