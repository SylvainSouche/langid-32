import importlib.util
from pathlib import Path

import pytest

from langid32.common.progress import Heartbeat, human_bytes, human_seconds


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def make(probe, **kwargs):
    clock, lines = Clock(), []
    beat = Heartbeat("file.tgz", probe, emit=lines.append, clock=clock, interval=120, stall=60, **kwargs)
    beat.start()
    beat._stop.set()  # drive check() by hand; stop the background thread
    return beat, clock, lines


def test_reports_every_interval_not_more_often():
    state = {"bytes": 0}
    beat, clock, lines = make(lambda: state["bytes"], total=100 * 1024 * 1024)
    for second in range(5, 241, 5):
        clock.now = second
        state["bytes"] += 2 * 1024 * 1024 // 10  # steady flow
        beat.check()
    progress = [line for line in lines if "STALL" not in line]
    assert len(progress) == 2  # at 120 s and 240 s
    assert "of 100.0 MB" in progress[0] and "left" in progress[0]
    assert not any("STALL" in line for line in lines)


def test_stall_is_reported_once_then_every_interval_then_recovery(monkeypatch):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    state = {"bytes": 10}
    beat, clock, lines = make(lambda: state["bytes"])
    for second in range(5, 301, 5):
        clock.now = second
        beat.check()
    stalls = [line for line in lines if "STALL" in line]
    assert stalls[0].startswith("[progress] STALL file.tgz: no new bytes for 1m00")
    assert len([line for line in stalls if "still no new" in line]) == 2  # at 180 s and 300 s
    assert sum(line.startswith("::warning") for line in lines) == 1
    clock.now = 305
    state["bytes"] = 20
    beat.check()
    assert lines[-1] == "[progress] file.tgz: data flowing again after a 5m05 stall"
    assert beat.stalls == 1 and beat.longest_stall == pytest.approx(305)


def test_no_annotation_outside_github(monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    beat, clock, lines = make(lambda: 0)
    clock.now = 61
    beat.check()
    assert lines and not any(line.startswith("::") for line in lines)


def test_formatting():
    assert human_bytes(512) == "512 B"
    assert human_bytes(3 * 1024 * 1024) == "3.0 MB"
    assert human_seconds(59) == "59s"
    assert human_seconds(125) == "2m05"
    assert human_seconds(3720) == "1h02"


def test_fetch_logs_each_failed_attempt(tmp_path, monkeypatch, capsys):
    script = Path(__file__).resolve().parents[2] / "corpus" / "acquire_waiting_sources.py"
    spec = importlib.util.spec_from_file_location("acquire_waiting_sources", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module.time, "sleep", lambda _seconds: None)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    with pytest.raises(Exception):
        # Port 9 (discard) on localhost: connection refused, no network needed.
        module.fetch("http://127.0.0.1:9/archive.tgz", tmp_path / "archive.tgz", max_attempts=2,
                     connect_timeout_seconds=2, probe_timeout_seconds=2)
    out = capsys.readouterr().out
    assert "[download] archive.tgz: attempt 1/2, connecting to 127.0.0.1" in out
    assert "attempt 1/2 failed" in out and "retrying in 3s" in out
    assert "[download] archive.tgz: giving up after 2 attempts" in out
