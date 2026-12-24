import copy
from pathlib import Path

import pytest

from langid32.common.settings import load_config, validate_acquisition_policy


ROOT = Path(__file__).resolve().parents[2]


def test_central_acquisition_policy_is_six_hour_safe():
    config = load_config(ROOT / "config/langid32.toml")
    validate_acquisition_policy(config)
    execution = config["execution"]
    assert execution["acquisition_files_per_batch"] == 1
    assert execution["acquisition_max_parallel_source_tasks"] == 20
    assert execution["acquisition_global_budget_minutes"] + execution["acquisition_safety_margin_minutes"] <= 360


def test_source_family_quota_alias_is_rejected():
    config = load_config(ROOT / "config/langid32.toml")
    config = copy.deepcopy(config)
    config["acquisition"]["source_rules"]["macocu"]["quota_key"] = "macocu"
    with pytest.raises(ValueError, match="quota alias is forbidden"):
        validate_acquisition_policy(config)


def test_six_hour_budget_overrun_is_rejected():
    config = load_config(ROOT / "config/langid32.toml")
    config = copy.deepcopy(config)
    config["execution"]["acquisition_global_budget_minutes"] = 340
    with pytest.raises(ValueError, match="six-hour limit"):
        validate_acquisition_policy(config)


def test_filtering_must_precede_quota():
    config = load_config(ROOT / "config/langid32.toml")
    config = copy.deepcopy(config)
    config["acquisition"]["privacy_filter_before_quota"] = False
    with pytest.raises(ValueError, match="before quota"):
        validate_acquisition_policy(config)



def test_shared_runtime_budget_guard_respects_safety_reserve():
    import subprocess
    import sys
    script = ROOT / "ci" / "check_runtime_budget.py"
    ok = subprocess.run(
        [sys.executable, str(script), "--started-epoch", str(int(__import__("time").time()) - 60),
         "--budget-minutes", "330", "--safety-margin-minutes", "30"],
        capture_output=True, text=True,
    )
    assert ok.returncode == 0, ok.stderr
    blocked = subprocess.run(
        [sys.executable, str(script), "--started-epoch", "1000",
         "--budget-minutes", "330", "--safety-margin-minutes", "30"],
        capture_output=True, text=True,
    )
    assert blocked.returncode != 0
    assert "safety reserve" in blocked.stderr



def test_production_workflow_has_central_concurrency_and_deadline_guards():
    workflow = (ROOT / ".github/workflows/langid32-pipeline.yml").read_text()
    assert "max-parallel: ${{ fromJSON(needs.config.outputs.acquisition_max_parallel_source_tasks) }}" in workflow
    for name in ("common-voice:", "waiting-source:", "leipzig:", "tatoeba:", "dgt:", "candidate:", "jql:"):
        assert name in workflow
    assert workflow.count("Enforce shared six-hour workflow budget") == 7
    assert "needs: [config]" in workflow


def test_waiting_source_privacy_regexes_are_active():
    from corpus.acquire_waiting_sources import clean
    rules = load_config(ROOT / "config/langid32.toml")["acquisition"]["source_rules"]["waiting_sources"]
    base = "This is a sufficiently long ordinary sentence containing useful words"
    assert clean(base + " contact person@example.org", "en", rules) is None
    assert clean(base + " see https://example.org/page", "en", rules) is None
    assert clean(base + " server address 192.168.1.24", "en", rules) is None
    assert clean(base + " reference number 123456789012", "en", rules) is None


def test_common_voice_hf_acquisition_is_enabled_for_configured_locales():
    config = load_config(ROOT / "config/langid32.toml")
    rule = config["acquisition"]["source_rules"]["common_voice_v22"]
    assert rule["target"] == 20000
    assert "languages" not in rule
    assert "proposed_languages" not in rule
    assert "status" not in rule

    downloader = (ROOT / "corpus/download_common_voice_hf.py").read_text()
    assert "individual locale terms acceptance" not in downloader
    from corpus.download_common_voice_hf import LOCALES
    assert set(LOCALES) == set(config["project"]["languages"]) - {"hr"}
    assert LOCALES["zh"] == ["zh-CN", "zh-TW"]
    assert "unavailable_languages" in downloader
    curator = (ROOT / "corpus/curate_common_voice_hf.py").read_text()
    assert 'languages = tuple(cfg["project"]["languages"])' in curator
    assert "lack recorded individual terms acceptance" not in downloader
    assert 'BASE = f"https://huggingface.co/datasets/{REPO}/resolve"' in downloader

    workflow = (ROOT / ".github/workflows/langid32-pipeline.yml").read_text()
    assert "common-voice:\n    if: github.ref == 'refs/heads/main'" in workflow
    assert "if: false # Disabled until individual Common Voice locale terms" not in workflow



def test_waiting_source_metadata_follows_publisher_declarations_without_extra_holds():
    source = (ROOT / "corpus/acquire_waiting_sources.py").read_text(encoding="utf-8")
    assert '"declared_cc_by_4_0_accepted"' in source
    assert '"declared_cc_by_4_0_with_un_attribution"' in source
    assert '"declared_odc_by_1_0_attribution_required"' in source
    assert "publisher-declared CC BY-SA/GFDL terms and attribution retained" in source


def test_source_register_lists_the_sources_of_the_configuration():
    import tomllib
    sources = tomllib.loads((ROOT / "config/sources.toml").read_text(encoding="utf-8"))["source"]
    register = (ROOT / "docs/source-register.md").read_text(encoding="utf-8")
    table = register.split("## Sources in use")[1].split("##")[0]
    rows = [[cell.strip() for cell in line.strip("|").split("|")]
            for line in table.splitlines() if line.startswith("| ")][1:]
    assert [(row[0], row[3]) for row in rows] == [(source["name"], source["licence"]) for source in sources]
    assert [row[1] for row in rows] == [", ".join(f"`{kind}`" for kind in source["kinds"]) for source in sources]



def test_wait_for_new_source_threads_to_exit():
    import threading
    import time
    from corpus.acquire_waiting_sources import wait_for_new_threads_to_exit

    baseline = set(threading.enumerate())
    worker = threading.Thread(target=lambda: time.sleep(0.1), name="test-source-worker")
    worker.start()
    wait_for_new_threads_to_exit(
        baseline, timeout_seconds=2, quiet_period_seconds=0.05
    )
    assert not worker.is_alive()


def test_un_arabic_row_index_is_not_mislabelled_as_document_id():
    from corpus.acquire_waiting_sources import un_arabic_provenance

    provenance = un_arabic_provenance(
        {"text_ar": "نص عربي", "text_en": "English translation"},
        12345,
        "a" * 40,
    )
    assert provenance["source_row_index"] == 12345
    assert "source_record_id" not in provenance
    assert "source_document_id" not in provenance
    assert provenance["repo_commit"] == "a" * 40
    assert provenance["publisher_id"] == "united-nations"
    assert provenance["attribution_required"] is True



def test_acquisition_streaming_dependencies_are_config_pinned_and_used():
    config = load_config(ROOT / "config/langid32.toml")
    execution = config["execution"]
    assert execution["datasets_version"] == "3.3.2"
    assert execution["huggingface_hub_version"] == "0.26.5"
    assert execution["pyarrow_version"] == "19.0.1"

    workflow = (ROOT / ".github/workflows/langid32-pipeline.yml").read_text(encoding="utf-8")
    assert 'datasets==${{ steps.runtime.outputs.datasets_version }}' in workflow
    assert 'huggingface_hub==${{ steps.runtime.outputs.huggingface_hub_version }}' in workflow
    assert 'pyarrow==${{ steps.runtime.outputs.pyarrow_version }}' in workflow

    ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert '"datasets==3.3.2"' in ci
    assert '"huggingface_hub==0.26.5"' in ci
    assert '"pyarrow==19.0.1"' in ci



def test_no_source_has_a_configured_language_allowlist():
    config = load_config(ROOT / "config/langid32.toml")
    rules = config["acquisition"]["source_rules"]
    assert all("languages" not in rule for rule in rules.values())
    assert rules["fineweb2"]["target"] == 20000
    assert rules["leipzig_news"]["target"] == 20000
    assert rules["leipzig_wikipedia"]["target"] == 20000
    assert rules["dgt_tm_2021"]["target"] == 20000
    assert rules["fineweb"]["target"] == 20000
    for page in ("docs/source-register.md", "docs/pipeline-contract.md"):
        text = " ".join((ROOT / page).read_text(encoding="utf-8").split())
        assert "Common Voice 22" in text and "no Croatian" in text


