from statistics import mean
from pathlib import Path
import subprocess
import sys

import torch

from scripts.check_sentence_boundaries import (
    capitalization_status,
    punctuation_status,
)
from scripts.merge_jql_ratings import quantile_normalize


def test_capitalization_unicode_and_caseless_languages():
    assert capitalization_status("«Été magnifique.»", "fr") == "pass"
    assert capitalization_status("«été magnifique.»", "fr") == "fail"
    assert capitalization_status("مرحبا بالعالم؟", "ar") == "not_applicable"
    assert capitalization_status("你好。", "zh") == "not_applicable"


def test_terminal_punctuation_with_closing_quotes():
    assert punctuation_status("A complete sentence.") == "pass"
    assert punctuation_status("«Une phrase complète !»") == "pass"
    assert punctuation_status("A sentence fragment") == "fail"
    assert punctuation_status("A Greek question;") == "fail"


def test_quantile_normalization_is_monotonic_and_tie_safe():
    result = quantile_normalize([10.0, 20.0, 20.0, 40.0])
    assert result[0] < result[1] == result[2] < result[3]
    assert abs(mean(result)) < 1e-12


def test_final_30k_selection_is_fail_closed_until_user_approval():
    script = Path(__file__).resolve().parents[1] / "scripts" / "select_jql_consensus.py"
    result = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "FINAL SELECTION DISABLED BY CONTRACT" in result.stderr


def test_cpu_bfloat16_regression_head_operations_are_supported():
    head = torch.nn.Sequential(
        torch.nn.Linear(768, 1000),
        torch.nn.ReLU(),
        torch.nn.Linear(1000, 1),
    ).to(dtype=torch.bfloat16)
    embeddings = torch.randn(2, 768, dtype=torch.bfloat16)
    scores = head(embeddings)
    assert scores.dtype == torch.bfloat16
    assert scores.shape == (2, 1)



def test_jql_scoring_invocation_cannot_overrun_job_upload_budget():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/score-jql-assessment.yml").read_text(encoding="utf-8")
    scorer = (root / "scripts/score_jql_parquet.py").read_text(encoding="utf-8")
    score_job = workflow.split("\n  score:\n", 1)[1]
    assert score_job.index("Start the shard work-budget clock before setup") < score_job.index("actions/checkout@v4")
    assert 'JQL_JOB_STARTED_EPOCH: ${{ steps.job_clock.outputs.started_epoch }}' in score_job
    assert 'elapsed=$((now - JQL_JOB_STARTED_EPOCH))' in score_job
    assert 'invocation_budget=$((remaining - 60))' in workflow
    assert '--max-runtime-seconds "$invocation_budget"' in workflow
    assert 'process_started = time.monotonic()' in scorer
    assert 'runtime_limit_reached' in scorer
    assert 'args.max_seconds' in scorer



def test_jql_jobs_use_current_scoring_code_but_exact_source_run_config():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/score-jql-assessment.yml").read_text(encoding="utf-8")
    assert "code_sha: ${{ github.sha }}" in workflow
    assert workflow.count("ref: ${{ needs.prepare.outputs.code_sha }}") == 2
    assert "source_sha: ${{ steps.source.outputs.head_sha }}" in workflow
    assert workflow.count('git show "$SOURCE_SHA:$CONFIG_PATH" > "$CONFIG_PATH"') == 2
    assert 'git show "$SOURCE_SHA:$config_path" > "$config_path"' in workflow
    assert "ref: ${{ steps.source.outputs.head_sha }}" not in workflow



def test_downstream_jql_jobs_delete_decrypted_text_after_upload():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/score-jql-assessment.yml").read_text(encoding="utf-8")
    assert "Remove plaintext assessment workspaces" in workflow
    assert "rm -rf source stage jql-work quality jql-shards.bin" in workflow
    assert "Remove plaintext shard workspace" in workflow
    assert "rm -rf jql-work encrypted previous ratings" in workflow
    assert "Remove plaintext scoring and merge workspaces" in workflow
    assert "rm -rf jql-work encrypted ratings quality results result-work jql-pruned-pool.bin" in workflow



def test_slow_shard_watchdog_is_enabled_at_two_rows_per_second_in_both_profiles():
    root = Path(__file__).resolve().parents[1]
    for name in ("langid32-debug.toml", "langid32.toml"):
        config = (root / "config" / name).read_text(encoding="utf-8")
        assert "slow_shard_reference_rows_per_second = 20.0" in config
        assert "slow_shard_min_fraction = 0.10" in config
        assert "slow_shard_window_seconds = 60" in config
        assert "slow_shard_consecutive_windows = 2" in config
    scorer = (root / "scripts/score_jql_parquet.py").read_text(encoding="utf-8")
    assert "SLOW_SHARD_WATCHDOG" in scorer
    assert "SLOW_SHARD_ABORT" in scorer
    assert "os.fsync(stream.fileno())" in scorer



def test_watchdog_limits_come_from_scoring_revision_and_are_passed_explicitly():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/score-jql-assessment.yml").read_text(encoding="utf-8")
    assert 'git show "$CODE_SHA:$CONFIG_PATH" > watchdog-config.toml' in workflow
    assert 'watchdog_reference: ${{ steps.watchdog.outputs.reference }}' in workflow
    assert '--slow-shard-reference-rows-per-second "$JQL_SLOW_SHARD_REFERENCE"' in workflow
    assert '--slow-shard-min-fraction "$JQL_SLOW_SHARD_FRACTION"' in workflow
    assert '--slow-shard-window-seconds "$JQL_SLOW_SHARD_WINDOW_SECONDS"' in workflow
    assert '--slow-shard-consecutive-windows "$JQL_SLOW_SHARD_CONSECUTIVE_WINDOWS"' in workflow


def test_jql_scorer_emits_privacy_safe_batch_and_minute_resource_telemetry():
    root = Path(__file__).resolve().parents[1]
    scorer = (root / "scripts/score_jql_parquet.py").read_text(encoding="utf-8")
    assert '"event": "JQL_BATCH_METRICS"' in scorer
    assert '"token_length_min"' in scorer
    assert '"token_length_median"' in scorer
    assert '"token_length_max"' in scorer
    assert '"tokenization_seconds"' in scorer
    assert '"inference_seconds"' in scorer
    assert '"event": "JQL_RESOURCE_SAMPLE"' in scorer
    assert "time.sleep(60)" in scorer
    assert '"process_cpu_seconds"' in scorer
    assert '"process_rss_kib"' in scorer
    assert '"system_mem_available_bytes"' in scorer
    assert '"output_volume_free_bytes"' in scorer



def test_slow_jql_batches_log_unique_full_sentence_records():
    root = Path(__file__).resolve().parents[1]
    scorer = (root / "scripts/score_jql_parquet.py").read_text(encoding="utf-8")
    assert "slow_sentence_log_threshold = 10.0" in scorer
    assert "batch_rows_per_second < slow_sentence_log_threshold" in scorer
    assert '"event": "JQL_SLOW_SENTENCE"' in scorer
    assert '"row_id": row_id' in scorer
    assert '"sentence_sha256"' in scorer
    assert '"sentence": sentence' in scorer
    assert "logged_slow_sentence_ids" in scorer
    assert 'slow_sentence_path.open("a", encoding="utf-8")' in scorer
    assert "os.fsync(slow_stream.fileno())" in scorer
