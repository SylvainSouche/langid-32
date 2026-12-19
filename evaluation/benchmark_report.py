#!/usr/bin/env python3
"""Write the benchmark report: one page for all models, one page of details per model.

    python evaluation/benchmark_report.py              # write the pages in out/benchmark-report/
    python evaluation/benchmark_report.py --measure    # first run the local tests that are missing

Figures come from evaluation/results/ (measured on our machine, models in config/benchmark/local.toml)
and from the benchmark-results branch (measured on GitHub), which is fetched. The Benchmark workflow
runs this command after each benchmark and saves the pages on that branch.
"""
from __future__ import annotations

import argparse
import io
import subprocess
import tarfile
import tempfile
from pathlib import Path

from langid32.common.settings import REPO_ROOT
from langid32.evaluation import benchmark, measure, report

BRANCH = "benchmark-results"


def fetch(folder: Path) -> Path | None:
    """The results branch in a folder, or None when it cannot be read."""
    git = lambda *a: subprocess.run(["git", "-C", str(REPO_ROOT), *a], check=True, capture_output=True).stdout
    try:
        git("fetch", "--quiet", "--depth", "1", "origin", BRANCH)
        archive = git("archive", "FETCH_HEAD")
    except subprocess.CalledProcessError as error:
        print(f"warning: the {BRANCH} branch cannot be read, so its results are left out: {error.stderr.decode().strip()}")
        return None
    with tarfile.open(fileobj=io.BytesIO(archive)) as files:
        files.extractall(folder, filter="data")
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "out" / "benchmark-report", help="Folder for the pages")
    parser.add_argument("--results", type=Path, help="A checkout of the results branch (default: fetch it)")
    parser.add_argument("--measure", action="store_true", help="First run the local tests that are missing or outdated")
    parser.add_argument("--models", nargs="*", default=[], help="With --measure: only these models")
    parser.add_argument("--data-root", type=Path, default=REPO_ROOT, help="With --measure: folder holding runs/ and eval-data/")
    args = parser.parse_args()
    failed = []
    with tempfile.TemporaryDirectory() as folder:
        results = args.results or fetch(Path(folder))
        if args.measure:
            languages = benchmark.saved_languages(results, benchmark.load_registry()[0]) if results else {}
            failed = measure.measure(args.data_root.resolve(), languages, args.models)
        pages = report.write(args.out, results=results)
    print(f"{len(pages)} pages written; start with {args.out / 'README.md'}")
    if failed:
        raise SystemExit("not measured: " + ", ".join(failed))


if __name__ == "__main__":
    main()
