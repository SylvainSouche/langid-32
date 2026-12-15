#!/usr/bin/env python3
"""Benchmark the models of config/benchmark/models.toml on the tests of config/benchmark/tests.toml.

.github/workflows/benchmark.yml runs these steps when either file changes. Only the pairs without
an up-to-date result are computed; results are kept on the `benchmark-results` branch.

  plan      list the missing (model, test) pairs and the scoring jobs they need
  prepare   download the rows of the planned tests (gated ones are left to the jobs that use them)
  score     score one shard of one pair; only scores are written, never text
  finish    merge the shards, tune thresholds, compute the metrics
  table     write the results as a Markdown table
  check     fail if a planned pair still has no up-to-date result
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from langid32.evaluation import benchmark


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    step = {name: commands.add_parser(name) for name in ("plan", "prepare", "score", "finish", "table", "check")}
    for name in ("plan", "finish", "table", "check"):
        step[name].add_argument("--results", type=Path, required=True, help="Checkout of the results branch")
    for name in ("prepare", "score", "finish"):
        step[name].add_argument("--work", type=Path, default=Path("work"))
    for name in ("prepare", "finish", "check"):
        step[name].add_argument("--plan", type=Path, default=Path("plan.json"))
    step["plan"].add_argument("--out", type=Path, default=Path("plan.json"))
    step["plan"].add_argument("--models", nargs="*", default=[], help="Only these models")
    step["plan"].add_argument("--tests", nargs="*", default=[], help="Only these tests")
    step["plan"].add_argument("--force", action="store_true", help="Compute again even if up to date")
    step["score"].add_argument("--model", required=True)
    step["score"].add_argument("--unit", required=True, help="A test name, or calibration")
    step["score"].add_argument("--shard", type=int, required=True)
    step["score"].add_argument("--shards", type=int, required=True)
    step["score"].add_argument("--out", type=Path, required=True, help="Folder")
    step["finish"].add_argument("--shards-dir", type=Path, required=True)
    args = parser.parse_args()
    models, tests, calibration = registry = benchmark.load_registry()

    if args.command == "plan":
        found = benchmark.plan(args.results, registry, args.models, args.tests, args.force)
        args.out.write_text(json.dumps(found) + "\n")
        for model, unit in found["units"]:
            print(f"to compute: {model} / {unit}")
        for model, test in found["deferred"]:
            print(f"::warning::{model} / {test} does not fit in this run; run the workflow again afterwards")
        print(f"{len(found['units'])} pairs, {len(found['jobs'])} jobs")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
                stream.write(f"jobs={json.dumps(found['jobs'])}\ncount={len(found['jobs'])}\n")
    elif args.command == "prepare":
        broken = []
        for name in sorted({job["test"] for job in json.loads(args.plan.read_text())["jobs"] if not job["gated"]}):
            try:                         # one bad test must not stop the others
                benchmark.prepare(tests[name], args.work)
            except (Exception, SystemExit) as error:
                print(f"::error::{name}: {error}")
                broken.append(name)
        if broken:
            raise SystemExit(1)
    elif args.command == "score":
        import numpy as np
        test = tests[calibration if args.unit == benchmark.CALIBRATION else args.unit]
        names = benchmark.classes()
        rows = benchmark.read_rows(args.work, test, args.unit)
        identifier = benchmark.load_model(models[args.model], names, os.cpu_count())
        args.out.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(args.out / f"{args.model}--{args.unit}--{args.shard}.npz",
                            **benchmark.score_shard(identifier, rows, names, test["kind"], args.shard, args.shards))
    elif args.command == "finish":
        units = [tuple(u) for u in json.loads(args.plan.read_text())["units"]]
        failed = benchmark.finish(units, args.shards_dir, args.work, args.results, registry)
        for name in failed:
            print(f"::error::no result for {name}")
    elif args.command == "check":
        planned = {tuple(u) for u in json.loads(args.plan.read_text())["units"]}
        missing = planned & set(benchmark.plan(args.results, registry)["units"])
        if missing:
            raise SystemExit("no result for: " + ", ".join(f"{m} / {u}" for m, u in sorted(missing)))
    else:
        (args.results / "README.md").write_text(benchmark.table(args.results, registry))


if __name__ == "__main__":
    main()
