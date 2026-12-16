"""The card and the attribution follow the data: new counts, new sources, settings of the release."""
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "corpus/release_documents.py"


def write(path, sources):
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({"source": sources}), path)


@pytest.fixture
def published(tmp_path):
    root = tmp_path / "published"
    write(root / "data/fr.parquet", ["fineweb2"] * 1200 + ["dgt-tm-2021"] * 300)
    write(root / "extra/fr.parquet", ["fineweb2"] * 100)
    write(root / "data/hr.parquet", ["leipzig_news"] * 900)
    write(root / "out_of_scope/bos_Latn.parquet", ["fineweb2:bos_Latn"] * 40)
    config = hashlib.sha256((ROOT / "config/langid32.toml").read_bytes()).hexdigest()
    (root / "data/selection-manifest.json").write_text(json.dumps({
        "config_sha256": config, "languages": {"fr": {"selected_rows": 2000}, "hr": {"selected_rows": 950}},
        "selection": {"first_pool_per_language": 1000, "second_pool_per_language": 1000, "total_per_language": 2000,
                      "main": {"first_pool_per_language": 750, "second_pool_per_language": 750}}}))
    (root / "data/post-treatment-manifest.json").write_text(json.dumps({"input_rows": 2950, "removed_rows": 450}))
    entry = {"held_out": False, "mask": [], "near": ["hr"], "target": 50, "rows": 40, "group": "neighbour"}
    (root / "out_of_scope/out-of-scope-manifest.json").write_text(json.dumps({
        "held_out_languages": ["xho_Latn"], "masks": {"sco_Latn": ["en"]},
        "languages": {"bos_Latn": entry, "xho_Latn": dict(entry, group="distant", rows=0, held_out=True)}}))
    return root


def run(tmp_path, published, root, *extra):
    root.mkdir(exist_ok=True)
    done = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), "--published", str(published), *extra],
                          capture_output=True, text=True)
    return done, {p.name: p.read_text() for p in [root / "README.md", root / "ATTRIBUTION.md", root / "data/release-manifest.json"] if p.is_file()}


def test_wording_only_keeps_the_release_and_its_settings(tmp_path, published):
    done, files = run(tmp_path, published, tmp_path / "new", "--new", "none")
    assert done.returncode == 0, done.stderr
    assert "{{" not in files["README.md"] + files["ATTRIBUTION.md"]
    assert "release of 14 December 2026" in files["ATTRIBUTION.md"]
    assert "Sentences in another language" not in files["README.md"]        # that check came after this release
    assert "`hr` (950)" in files["README.md"]                                 # short of the 2,000 drawn
    assert "| [FineWeb-2](#fineweb-2) | `fineweb2` | all but `hr` | ODC-BY 1.0 | 1,300 |" in files["ATTRIBUTION.md"]
    assert "### Common Voice" not in files["ATTRIBUTION.md"]                  # credited only when present
    assert json.loads(files["release-manifest.json"])["languages"]["fr"]["by_kind"] == {"web": 1300, "law": 300}


def test_new_data_changes_counts_date_run_and_settings(tmp_path, published):
    root = tmp_path / "new"
    write(root / "data/fr.parquet", ["common_voice_v22"] * 77)
    for name in ("selection-manifest.json", "post-treatment-manifest.json"):
        (root / "data" / name).write_bytes((published / "data" / name).read_bytes())
    done, files = run(tmp_path, published, root, "--new", "main", "--run", "4242")
    assert done.returncode == 0, done.stderr
    assert "selection run 4242" in files["ATTRIBUTION.md"] and "77 in all" in files["ATTRIBUTION.md"]
    assert "### DGT-TM" not in files["ATTRIBUTION.md"]
    assert "### FineWeb-2" in files["ATTRIBUTION.md"]                         # still in the out-of-scope set
    assert "Sentences in another language" in files["README.md"]
    manifest = json.loads(files["release-manifest.json"])
    assert manifest["main"]["run"] == "4242" and manifest["out_of_scope"]["run"] == "48044667370"
    # The next change of wording must still describe this release.
    (published / "data/release-manifest.json").write_text(files["release-manifest.json"])
    _, again = run(tmp_path, published, tmp_path / "later", "--new", "none")
    assert "selection run 4242" in again["ATTRIBUTION.md"]


def test_a_source_without_attribution_stops_the_publication(tmp_path, published):
    write(published / "data/fr.parquet", ["new_corpus"] * 5)
    done, files = run(tmp_path, published, tmp_path / "new", "--new", "none")
    assert done.returncode != 0 and "new_corpus" in done.stderr and not files


def test_every_source_has_its_facts_and_templates_hold_no_count():
    sources = tomllib.loads((ROOT / "config/sources.toml").read_text())["source"]
    for source in sources:
        assert all(source[key].strip() for key in ("name", "licence", "notice", "details")), source["name"]
    for name in ("README", "ATTRIBUTION"):
        text = (ROOT / f"huggingface/{name}.template.md").read_text()
        history = re.sub(r"Releases before 2026-12-14.*?\n\n", "", text, flags=re.S)
        assert not re.findall(r"\b\d{1,3},\d{3}\b", history)


def test_a_fork_prints_its_own_addresses(tmp_path, published, monkeypatch):
    monkeypatch.setenv("GITHUB_REPOSITORY", "someone/languages")
    done, _ = run(tmp_path, published, tmp_path / "new", "--new", "none")
    assert done.returncode != 0 and "--contact" in done.stderr
    monkeypatch.setenv("LANGID32_CONTACT", "me@example.org")
    done, files = run(tmp_path, published, tmp_path / "new", "--new", "none")
    assert done.returncode == 0, done.stderr
    for text in (files["README.md"], files["ATTRIBUTION.md"]):
        assert "abuse@souche.fr" not in text and "me@example.org" in text
        assert text.count("SylvainSouche") == 1          # the credit to the original project


def test_a_dataset_built_in_one_go(tmp_path, published):
    import shutil
    root = tmp_path / "local"
    shutil.copytree(published, root)
    done, files = run(tmp_path, published, root, "--new", "all", "--run", "99")
    assert done.returncode == 0, done.stderr
    manifest = json.loads(files["release-manifest.json"])
    assert manifest["main"]["run"] == manifest["out_of_scope"]["run"] == "99"


def test_a_profile_without_the_language_checks_does_not_claim_them():
    import sys
    sys.path.insert(0, str(ROOT / "corpus"))
    from release_documents import settings_of
    assert settings_of("main", ROOT / "config/langid32-debug.toml", None) == {"whole_sentence_check": None}
    full = settings_of("main", ROOT / "config/langid32-40k.toml", None)
    assert full["segment_row_words"] == 10 and len(full["whole_sentence_check"]["detectors"]) == 4
