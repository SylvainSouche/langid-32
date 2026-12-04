from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "report_jql_medians.py"
SPEC = importlib.util.spec_from_file_location("report_jql_medians", SCRIPT)
assert SPEC and SPEC.loader
REPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPORT)


def row(language: str, source: str, offset: float = 0.0) -> dict[str, object]:
    result: dict[str, object] = {
        "lang": language,
        "source-variant": source,
        "jql_training_domain_status": "training_domain",
    }
    for index, column in enumerate(REPORT.SCORE_COLUMNS):
        result[column] = offset + index * 0.1
    return result


def test_source_descriptions_cover_registered_source_families() -> None:
    assert "FineWeb2" in REPORT.describe_source("fineweb2:fra_Latn")
    assert "Tatoeba" in REPORT.describe_source("tatoeba-cc0")
    assert "ParlaMint" in REPORT.describe_source("parlamint_is")
    assert "Official Gazette" in REPORT.describe_source("bsc_legal:dogc_ca-es.tsv")


def test_report_keeps_groups_pruned_to_zero_and_emits_strict_json(
    tmp_path: Path, monkeypatch
) -> None:
    full = tmp_path / "full.csv"
    retained = tmp_path / "retained.csv"
    output_csv = tmp_path / "report.csv"
    output_json = tmp_path / "report.json"
    output_md = tmp_path / "report.md"

    pd.DataFrame([
        row("is", "greynir_copper", 0.0),
        row("is", "greynir_copper", 0.2),
        row("is", "tatoeba-cc0", 0.4),
    ]).to_csv(full, index=False)
    pd.DataFrame([row("is", "greynir_copper", 0.2)]).to_csv(retained, index=False)

    monkeypatch.setattr(
        "sys.argv",
        [
            str(SCRIPT),
            "--full", str(full),
            "--retained", str(retained),
            "--output-csv", str(output_csv),
            "--output-json", str(output_json),
            "--output-md", str(output_md),
        ],
    )
    REPORT.main()

    payload = json.loads(
        output_json.read_text(encoding="utf-8"),
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)),
    )
    groups = {(item["language"], item["source"]): item for item in payload["groups"]}
    assert groups[("is", "greynir_copper")]["before_sentences"] == 2
    assert groups[("is", "greynir_copper")]["retained_sentences"] == 1
    assert groups[("is", "tatoeba-cc0")]["before_sentences"] == 1
    assert groups[("is", "tatoeba-cc0")]["retained_sentences"] == 0
    assert groups[("is", "tatoeba-cc0")]["jql_consensus_mean"] is None
    assert "—" in output_md.read_text(encoding="utf-8")
