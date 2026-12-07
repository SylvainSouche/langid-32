from __future__ import annotations

import io
import json
import urllib.error

import pytest

from scripts import jql_supervisor


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


def _http_error(status, message, headers=None):
    return urllib.error.HTTPError(
        url="https://api.github.com/test",
        code=status,
        msg="request failed",
        hdrs=headers or {},
        fp=io.BytesIO(json.dumps({"message": message}).encode("utf-8")),
    )


def _sequence_urlopen(responses):
    def open_next(*_args, **_kwargs):
        response = responses.pop(0)
        if isinstance(response, urllib.error.HTTPError):
            raise response
        return response
    return open_next


def test_supervisor_retries_secondary_rate_limit_403(monkeypatch):
    responses = [
        _http_error(
            403,
            "You have exceeded a secondary rate limit. Please wait.",
            {"Retry-After": "7"},
        ),
        FakeResponse({"ok": True}),
    ]
    sleeps = []
    monkeypatch.setattr(jql_supervisor.urllib.request, "urlopen", _sequence_urlopen(responses))
    monkeypatch.setattr(jql_supervisor.time, "sleep", sleeps.append)

    assert jql_supervisor.get("/test", "token") == {"ok": True}
    assert sleeps == [7.0]


def _raise_http_error():
    raise _http_error(403, "Resource not accessible by integration")


def test_supervisor_does_not_retry_permission_403(monkeypatch):
    calls = []
    monkeypatch.setattr(
        jql_supervisor.urllib.request,
        "urlopen",
        lambda *_a, **_k: (calls.append(True), _raise_http_error())[1],
    )
    monkeypatch.setattr(jql_supervisor.time, "sleep", lambda _delay: pytest.fail("must not retry"))

    with pytest.raises(RuntimeError, match="HTTP 403: Resource not accessible"):
        jql_supervisor.get("/test", "token")
    assert len(calls) == 1


def test_supervisor_retries_transient_server_error(monkeypatch):
    responses = [_http_error(503, "Service Unavailable"), FakeResponse({"ok": True})]
    sleeps = []
    monkeypatch.setattr(jql_supervisor.urllib.request, "urlopen", _sequence_urlopen(responses))
    monkeypatch.setattr(jql_supervisor.time, "sleep", sleeps.append)

    assert jql_supervisor.get("/test", "token") == {"ok": True}
    assert sleeps == [5.0]


def _raise_rate_limit():
    raise _http_error(429, "Too many requests", {"Retry-After": "30"})


def test_supervisor_retry_respects_deadline(monkeypatch):
    monkeypatch.setattr(
        jql_supervisor.urllib.request,
        "urlopen",
        lambda *_a, **_k: _raise_rate_limit(),
    )
    monkeypatch.setattr(jql_supervisor.time, "monotonic", lambda: 100.0)
    monkeypatch.setattr(jql_supervisor.time, "sleep", lambda _delay: pytest.fail("must not sleep past deadline"))

    with pytest.raises(RuntimeError, match="deadline would expire"):
        jql_supervisor.get("/test", "token", deadline=120.0)


def test_server_error_ignores_quota_reset_header(monkeypatch):
    # Every API response carries X-RateLimit-Reset; a 502 must not wait for the quota reset.
    headers = {"X-RateLimit-Reset": str(int(jql_supervisor.time.time()) + 2700), "X-RateLimit-Remaining": "4321"}
    responses = [_http_error(502, "Server Error", headers), FakeResponse({"ok": True})]
    sleeps = []
    monkeypatch.setattr(jql_supervisor.urllib.request, "urlopen", _sequence_urlopen(responses))
    monkeypatch.setattr(jql_supervisor.time, "sleep", sleeps.append)

    assert jql_supervisor.get("/test", "token") == {"ok": True}
    assert sleeps == [5.0]


def test_spent_quota_waits_for_reset(monkeypatch):
    monkeypatch.setattr(jql_supervisor.time, "time", lambda: 1000.0)
    headers = {"X-RateLimit-Reset": "1060", "X-RateLimit-Remaining": "0"}
    assert jql_supervisor._retry_delay(headers, 0) == 60.0


def _queue(completed, claims=0, run_id="77"):
    import base64
    state = {"run_id": run_id, "completed": {str(i): {} for i in range(completed)},
             "failed": {}, "claims": {f"c{i}": {"expires_at": 9e12} for i in range(claims)}}
    return {"content": base64.b64encode(json.dumps(state).encode()).decode()}


def _jobs(done):
    return {"jobs": [{"name": "JQL FIFO worker 0", "status": "completed" if done else "in_progress"}]}


def _run_main(monkeypatch, answers):
    calls = []

    def fake_get(path, token, deadline=None, fail_fast_on_server_error=False):
        calls.append(path)
        kind = "queue" if "contents" in path else "jobs"
        return answers[kind].pop(0)
    monkeypatch.setattr(jql_supervisor, "get", fake_get)
    monkeypatch.setattr(jql_supervisor.time, "sleep", lambda _s: None)
    for key, value in {"GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "77", "GH_TOKEN": "t",
                       "EXPECTED_SHARDS": "4"}.items():
        monkeypatch.setenv(key, value)
    return jql_supervisor.main(), calls


def test_queue_is_read_after_worker_status(monkeypatch):
    # Run 47815722299: the queue was read before a slow job-list request; all workers had
    # since finished and the stale queue looked unresolved. Now the queue is read afterwards.
    code, calls = _run_main(monkeypatch, {"jobs": [_jobs(True)], "queue": [_queue(4)]})
    assert code == 0
    assert "jobs" in calls[0] and "contents" in calls[1]
    assert f"per_page={jql_supervisor.JOBS_PER_PAGE}" in calls[0] and jql_supervisor.JOBS_PER_PAGE <= 50


def test_workers_done_rechecks_a_lagging_queue(monkeypatch):
    code, _ = _run_main(monkeypatch, {"jobs": [_jobs(True)], "queue": [_queue(3, claims=1), _queue(3, claims=1), _queue(4)]})
    assert code == 0


def test_workers_done_with_unresolved_shards_still_fails(monkeypatch):
    queues = [_queue(3, claims=1) for _ in range(1 + jql_supervisor.STALE_QUEUE_RECHECKS)]
    code, _ = _run_main(monkeypatch, {"jobs": [_jobs(True)], "queue": queues})
    assert code == 1


def test_job_pages_halve_after_server_error(monkeypatch):
    sizes = []
    queue_reads = [_queue(4)]

    def fake_get(path, token, deadline=None, fail_fast_on_server_error=False):
        if "contents" in path:
            return queue_reads.pop(0)
        size = int(path.split("per_page=")[1].split("&")[0])
        sizes.append(size)
        if size > 12:
            raise jql_supervisor.ServerError(502, "Server Error")
        return _jobs(True)
    monkeypatch.setattr(jql_supervisor, "get", fake_get)
    monkeypatch.setattr(jql_supervisor.time, "sleep", lambda _s: None)
    for key, value in {"GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "77", "GH_TOKEN": "t",
                       "EXPECTED_SHARDS": "4"}.items():
        monkeypatch.setenv(key, value)
    assert jql_supervisor.main() == 0
    assert sizes == [50, 25, 12]


def test_fail_fast_raises_server_error_without_sleeping(monkeypatch):
    monkeypatch.setattr(jql_supervisor.urllib.request, "urlopen",
                        _sequence_urlopen([_http_error(502, "Server Error")]))
    monkeypatch.setattr(jql_supervisor.time, "sleep", lambda _d: pytest.fail("must not sleep"))
    with pytest.raises(jql_supervisor.ServerError):
        jql_supervisor.get("/test", "token", fail_fast_on_server_error=True)
