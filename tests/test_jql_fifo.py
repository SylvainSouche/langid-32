from __future__ import annotations

from scripts import jql_queue_worker as queue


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
    assert [shard for shard, _ in batch1] == list(range(16))
    assert [shard for shard, _ in batch2] == list(range(16, 32))
    assert set(shard for shard, _ in batch1).isdisjoint(shard for shard, _ in batch2)
    assert len(state["claims"]) == 32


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
        [{"shard": shard, "ok": False, "reason": "watchdog"} for shard, _ in batch],
    )
    assert not state["claims"]
    assert not state["failed"]

    status, retry, _ = queue.claim_batch("repo", "main", "token", "run-2", "worker-b")
    assert status == "claimed"
    assert [shard for shard, _ in retry] == [0, 1]
    assert all(attempt == 2 for _, attempt in retry)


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
            [{"shard": 0, "ok": False, "reason": "test failure"}],
        )

    assert "0" in state["failed"]
    status, batch, _ = queue.claim_batch("repo", "main", "token", "run-3", "worker-d")
    assert status == "done"
    assert batch == []
