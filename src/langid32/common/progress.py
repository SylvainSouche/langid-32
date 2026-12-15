"""Low-noise progress and stall reporting for long downloads in GitHub Actions logs.

GitHub Actions has no central log service; each job's log, streamed live on the run page,
is the only place to watch a running job. A heartbeat prints one line every
`interval` seconds (default 2 minutes) and, as soon as the measured quantity has not
grown for `stall` seconds (default 60), a stall warning. While stalled it repeats the
warning every `interval`; when data flows again it prints how long the stall lasted.
The first stall of each heartbeat is also raised as a GitHub warning annotation, so it
shows on the run summary page.

    with Heartbeat("ParlaMint-SI.tgz", probe=lambda: state["bytes"], total=expected):
        ...  # download

`probe` returns a monotonic count (bytes written, a cache folder's size, rows read).
Only names, sizes, rates and durations are printed, never content.
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Callable

INTERVAL_SECONDS = 120
STALL_SECONDS = 60


def human_bytes(value: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(value) < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{value:.1f} GB"


def human_seconds(seconds: float) -> str:
    seconds = int(round(seconds))
    if seconds < 60:
        return f"{seconds}s"
    minutes, seconds = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m{seconds:02d}"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h{minutes:02d}"


def folder_size(path: str | Path) -> int:
    """Total size of the files under a folder (an HF cache, a partial download)."""
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass
    return total


class Heartbeat:
    def __init__(self, label: str, probe: Callable[[], int], *, total: int | None = None,
                 unit: str = "bytes", interval: float | None = None, stall: float | None = None,
                 tick: float = 5.0, emit: Callable[[str], None] | None = None,
                 clock: Callable[[], float] = time.monotonic):
        self.label, self.probe, self.total, self.unit = label, probe, total, unit
        self.interval = float(interval if interval is not None else INTERVAL_SECONDS)
        self.stall = float(stall if stall is not None else STALL_SECONDS)
        self.tick = tick
        self.emit = emit or (lambda line: print(line, flush=True))
        self.clock = clock
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.stalls = 0
        self.longest_stall = 0.0

    def fmt(self, value: float) -> str:
        return human_bytes(value) if self.unit == "bytes" else f"{int(value):,} {self.unit}"

    def start(self):
        now = self.clock()
        self.started = now
        self.last_value = self._read()
        self.last_change = now
        self.last_report = now
        self.report_value = self.last_value
        self.stalled_since: float | None = None
        self.last_stall_report = 0.0
        self._thread = threading.Thread(target=self._run, name=f"heartbeat:{self.label}", daemon=True)
        self._thread.start()
        return self

    def _read(self) -> int:
        try:
            return int(self.probe())
        except Exception:
            return self.last_value if hasattr(self, "last_value") else 0

    def check(self):
        """One watchdog step; the thread calls this every `tick` seconds."""
        now = self.clock()
        value = self._read()
        if value != self.last_value:
            if self.stalled_since is not None:
                lasted = now - self.stalled_since
                self.longest_stall = max(self.longest_stall, lasted)
                self.emit(f"[progress] {self.label}: data flowing again after a {human_seconds(lasted)} stall")
                self.stalled_since = None
                # Measure the next rate from here, not across the stall.
                self.last_report, self.report_value = now, value
            self.last_value, self.last_change = value, now
        elif now - self.last_change >= self.stall:
            if self.stalled_since is None:
                self.stalled_since = self.last_change
                self.stalls += 1
                self.last_stall_report = now
                message = (f"{self.label}: no new {self.unit} for {human_seconds(now - self.last_change)} "
                           f"(at {self.fmt(value)})")
                self.emit(f"[progress] STALL {message}")
                if self.stalls == 1 and os.environ.get("GITHUB_ACTIONS") == "true":
                    self.emit(f"::warning title=Download stall::{message}")
            elif now - self.last_stall_report >= self.interval:
                self.last_stall_report = now
                self.emit(f"[progress] STALL {self.label}: still no new {self.unit} after "
                          f"{human_seconds(now - self.last_change)} (at {self.fmt(value)})")
        if now - self.last_report >= self.interval and self.stalled_since is None:
            window = now - self.last_report
            rate = (value - self.report_value) / window if window > 0 else 0.0
            elapsed = now - self.started
            line = f"[progress] {self.label}: {self.fmt(value)}"
            if self.total:
                line += f" of {self.fmt(self.total)} ({100 * value / self.total:.0f}%)"
            rate_text = f"{human_bytes(rate)}/s" if self.unit == "bytes" else f"{rate:,.0f} {self.unit}/s"
            line += f", {rate_text} over the last {human_seconds(window)}, {human_seconds(elapsed)} elapsed"
            if self.total and rate > 0 and value < self.total:
                line += f", ~{human_seconds((self.total - value) / rate)} left"
            self.emit(line)
            self.last_report, self.report_value = now, value

    def _run(self):
        while not self._stop.wait(self.tick):
            self.check()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=self.tick + 1)
        if self.stalled_since is not None:
            self.longest_stall = max(self.longest_stall, self.clock() - self.stalled_since)

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()
        return False
