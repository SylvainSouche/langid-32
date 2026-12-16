"""The corpus pipeline runs as a chain of GitHub Actions workflows.

Each stage starts from the previous stage's successful run (workflow_run) and can
also be started by hand (workflow_dispatch). These tests keep the chain intact
when a workflow is renamed or its trigger edited.
"""
from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"

# stage file -> file of the stage that triggers it (None: started by the guarded trigger)
CHAIN = {
    "langid32-pipeline.yml": None,
    "score-jql-assessment.yml": "langid32-pipeline.yml",
    "select-jql-language-corpus.yml": "score-jql-assessment.yml",
    "publish-jql-language-corpus-to-hf.yml": None,      # started by hand: langid32 dataset publish
    "pii-scan.yml": "publish-jql-language-corpus-to-hf.yml",
}


def load(name):
    data = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    # PyYAML reads the bare key `on` as boolean True.
    return data, data.get("on", data.get(True))


def test_each_stage_is_triggered_by_the_previous_stage():
    for name, upstream in CHAIN.items():
        _, triggers = load(name)
        if upstream is None:
            continue
        upstream_name = load(upstream)[0]["name"]
        assert triggers["workflow_run"]["workflows"] == [upstream_name], name
        assert triggers["workflow_run"]["types"] == ["completed"], name
        assert "workflow_dispatch" in triggers, name


def test_a_build_never_publishes_by_itself():
    _, triggers = load("publish-jql-language-corpus-to-hf.yml")
    assert set(triggers) == {"workflow_dispatch"}


def test_chained_jobs_only_run_after_success():
    for name, upstream in CHAIN.items():
        if upstream is None:
            continue
        data, _ = load(name)
        for job in data["jobs"].values():
            condition = job.get("if", "")
            if "workflow_run" in condition or job.get("needs") is None:
                assert "conclusion == 'success'" in condition, name


def test_no_stage_depends_on_trigger_files_or_pinned_run_ids():
    for path in WORKFLOWS.glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        assert ".trigger" not in text, path.name
        _, triggers = load(path.name)
        for spec in (triggers.get("workflow_dispatch") or {}).get("inputs", {}).values():
            default = str(spec.get("default", ""))
            assert not (default.isdigit() and len(default) >= 8), (path.name, default)


def test_training_reads_the_hugging_face_dataset():
    text = (WORKFLOWS / "train-language-id-models.yml").read_text(encoding="utf-8")
    assert "snapshot_download" in text
    assert "--input-dir hf-dataset/data" in text


def test_out_of_scope_publish_never_touches_the_34_language_files():
    main = (WORKFLOWS / "publish-jql-language-corpus-to-hf.yml").read_text(encoding="utf-8")
    oos = (WORKFLOWS / "out-of-scope-corpus.yml").read_text(encoding="utf-8")
    assert 'delete_patterns=["data/*.parquet", "extra/*.parquet"]' in main
    assert "out_of_scope" not in main
    assert 'delete_patterns=["out_of_scope/*"]' in oos
    # Kept outside data/: the main job's data/*.parquet pattern would match data/x/y.parquet.
    assert "data/out_of_scope" not in oos
    train = (WORKFLOWS / "train-language-id-models.yml").read_text(encoding="utf-8")
    assert '"out_of_scope/*"' in train and "--out-of-scope-dir hf-dataset/out_of_scope" in train
