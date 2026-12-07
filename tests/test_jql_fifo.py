from __future__ import annotations

from scripts import jql_queue_worker as queue
import pytest


@pytest.fixture(autouse=True)
def configure_queue_globals(monkeypatch):
    monkeypatch.setattr(queue, "BATCH_SIZE", 1, raising=False)
    monkeypatch.setattr(queue, "LEASE_SECONDS", 3600, raising=False)
    monkeypatch.setattr(queue, "CAS_RETRIES", 180, raising=False)
    monkeypatch.setattr(queue, "MAX_ATTEMPTS", 3, raising=False)
    monkeypatch.setattr(queue, "BATCH_WORK_BUDGET_SECONDS", 21000, raising=False)


def _memory_mutate(state):
    def mutate(_repo, _branch, _token, _run_id, operation):
        changed, result = operation(state)
        return result
    return mutate


def test_jql_queue_claims_batches_in_fifo_order_without_overlap(monkeypatch):
    state = {
        "run_id": "run-1",
        "total_shards": 40,
        "claims": {},
        "completed": {},
        "failed": {},
        "attempts": {},
    }
    monkeypatch.setattr(queue, "mutate", _memory_mutate(state))

    status1, batch1, _ = queue.claim_batch("repo", "main", "token", "run-1", "worker-a")
    status2, batch2, _ = queue.claim_batch("repo", "main", "token", "run-1", "worker-b")

    assert status1 == status2 == "claimed"
    assert [shard for shard, _, _ in batch1] == [0]
    assert [shard for shard, _, _ in batch2] == [1]
    assert set(shard for shard, _, _ in batch1).isdisjoint(shard for shard, _, _ in batch2)
    assert len(state["claims"]) == 2


def test_jql_queue_releases_failed_batch_for_fresh_runner(monkeypatch):
    state = {
        "run_id": "run-2",
        "total_shards": 2,
        "claims": {},
        "completed": {},
        "failed": {},
        "attempts": {},
    }
    monkeypatch.setattr(queue, "mutate", _memory_mutate(state))

    status, batch, _ = queue.claim_batch("repo", "main", "token", "run-2", "worker-a")
    assert status == "claimed"
    queue.finish_batch(
        "repo", "main", "token", "run-2", "worker-a",
        [{"shard": shard, "ok": False, "claim_token": claim_token, "reason": "watchdog"} for shard, _, claim_token in batch],
    )
    assert not state["claims"]
    assert not state["failed"]

    status, retry, _ = queue.claim_batch("repo", "main", "token", "run-2", "worker-b")
    assert status == "claimed"
    assert [shard for shard, _, _ in retry] == [0]
    assert all(attempt == 2 for _, attempt, _ in retry)


def test_jql_queue_marks_third_failed_attempt_terminal(monkeypatch):
    state = {
        "run_id": "run-3",
        "total_shards": 1,
        "claims": {},
        "completed": {},
        "failed": {},
        "attempts": {},
    }
    monkeypatch.setattr(queue, "mutate", _memory_mutate(state))

    for worker in ("worker-a", "worker-b", "worker-c"):
        status, batch, _ = queue.claim_batch("repo", "main", "token", "run-3", worker)
        assert status == "claimed"
        queue.finish_batch(
            "repo", "main", "token", "run-3", worker,
            [{"shard": 0, "ok": False, "claim_token": batch[0][2], "reason": "test failure"}],
        )

    assert "0" in state["failed"]
    status, batch, _ = queue.claim_batch("repo", "main", "token", "run-3", "worker-d")
    assert status == "done"
    assert batch == []


def test_stale_claim_token_cannot_renew_or_finish_reclaimed_shard(monkeypatch):
    state = {
        "run_id": "run-fence", "total_shards": 1,
        "claims": {}, "completed": {}, "failed": {}, "attempts": {},
    }
    monkeypatch.setattr(queue, "mutate", _memory_mutate(state))
    _, first, _ = queue.claim_batch("repo", "main", "token", "run-fence", "worker-a")
    stale_token = first[0][2]
    state["claims"]["0"]["expires_at"] = 0
    _, second, _ = queue.claim_batch("repo", "main", "token", "run-fence", "worker-b")
    fresh_token = second[0][2]
    assert fresh_token != stale_token

    with pytest.raises(RuntimeError, match="fencing token"):
        queue.renew_claim("repo", "main", "token", "run-fence", "worker-a", 0, stale_token)
    with pytest.raises(RuntimeError, match="fencing token"):
        queue.finish_batch("repo", "main", "token", "run-fence", "worker-a", [
            {"shard": 0, "ok": True, "claim_token": stale_token, "reason": "stale"}
        ])
    assert "0" not in state["completed"]
    assert state["claims"]["0"]["claim_token"] == fresh_token


def test_successful_queue_completion_records_the_accepted_fencing_token(monkeypatch):
    state = {
        "run_id": "run-accepted", "total_shards": 1,
        "claims": {}, "completed": {}, "failed": {}, "attempts": {},
    }
    monkeypatch.setattr(queue, "mutate", _memory_mutate(state))
    _, batch, _ = queue.claim_batch("repo", "main", "token", "run-accepted", "worker-a")
    claim_token = batch[0][2]
    queue.finish_batch("repo", "main", "token", "run-accepted", "worker-a", [
        {"shard": 0, "ok": True, "claim_token": claim_token, "reason": ""},
    ])
    assert state["completed"]["0"]["claim_token"] == claim_token
    assert "0" not in state["claims"]


def test_jql_batch_scores_combined_input_then_splits_verified_shard_manifests(tmp_path, monkeypatch):
    import csv
    import hashlib
    import json
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    import pyarrow as pa
    import pyarrow.parquet as pq

    from scripts import score_jql_batch

    shards_dir = tmp_path / "shards"
    output_dir = tmp_path / "worker-output"
    shards_dir.mkdir()
    for shard_index in range(2):
        table = pa.table({
            "id": [f"id-{shard_index}-0", f"id-{shard_index}-1"],
            "lang": ["en", "fr"],
            "sentence": [f"Sentence {shard_index} one.", f"Sentence {shard_index} two."],
        })
        pq.write_table(table, shards_dir / f"shard-{shard_index:02d}.parquet")

    def fake_scorer(command, check=False):
        input_path = Path(command[command.index("--input") + 1])
        output_path = Path(command[command.index("--output") + 1])
        table = pq.read_table(input_path)
        with output_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["id", "language", "ratings"])
            writer.writeheader()
            columns = table.to_pydict()
            for row_id, language in zip(columns["id"], columns["lang"]):
                writer.writerow({
                    "id": row_id,
                    "language": language,
                    "ratings": json.dumps({"gemma": 1.0, "mistral": 2.0, "llama": 3.0}),
                })
        manifest = {
            "pipeline_source_sha": "f" * 40,
            "pipeline_source_run_id": "123456",
            "models": {"embedder_revision_resolved": "a" * 40, "head_revision_resolved": "b" * 40},
            "head_checkpoint_sha256": {"gemma": "c" * 64, "mistral": "d" * 64, "llama": "e" * 64},
            "scoring": {"judges": ["gemma", "mistral", "llama"], "dtype": "bfloat16"},
            "runtime": {"python_version": "3.11.9", "torch_version": "2.6.0+cpu"},
        }
        output_path.with_suffix(output_path.suffix + ".manifest.json").write_text(json.dumps(manifest))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(score_jql_batch.subprocess, "run", fake_scorer)
    monkeypatch.setattr(sys, "argv", [
        "score_jql_batch.py",
        "--shards-dir", str(shards_dir),
        "--shard-ids", "0,1",
        "--output-dir", str(output_dir),
        "--config", str(tmp_path / "config.toml"),
        "--worker-tag", "3",
        "--claim-token", "claim-test-0001",
        "--max-seconds", "3600",
        "--torch-threads", "4",
        "--work-budget-seconds", "21000",
        "--watchdog-reference", "20",
        "--watchdog-fraction", "0.1",
        "--watchdog-window-seconds", "60",
        "--watchdog-consecutive-windows", "2",
    ])

    assert score_jql_batch.main() == 0
    staged = output_dir / "_staging" / "batch-000-001-worker-3"
    for shard_index in range(2):
        ratings_path = staged / f"shard-{shard_index:02d}.csv"
        manifest_path = staged / f"shard-{shard_index:02d}.csv.manifest.json"
        with ratings_path.open(encoding="utf-8", newline="") as stream:
            assert len(list(csv.DictReader(stream))) == 2
        manifest = json.loads(manifest_path.read_text())
        input_path = shards_dir / f"shard-{shard_index:02d}.parquet"
        assert manifest["input_file"] == input_path.name
        assert manifest["shard_index"] == shard_index
        assert manifest["claim_token"] == "claim-test-0001"
        assert manifest["input_sha256"] == hashlib.sha256(input_path.read_bytes()).hexdigest()
        assert manifest["input_rows"] == manifest["scored_rows"] == 2
    assert not list((output_dir / "_work").rglob("batch-input.parquet"))


def test_github_request_retries_transient_server_errors(monkeypatch):
    import io
    import urllib.error

    calls = []

    class Response(io.BytesIO):
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def urlopen(req, timeout):
        calls.append(req.full_url)
        if len(calls) == 1:
            raise urllib.error.HTTPError(req.full_url, 502, "Bad Gateway", {}, io.BytesIO(b"bad gateway"))
        if len(calls) == 2:
            raise urllib.error.URLError("connection reset")
        return Response(b'{"ok": true}')

    monkeypatch.setattr(queue.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(queue.time, "sleep", lambda _seconds: None)
    assert queue.request("GET", "/x", "token") == (200, {"ok": True})
    assert len(calls) == 3


def test_github_request_still_returns_conflicts(monkeypatch):
    import io
    import urllib.error

    def urlopen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 409, "Conflict", {}, io.BytesIO(b"sha mismatch"))

    monkeypatch.setattr(queue.urllib.request, "urlopen", urlopen)
    status, _ = queue.request("PUT", "/x", "token", {"a": 1})
    assert status == 409
