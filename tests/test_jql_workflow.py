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


def test_selection_cli_requires_explicit_input_and_output_paths():
    script = Path(__file__).resolve().parents[1] / "scripts" / "select_jql_consensus.py"
    result = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "the following arguments are required: --consensus, --output-dir" in result.stderr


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



def test_jql_fifo_worker_pool_uses_configured_single_shard_leases():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/score-jql-assessment.yml").read_text(encoding="utf-8")
    matrix = (root / "scripts/emit_jql_matrix.py").read_text(encoding="utf-8")
    worker = (root / "scripts/jql_queue_worker.py").read_text(encoding="utf-8")
    batch = (root / "scripts/score_jql_batch.py").read_text(encoding="utf-8")
    from langid32.settings import load_config
    config = load_config(root / "config/langid32.toml")["jql"]
    assert config["logical_shards"] == 256
    assert config["matrix_cells"] == 128
    assert config["reserved_watchdog_cells"] == 4
    assert config["max_parallel_workers"] == 20
    assert config["queue_batch_size"] == 1
    assert config["queue_lease_minutes"] == 60
    assert config["queue_max_attempts"] == 3
    assert 'int(jql["logical_shards"])' in matrix
    assert 'int(jql["matrix_cells"])' in matrix
    assert 'int(jql["max_parallel_workers"])' in matrix
    assert 'BATCH_SIZE != 1' in worker
    assert 'int(jql["queue_batch_size"])' in worker
    assert "JQL_QUEUE_ALL_DONE" in worker
    assert '"claim_token": item["claim_token"]' in worker
    assert '"_published"' in worker
    assert "score_jql_batch.py" in worker
    assert "--work-budget-seconds" in worker
    assert "batch-input.parquet" in batch
    assert "score_jql_parquet.py" in batch
    assert "JQL_BATCH_COMPLETE" in batch
    assert '"claim_token": args.claim_token' in batch
    assert "Verify the shared FIFO queue completed every logical shard exactly once" in workflow
    assert "always() && needs.prepare.result == 'success' && needs.initialize.result == 'success' && needs.supervise.result == 'success'" in workflow
    assert "continue-on-error: true" in workflow.split("\n  score:\n", 1)[1].split("\n  merge:\n", 1)[0]
    assert "jql-worker-results-${{ matrix.index }}" in workflow
    assert "pattern: jql-worker-results-*" in workflow
    assert "Exclude EPYC 9V74 and preflight BF16 ISA" in workflow
    assert "Check whether an unleased JQL batch remains" in workflow
    assert "fromJSON(env.BENCHMARK_REPLICA) >= fromJSON(needs.prepare.outputs.reserved_watchdog_start)" in workflow

def test_jql_merge_validation_preserves_completed_fencing_token_records():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/score-jql-assessment.yml").read_text(encoding="utf-8")
    assert 'completed_records = state.get("completed", {})' in workflow
    assert 'completed = set(completed_records)' in workflow
    assert 'completed_records[shard].get("claim_token") != claim_token' in workflow
    assert 'completed = set(state.get("completed", {}))' not in workflow

def test_jql_scorer_retains_resumable_invocation_and_watchdog_limits():
    root = Path(__file__).resolve().parents[1]
    scorer = (root / "scripts/score_jql_parquet.py").read_text(encoding="utf-8")
    batch = (root / "scripts/score_jql_batch.py").read_text(encoding="utf-8")
    assert 'process_started = time.monotonic()' in scorer
    assert 'runtime_limit_reached' in scorer
    assert 'args.max_seconds' in scorer
    assert '--max-runtime-seconds' in batch
    assert '--slow-shard-reference-rows-per-second' in batch
    assert '--slow-shard-min-fraction' in batch
    assert '--slow-shard-window-seconds' in batch
    assert '--slow-shard-consecutive-windows' in batch



def test_jql_jobs_use_current_scoring_code_but_exact_source_run_config():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github/workflows/score-jql-assessment.yml").read_text(encoding="utf-8")
    assert "code_sha: ${{ github.sha }}" in workflow
    assert workflow.count("ref: ${{ needs.prepare.outputs.code_sha }}") == 4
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
    assert "rm -rf jql-work encrypted jql-worker-results" in workflow
    assert "Remove plaintext scoring and merge workspaces" in workflow
    assert "rm -rf jql-work encrypted ratings quality results result-work jql-pruned-pool.bin" in workflow



def test_slow_shard_watchdog_is_enabled_at_two_rows_per_second_in_both_profiles():
    root = Path(__file__).resolve().parents[1]
    for name in ("langid32-test.toml", "langid32-debug.toml", "langid32.toml"):
        config = (root / "config" / name).read_text(encoding="utf-8")
        assert "slow_shard_reference_rows_per_second = 20.0" in config
        assert "slow_shard_min_fraction = 0.10" in config
        assert "slow_shard_window_seconds = 60" in config
        assert "slow_shard_consecutive_windows = 2" in config
    scorer = (root / "scripts/score_jql_parquet.py").read_text(encoding="utf-8")
    assert "SLOW_SHARD_WATCHDOG" in scorer
    assert "SLOW_SHARD_ABORT" in scorer
    assert "os.fsync(stream.fileno())" in scorer



def test_watchdog_limits_are_loaded_from_config_and_passed_explicitly():
    root = Path(__file__).resolve().parents[1]
    worker = (root / "scripts/jql_queue_worker.py").read_text(encoding="utf-8")
    batch = (root / "scripts/score_jql_batch.py").read_text(encoding="utf-8")
    assert 'jql["slow_shard_reference_rows_per_second"]' in worker
    assert 'jql["slow_shard_min_fraction"]' in worker
    assert 'jql["slow_shard_window_seconds"]' in worker
    assert 'jql["slow_shard_consecutive_windows"]' in worker
    assert "--watchdog-reference" in worker
    assert "--watchdog-fraction" in worker
    assert "--watchdog-window-seconds" in worker
    assert "--watchdog-consecutive-windows" in worker
    assert '--slow-shard-reference-rows-per-second' in batch
    assert '--slow-shard-min-fraction' in batch
    assert '--slow-shard-window-seconds' in batch
    assert '--slow-shard-consecutive-windows' in batch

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


def test_slow_jql_batches_log_unique_full_sentences_for_rerun():
    root = Path(__file__).resolve().parents[1]
    scorer = (root / "scripts/score_jql_parquet.py").read_text(encoding="utf-8")
    assert "batch_rows_per_second < 10.0" in scorer
    assert "slow-sentences.jsonl" in scorer
    assert '"sentence": sentence' in scorer
    assert "logged_sentence_hashes" in scorer
