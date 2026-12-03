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


def get(path: str, token: str):
    request = urllib.request.Request(
        API + path,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "langid32-jql-supervisor",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def main() -> int:
    repo = os.environ["GITHUB_REPOSITORY"]
    run_id = os.environ["GITHUB_RUN_ID"]
    token = os.environ["GH_TOKEN"]
    expected = int(os.environ["EXPECTED_SHARDS"])
    deadline = time.monotonic() + int(os.environ.get("SUPERVISOR_TIMEOUT_MINUTES", "350")) * 60
    last_report = 0.0

    while time.monotonic() < deadline:
        queue_response = get(
            f"/repos/{repo}/contents/.github/jql-shard-queue.json?ref=main", token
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
                f"/repos/{repo}/actions/runs/{run_id}/jobs?per_page=100&page={page}", token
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
