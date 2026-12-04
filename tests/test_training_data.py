import hashlib
import json

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from langid32.training_data import prepare, split_for


def test_split_assignment_is_deterministic():
    assert split_for("doc-1", "seed", .1, .1) == split_for("doc-1", "seed", .1, .1)


def test_prepare_requires_privacy_manifest(tmp_path):
    with pytest.raises(ValueError, match="post-treatment-manifest"):
        prepare(tmp_path, tmp_path / "out")


def test_builder_writes_monolingual_and_four_multilingual_parquets(tmp_path):
    from pathlib import Path
    from langid32.settings import load_config

    config = load_config()
    languages = config["project"]["languages"]
    source = tmp_path / "input"
    source.mkdir()
    manifest = {"language_count": len(languages),
                "policy": {"action": "remove complete rows"}, "languages": {}}
    for lang in languages:
        rows = [{"sentence": f"This is a sufficiently long example sentence for {lang} number {i}.",
                 "id": f"{lang}-{i}", "lang": lang,
                 "group_id": f"{lang}-doc-{i // 2}"} for i in range(100)]
        path = source / f"{lang}.parquet"
        pq.write_table(pa.Table.from_pylist(rows), path)
        manifest["languages"][lang] = {
            "file": path.name, "output_rows": len(rows),
            "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (source / "post-treatment-manifest.json").write_text(json.dumps(manifest))
    output = tmp_path / "prepared"
    result = prepare(source, output, Path("config/langid32.toml"))
    assert set(result["outputs"]) == {
        "monolingual.parquet", "multilingual_2.parquet",
        "multilingual_3.parquet", "multilingual_4.parquet",
        "multilingual_5.parquet"}
    for cardinality in (2, 3, 4, 5):
        table = pq.read_table(output / f"multilingual_{cardinality}.parquet")
        assert table.num_rows > 0
        assert set(table.column("language_count").to_pylist()) == {cardinality}
        for labels in table.column("labels").to_pylist():
            assert sum(labels) == cardinality
    monolingual = pq.read_table(output / "monolingual.parquet")
    assert set(monolingual.column("language_count").to_pylist()) == {1}
    assert all(len(row) == len(languages) for row in monolingual.column("labels").to_pylist())


def test_builder_rejects_output_directory_with_existing_files(tmp_path):
    output = tmp_path / "out"
    output.mkdir()
    (output / "keep").write_text("x")
    with pytest.raises(ValueError, match="empty"):
        prepare(tmp_path, output)
