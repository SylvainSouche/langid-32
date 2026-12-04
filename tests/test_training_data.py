import json
import hashlib
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from langid32.training_data import prepare, split_for

def test_split_assignment_is_deterministic():
    assert split_for("doc-1", "seed", .1, .1) == split_for("doc-1", "seed", .1, .1)

def test_prepare_requires_privacy_manifest(tmp_path):
    with pytest.raises(ValueError, match="post-treatment-manifest"):
        prepare(tmp_path, tmp_path / "out")

def test_prepare_builds_shared_splits_and_preserves_ids(tmp_path):
    from pathlib import Path
    from langid32.settings import load_config
    languages = load_config()["project"]["languages"]
    source = tmp_path / "input"
    source.mkdir()
    manifest = {"language_count": len(languages), "policy": {"action": "remove complete rows"}, "languages": {}}
    for lang in languages:
        rows = [{"sentence": f"sentence {i} for {lang}", "id": f"{lang}-{i}", "lang": lang,
                 "group_id": f"{lang}-doc-{i // 2}"} for i in range(60)]
        path = source / f"{lang}.parquet"
        pq.write_table(pa.Table.from_pylist(rows), path)
        manifest["languages"][lang] = {"file": path.name, "output_rows": len(rows), "output_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (source / "post-treatment-manifest.json").write_text(json.dumps(manifest))
    output = tmp_path / "prepared"
    result = prepare(source, output, Path("config/langid32.toml"))
    assert result["counts"]["total"] == 34 * 60
    assert all(result["counts"][name] > 0 for name in ("train", "validation", "test"))
    rows = [json.loads(line) for name in ("train", "validation", "test")
            for line in (output / f"{name}.jsonl").read_text().splitlines()]
    assert len(rows) == 34 * 60
    assert len({row["id"] for row in rows}) == len(rows)
    group_splits = {}
    for split_name in ("train", "validation", "test"):
        for line in (output / f"{split_name}.jsonl").read_text().splitlines():
            item = json.loads(line)
            lang, index = item["id"].rsplit("-", 1)
            group = f"{lang}-doc-{int(index) // 2}"
            assert group_splits.setdefault(group, split_name) == split_name
