#!/usr/bin/env python3
"""Monitor JQL shard ownership and matrix-worker completion outside the matrix."""
from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request

API = "https://api.github.com"
RETRYABLE_HTTP_STATUSES = {429, 500, 502, 503, 504}
RATE_LIMIT_MARKERS = ("rate limit", "secondary rate limit", "abuse detection")
STALE_QUEUE_RECHECKS = 4
# Job pages: each job lists its steps, and a page GitHub needs ~10 s to build comes back as
# 502 (100 per page did for a 131-job run; 50 worked). Start at JOBS_PER_PAGE, halve after a
# server error and keep the smaller size; at MIN_JOBS_PER_PAGE retry normally. Checked every
# JOBS_CHECK_SECONDS: 14 pages of 10 plus a queue read every 30 s stay near 540 requests an
# hour, under the run token's 1,000.
JOBS_PER_PAGE = 50
MIN_JOBS_PER_PAGE = 10
JOBS_CHECK_SECONDS = 120
SERVER_ERRORS = {500, 502, 503, 504}


class ServerError(RuntimeError):
    def __init__(self, status: int, message: str):
        super().__init__(f"GitHub API HTTP {status}: {message}")
        self.status = status
STALE_QUEUE_RECHECK_SECONDS = 30


def _error_message(error: urllib.error.HTTPError) -> str:
    body = error.read().decode("utf-8", errors="replace")
    try:
        payload = json.loads(body)
    except (TypeError, ValueError):
        return body.strip() or str(error.reason)
    return str(payload.get("message", body)).strip()


def _retry_delay(headers, attempt: int) -> float:
    """Seconds to wait before retrying.

    X-RateLimit-Reset is on every GitHub API response (when the hourly quota resets), so it
    only applies when that quota is actually spent (X-RateLimit-Remaining == 0). Using it for
    a 502 made the supervisor of run 47815722299 sleep 45 minutes.
    """
    retry_after = headers.get("Retry-After")
    if retry_after:
        try:
            return max(0.0, float(retry_after))
        except ValueError:
            pass
    reset = headers.get("X-RateLimit-Reset")
    if reset and headers.get("X-RateLimit-Remaining") == "0":
        try:
            return max(0.0, float(reset) - time.time())
        except ValueError:
            pass
    return float(min(5 * (2 ** min(attempt, 5)), 120))


def get(path: str, token: str, *, deadline: float | None = None, fail_fast_on_server_error: bool = False):
    """GET GitHub API data, surviving transient and rate-limit responses.

    With fail_fast_on_server_error, a 5xx raises ServerError at once so the caller can ask
    for less (a smaller page) instead of retrying the same request.
    """
    request = urllib.request.Request(
        API + path,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "langid32-jql-supervisor",
        },
    )
    attempt = 0
    while True:
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            message = _error_message(error)
            rate_limited = error.code == 403 and any(
                marker in message.lower() for marker in RATE_LIMIT_MARKERS
            )
            if error.code not in RETRYABLE_HTTP_STATUSES and not rate_limited:
                raise RuntimeError(
                    f"GitHub API request failed with HTTP {error.code}: {message}"
                ) from error
            if fail_fast_on_server_error and error.code in SERVER_ERRORS:
                raise ServerError(error.code, message) from error
            delay = _retry_delay(error.headers, attempt)
            status = error.code
        except (urllib.error.URLError, TimeoutError) as error:
            message = str(getattr(error, "reason", error))
            delay = float(min(5 * (2 ** min(attempt, 5)), 120))
            status = "network"
        if deadline is not None and time.monotonic() + delay >= deadline:
            raise RuntimeError(
                f"GitHub API remained unavailable (status {status}); "
                "supervisor deadline would expire during retry"
            )
        print(json.dumps({
            "event": "JQL_SUPERVISOR_API_RETRY",
            "status": status,
            "attempt": attempt + 1,
            "delay_seconds": delay,
            "message": message[:300],
        }, sort_keys=True), flush=True)
        time.sleep(delay)
        attempt += 1


def main() -> int:
    repo = os.environ["GITHUB_REPOSITORY"]
    run_id = os.environ["GITHUB_RUN_ID"]
    token = os.environ["GH_TOKEN"]
    expected = int(os.environ["EXPECTED_SHARDS"])
    deadline = time.monotonic() + int(os.environ.get("SUPERVISOR_TIMEOUT_MINUTES", "350")) * 60
    last_report = 0.0
    last_jobs_check = float("-inf")
    page_size = JOBS_PER_PAGE

    def list_jobs(size: int) -> tuple[list[dict], int]:
        """All jobs of the run, and the page size that worked (halved after each 5xx)."""
        while True:
            jobs, page = [], 1
            try:
                while True:
                    payload = get(
                        f"/repos/{repo}/actions/runs/{run_id}/jobs?per_page={size}&page={page}",
                        token,
                        deadline=deadline,
                        fail_fast_on_server_error=size > MIN_JOBS_PER_PAGE,
                    )
                    batch = payload.get("jobs", [])
                    jobs.extend(batch)
                    if len(batch) < size:
                        return jobs, size
                    page += 1
            except ServerError as error:
                smaller = max(MIN_JOBS_PER_PAGE, size // 2)
                print(json.dumps({"event": "JQL_SUPERVISOR_PAGE_SIZE_REDUCED", "status": error.status,
                                  "from": size, "to": smaller}, sort_keys=True), flush=True)
                size = smaller
    workers: list[dict] = []
    all_workers_done = False

    branch = os.environ.get("QUEUE_BRANCH", "jql-queue")

    def read_queue():
        response = get(
            f"/repos/{repo}/contents/.github/jql-shard-queue.json?ref={branch}",
            token,
            deadline=deadline,
        )
        queue = json.loads(base64.b64decode(response["content"]).decode())
        if str(queue.get("run_id")) != run_id:
            raise RuntimeError("JQL supervisor found a queue belonging to another run")
        return queue

    def resolved(queue):
        return (len(queue.get("completed", {})) == expected and not queue.get("failed")
                and not queue.get("claims"))

    while time.monotonic() < deadline:
        # Workers first, queue second: a "workers done" verdict is only ever compared with a
        # queue read after it. In run 47815722299 the job list came back 45 minutes after the
        # queue read (a retry), so every worker looked finished against a stale queue.
        if time.monotonic() - last_jobs_check >= JOBS_CHECK_SECONDS:
            jobs, page_size = list_jobs(page_size)
            workers = [
                job for job in jobs
                if str(job.get("name", "")).startswith("JQL FIFO worker ")
            ]
            all_workers_done = bool(workers) and all(job.get("status") == "completed" for job in workers)
            last_jobs_check = time.monotonic()

        state = read_queue()
        completed = state.get("completed", {})
        failed = state.get("failed", {})
        claims = state.get("claims", {})
        now = time.time()
        expired = [
            shard for shard, lease in claims.items()
            if float(lease.get("expires_at", 0)) <= now
        ]

        if time.monotonic() - last_report >= 30:
            print(json.dumps({
                "event": "JQL_SUPERVISOR_STATUS",
                "completed": len(completed),
                "expected": expected,
                "failed": len(failed),
                "active_claims": len(claims) - len(expired),
                "expired_claims_reclaimable": expired,
                "worker_jobs": len(workers),
                "worker_jobs_completed": sum(job.get("status") == "completed" for job in workers),
            }, sort_keys=True), flush=True)
            last_report = time.monotonic()

        if resolved(state):
            print("JQL_SUPERVISOR_ALL_SHARDS_COMPLETE", flush=True)
            return 0
        if all_workers_done:
            # The contents API can lag a fresh commit: give the last queue writes time to show.
            for _ in range(STALE_QUEUE_RECHECKS):
                time.sleep(STALE_QUEUE_RECHECK_SECONDS)
                state = read_queue()
                if resolved(state):
                    print("JQL_SUPERVISOR_ALL_SHARDS_COMPLETE", flush=True)
                    return 0
            print(json.dumps({
                "event": "JQL_SUPERVISOR_WORKERS_FINISHED_WITH_UNRESOLVED_SHARDS",
                "completed": len(state.get("completed", {})), "expected": expected,
                "failed": len(state.get("failed", {})), "claims": len(state.get("claims", {})),
            }, sort_keys=True), flush=True)
            return 1
        time.sleep(30)

    print("JQL_SUPERVISOR_TIMEOUT: unresolved work remains in the shared queue", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
