#!/usr/bin/env python3
"""Export per-sentence provenance from the candidate checkpoint, keyed by published sentence id.

The published dataset keeps only the source family; the candidate records
(out/candidate/records.jsonl inside the encrypted `candidate-checkpoint` artifact) still carry
each sentence's provenance. This writes one row per candidate sentence:

    id, lang, source, source_variant, source_url, document_id, provenance (JSON)

`id` is computed exactly as scripts/sample_jql_assessment.py does, so it matches the `id`
column of the published Parquets (for sentences that survived selection).

Leipzig rows acquired before the inv_so fix (scripts/acquire_leipzig_balanced.py) carry the
URL of an unrelated page; they are flagged with leipzig_url_unreliable = true.

    python scripts/export_provenance.py --records out/candidate/records.jsonl \
        --output provenance-work/out/provenance.parquet [--languages hr nn nb]
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_jql_assessment import original_source_id, sentence_id  # noqa: E402

SCHEMA = pa.schema([
    ("id", pa.string()), ("lang", pa.string()), ("source", pa.string()), ("source_variant", pa.string()),
    ("source_url", pa.string()), ("document_id", pa.string()), ("leipzig_url_unreliable", pa.bool_()),
    ("provenance", pa.string()),
])
DOCUMENT_KEYS = ("source_document_id", "document_id", "numdoc_id", "source_id", "dataset_row_id", "id")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--records", type=Path, default=Path("out/candidate/records.jsonl"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--languages", nargs="*")
    args = parser.parse_args()
    wanted = set(args.languages or [])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    writer, batch, total = pq.ParquetWriter(args.output, SCHEMA, compression="zstd"), [], 0
    with args.records.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            language = str(row.get("language", "")).strip().lower()
            if wanted and language not in wanted:
                continue
            source = str(row.get("source", "")).strip()
            sentence = " ".join(unicodedata.normalize("NFC", str(row.get("text", ""))).split())
            provenance = row.get("provenance") if isinstance(row.get("provenance"), dict) else {}
            url = provenance.get("source_url") or row.get("url") or provenance.get("url") or ""
            document = next((str(provenance[k]) for k in DOCUMENT_KEYS if provenance.get(k)), "")
            batch.append({
                "id": sentence_id(language, source, sentence), "lang": language, "source": source,
                "source_variant": original_source_id(row, source), "source_url": str(url), "document_id": document,
                "leipzig_url_unreliable": source.startswith("leipzig"),
                "provenance": json.dumps(provenance, ensure_ascii=False, sort_keys=True),
            })
            if len(batch) >= 50000:
                writer.write_table(pa.Table.from_pylist(batch, schema=SCHEMA))
                total += len(batch)
                batch = []
    if batch:
        writer.write_table(pa.Table.from_pylist(batch, schema=SCHEMA))
        total += len(batch)
    writer.close()
    print(f"{total} rows -> {args.output}")


if __name__ == "__main__":
    main()
