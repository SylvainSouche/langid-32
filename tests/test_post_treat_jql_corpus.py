from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "post_treat_jql_corpus", ROOT / "scripts/post_treat_jql_corpus.py"
)
assert SPEC and SPEC.loader
POST = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(POST)


def test_requested_line_exclusion_rules():
    assert POST.reasons("Contact jane@example.org")
    assert POST.reasons("Follow @ab")
    assert not POST.reasons("Follow @a")
    assert POST.reasons("Call +33 1 42 68 53 00")
    assert POST.reasons("Postal code SW1A 1AA")
    assert POST.reasons("Founded in 2024")
    assert not POST.reasons("A sentence with only 123 digits")


def test_post_treatment_removes_whole_rows_and_keeps_ids(tmp_path):
    source = tmp_path / "source"
    target = tmp_path / "target"
    suppressed = tmp_path / "suppressed"
    source.mkdir()
    pd.DataFrame([
        {"id": "clean", "sentence": "Une phrase sans donnée numérique."},
        {"id": "email", "sentence": "Contact x@yy.example"},
        {"id": "handle", "sentence": "Compte @handle"},
        {"id": "year", "sentence": "Créé en 2025"},
        {"id": "phone", "sentence": "Appelez le 0800123456"},
    ]).to_parquet(source / "fr.parquet", index=False)

    manifest = POST.process(source, target, suppressed_output_dir=suppressed)
    result = pd.read_parquet(target / "fr.parquet")
    review = pd.read_parquet(suppressed / "fr.parquet")
    assert result["id"].tolist() == ["clean"]
    assert manifest["input_rows"] == 5
    assert manifest["removed_rows"] == 4
    assert manifest["output_rows"] == 1
    assert set(review["id"]) == {"email", "handle", "year", "phone"}
    assert review["suppression_reasons"].str.len().gt(2).all()
    assert "suppressed-rows-manifest.json" in {p.name for p in suppressed.iterdir()}
    removed = manifest["languages"]["fr"]["removed_ids"]
    assert set(removed) == {"email", "handle", "year", "phone"}
