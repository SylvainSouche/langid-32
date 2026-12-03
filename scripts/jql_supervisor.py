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


def _error_message(error: urllib.error.HTTPError) -> str:
    body = error.read().decode("utf-8", errors="replace")
    try:
        payload = json.loads(body)
    except (TypeError, ValueError):
        return body.strip() or str(error.reason)
    return str(payload.get("message", body)).strip()


def _retry_delay(headers, attempt: int) -> float:
    retry_after = headers.get("Retry-After")
    if retry_after:
        try:
            return max(0.0, float(retry_after))
        except ValueError:
            pass
    reset = headers.get("X-RateLimit-Reset")
    if reset:
        try:
            return max(0.0, float(reset) - time.time())
        except ValueError:
            pass
    return float(min(5 * (2 ** min(attempt, 5)), 120))


def get(path: str, token: str, *, deadline: float | None = None):
    """GET GitHub API data, surviving transient and rate-limit responses."""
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

    while time.monotonic() < deadline:
        queue_response = get(
            f"/repos/{repo}/contents/.github/jql-shard-queue.json?ref=main",
            token,
            deadline=deadline,
        )
        state = json.loads(base64.b64decode(queue_response["content"]).decode())
        if str(state.get("run_id")) != run_id:
            raise RuntimeError("JQL supervisor found a queue belonging to another run")

        completed = state.get("completed", {})
        failed = state.get("failed", {})
        claims = state.get("claims", {})
        now = time.time()
        expired = [
            shard for shard, lease in claims.items()
            if float(lease.get("expires_at", 0)) <= now
        ]

        jobs = []
        page = 1
        while True:
            payload = get(
                f"/repos/{repo}/actions/runs/{run_id}/jobs?per_page=100&page={page}",
                token,
                deadline=deadline,
            )
            batch = payload.get("jobs", [])
            jobs.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        workers = [
            job for job in jobs
            if str(job.get("name", "")).startswith("JQL FIFO worker ")
        ]
        all_workers_done = bool(workers) and all(job.get("status") == "completed" for job in workers)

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

        if len(completed) == expected and not failed and not claims:
            print("JQL_SUPERVISOR_ALL_SHARDS_COMPLETE", flush=True)
            return 0
        if all_workers_done:
            print("JQL_SUPERVISOR_WORKERS_FINISHED_WITH_UNRESOLVED_SHARDS", flush=True)
            return 1
        time.sleep(30)

    print("JQL_SUPERVISOR_TIMEOUT: unresolved work remains in the shared queue", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
