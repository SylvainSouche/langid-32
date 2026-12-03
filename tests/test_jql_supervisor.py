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
    monkeypatch.setattr(jql_supervisor.urllib.request, "urlopen", lambda *_a, **_k: responses.pop(0))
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
