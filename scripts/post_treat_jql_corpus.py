#!/usr/bin/env python3
"""Remove privacy-sensitive rows and optionally preserve them in a separate review dataset."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

# "@" before a name or domain, also with a space after it ("name @ example.net").
AT_ID = re.compile(r"@ ?[A-Za-z0-9_-]{2,}")
FOUR_DIGITS = re.compile(r"\d{4,}")
PHONE = re.compile(r"(?<![A-Za-z0-9])\+?\d[\d\s()./-]{5,}\d(?![A-Za-z0-9])")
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
    phone = PHONE.search(value)
    if phone and len(re.sub(r"\D", "", phone.group())) >= 7:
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


def _require_empty(path: Path, label: str) -> None:
    if path.exists() and any(path.iterdir()):
        raise SystemExit(f"{label} directory must be empty: {path}")
    path.mkdir(parents=True, exist_ok=True)


def process(
    input_dir: Path,
    output_dir: Path,
    exclude_ids: set[str] | None = None,
    suppressed_output_dir: Path | None = None,
) -> dict:
    exclude_ids = exclude_ids or set()
    files = sorted(input_dir.glob("*.parquet"))
    if not files:
        raise SystemExit(f"No language Parquet files in {input_dir}")
    _require_empty(output_dir, "Output")
    if suppressed_output_dir is not None:
        if suppressed_output_dir.resolve() == output_dir.resolve():
            raise SystemExit("Retained and suppressed output directories must differ")
        _require_empty(suppressed_output_dir, "Suppressed output")

    languages = {}
    suppressed_languages = {}
    total_in = total_out = total_suppressed = 0
    for source in files:
        table = pq.read_table(source)
        if "sentence" not in table.column_names or "id" not in table.column_names:
            raise SystemExit(f"{source.name}: expected sentence and id columns")
        keep_indices = []
        suppressed_indices = []
        suppressed_reasons = []
        counts: Counter[str] = Counter()
        row_ids = table["id"].to_pylist()
        for index, sentence in enumerate(table["sentence"].to_pylist()):
            matched = list(reasons(sentence))
            if str(row_ids[index]) in exclude_ids:
                matched.append("manual_review_exclusion")
            matched = sorted(set(matched))
            if matched:
                suppressed_indices.append(index)
                suppressed_reasons.append(json.dumps(matched, separators=(",", ":")))
                counts.update(matched)
            else:
                keep_indices.append(index)

        filtered = table.take(pa.array(keep_indices, type=pa.int64()))
        target = output_dir / source.name
        pq.write_table(filtered, target, compression="zstd")
        removed_ids = [str(row_ids[i]) for i in suppressed_indices]
        entry = {
            "file": source.name,
            "input_rows": table.num_rows,
            "removed_rows": len(suppressed_indices),
            "output_rows": filtered.num_rows,
            "rejection_counts_by_reason": dict(sorted(counts.items())),
            "removed_ids": removed_ids,
            "output_sha256": sha256(target),
        }
        languages[source.stem] = entry
        total_in += table.num_rows
        total_out += filtered.num_rows
        total_suppressed += len(suppressed_indices)

        if suppressed_output_dir is not None:
            suppressed_table = table.take(pa.array(suppressed_indices, type=pa.int64()))
            suppressed_table = suppressed_table.append_column(
                "suppression_reasons", pa.array(suppressed_reasons, type=pa.string())
            )
            suppressed_target = suppressed_output_dir / source.name
            pq.write_table(suppressed_table, suppressed_target, compression="zstd")
            suppressed_languages[source.stem] = {
                "file": source.name,
                "rows": suppressed_table.num_rows,
                "sha256": sha256(suppressed_target),
            }

    manifest = {
        "policy": {
            "at_token": "@ followed, after at most one space, by at least two characters from [A-Za-z0-9_-]",
            "numeric_run": "four or more consecutive digits",
            "phone": "phone-like numeric run containing at least seven digits",
            "postal_code": "common international postal-code formats",
            "action": "remove the entire sentence row; never truncate or redact",
        },
        "language_count": len(languages),
        "input_rows": total_in,
        "removed_rows": total_suppressed,
        "output_rows": total_out,
        "languages": languages,
    }
    (output_dir / "post-treatment-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    )
    if suppressed_output_dir is not None:
        suppressed_manifest = {
            "purpose": "restricted manual-review copy of rows excluded from the publishable corpus",
            "warning": "May contain personal or sensitive information. Do not publish or upload to Hugging Face.",
            "language_count": len(suppressed_languages),
            "suppressed_rows": total_suppressed,
            "languages": suppressed_languages,
        }
        (suppressed_output_dir / "suppressed-rows-manifest.json").write_text(
            json.dumps(suppressed_manifest, ensure_ascii=False, indent=2) + "\n"
        )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--exclude-ids-file", type=Path)
    parser.add_argument("--suppressed-output-dir", type=Path)
    args = parser.parse_args()
    exclude_ids = set()
    if args.exclude_ids_file:
        payload = json.loads(args.exclude_ids_file.read_text(encoding="utf-8"))
        exclude_ids = set(payload["row_ids"])
    result = process(args.input_dir, args.output_dir, exclude_ids, args.suppressed_output_dir)
    print(json.dumps({k: result[k] for k in ("language_count", "input_rows", "removed_rows", "output_rows")}, indent=2))


if __name__ == "__main__":
    main()
