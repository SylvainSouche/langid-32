#!/usr/bin/env python3
"""Build the whole dataset on this computer: the steps of the GitHub workflows, one after the other.

A step that is done is not done again: after a stop, run the same command to continue. Work files are
in builds/<profile>/ and the dataset, laid out as on Hugging Face, in datasets/local-<profile>/.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = {"release": "config/langid32.toml", "release-40k": "config/langid32-40k.toml",
           "debug": "config/langid32-debug.toml", "test": "config/langid32-test.toml"}
# Same sources as .github/workflows/langid32-pipeline.yml (checked by tests/commands/test_commands.py).
SOURCES = ["common-voice", "leipzig", "tatoeba", "dgt", "catalan", "icelandic", "norwegian", "korean",
           "arabic", "gaois", "parlamint", "macocu", "greynir"]
FINEWEB2 = ["arb_Arab", "bul_Cyrl", "cat_Latn", "ces_Latn", "cmn_Hani", "dan_Latn", "deu_Latn", "ekk_Latn", "ell_Grek",
            "fin_Latn", "fra_Latn", "gle_Latn", "hrv_Latn", "hun_Latn", "isl_Latn", "ita_Latn", "jpn_Jpan", "kor_Hang",
            "lit_Latn", "lvs_Latn", "mlt_Latn", "nld_Latn", "nno_Latn", "nob_Latn", "pol_Latn", "por_Latn", "ron_Latn",
            "rus_Cyrl", "slk_Latn", "slv_Latn", "spa_Latn", "swe_Latn", "tur_Latn"]
TRIES, PAUSE = 4, 300     # a source can be down or limit the requests (Hugging Face counts them per 5 minutes)
SHARDS_PER_LOAD = 8      # the scoring model is loaded once for this many files


def run(command: list[str], env: dict, every: float = 60) -> int:
    """Run a command; many steps print nothing until they end, so say regularly that it is still working."""
    started = time.monotonic()
    with subprocess.Popen(command, cwd=ROOT, env=env) as process:
        while True:
            try:
                return process.wait(timeout=every)
            except subprocess.TimeoutExpired:
                print(f"  ... still working, {(time.monotonic() - started) / 60:.0f} min", flush=True)


class Build:
    def __init__(self, work: Path, dry: bool):
        self.work, self.dry = work, dry
        self.env = dict(os.environ)

    def step(self, name: str, *commands, env: dict | None = None, tries: int = 1, last: list[str] = [],
             go_on: bool = False) -> bool:
        """Do a step unless it was done before. With go_on, a failure is reported instead of stopping the build."""
        marker = self.work / "done" / name
        if marker.is_file():
            print(f"= {name}: done before")
            return True
        print(f"= {name}", flush=True)
        for command in commands:
            if callable(command):
                if not self.dry:
                    command()
                continue
            shown = [str(c) for c in command]
            print("  + " + " ".join(shown).replace(sys.executable, "python"), flush=True)
            for left in range(tries - 1, -1, -1):
                if self.dry or not run(shown + (last if not left else []), {**self.env, **(env or {})}):
                    break
                if left:
                    print(f"  ... failed, trying again in {PAUSE // 60} minutes ({left} left)", flush=True)
                    time.sleep(PAUSE)
            else:
                if go_on:
                    print(f"  ... {name} is set aside and tried again after the other sources", flush=True)
                    return False
                raise SystemExit(f"Stopped at {name}. Run the same command again to continue from this step.")
        if not self.dry:
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.touch()
        return True


def scoring_python(work: Path) -> tuple[Path, list[list]]:
    """The quality scores need exact versions (Python 3.11): they get their own environment."""
    folder = work / "scoring-environment"
    python = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    create = (["uv", "venv", "--seed", "--python", "3.11", folder] if shutil.which("uv") else
              [shutil.which("python3.11") or "python3.11", "-m", "venv", folder])
    if not shutil.which(str(create[0])) and not python.exists():
        raise SystemExit("Quality scoring needs Python 3.11: install it, or uv (https://docs.astral.sh/uv), or use --scoring-python")
    return python, [lambda: shutil.rmtree(folder, ignore_errors=True), create, [python, "-m", "pip", "install", "-q", "torch==2.6.0", "-e", ".", "-r", "requirements-jql.txt"]]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", choices=sorted(CONFIGS), default="release-40k")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="auto", help="for quality scoring")
    parser.add_argument("--scoring-python", type=Path, help="Python 3.11 that has requirements-jql.txt")
    parser.add_argument("--even-lengths", action="store_true", help="also collect what even text lengths need")
    parser.add_argument("--dry-run", action="store_true", help="show the steps")
    args = parser.parse_args()

    work, dataset = ROOT / "builds" / args.profile, ROOT / "datasets" / f"local-{args.profile}"
    config = ROOT / CONFIGS[args.profile]
    build = Build(work, args.dry_run)
    python, inputs, out = sys.executable, work / "input", work / "out"
    if not args.dry_run:
        work.mkdir(parents=True, exist_ok=True)
    # The records name the code and the run that made them; a local build has its start time as number.
    state = work / "done" / "build.json"
    if state.is_file():
        origin = json.loads(state.read_text(encoding="utf-8"))
    else:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        origin = {"code": head or "0" * 40, "run": str(int(time.time()))}
        if not args.dry_run:
            state.parent.mkdir(parents=True, exist_ok=True)
            state.write_text(json.dumps(origin) + "\n", encoding="utf-8")
    build.env |= {"LANGID32_CONFIG": str(config), "PYTHONPATH": str(ROOT / "src"),
                  "LANGID32_SOURCE_SHA": origin["code"], "LANGID32_SOURCE_RUN_ID": origin["run"]}

    collect = [python, "corpus/stages/01-acquisition/run.py", "--root", work, "--target"]
    sources = [(f"collect {source}", [*collect, source]) for source in SOURCES]
    sources += [(f"collect fineweb2 {language}", [*collect, "fineweb2", "--config", language]) for language in FINEWEB2]
    # A source that cannot be reached does not hold up the others: it is tried again after them.
    failed = [(name, command) for name, command in sources if not build.step(name, command, tries=2, go_on=True)]
    for name, command in failed:
        build.step(name, command, tries=TRIES)
    build.step("candidates", [python, "corpus/build_multisource_candidate.py", "--common-voice-dir", inputs / "common-voice",
                              "--leipzig-dir", inputs / "leipzig", "--tatoeba-dir", inputs / "tatoeba", "--dgt-dir", inputs / "dgt",
                              "--waiting-dir", inputs / "waiting", "--output", out, "--config", config])
    pool = out / "jql-assessment-full.parquet"
    build.step("scoring input",
               [python, "corpus/sample_jql_assessment.py", "--input", out / "candidate/records.jsonl", "--output", pool,
                "--summary", out / "jql-assessment-full-summary.json", "--config", config, "--all"],
               [python, "corpus/check_sentence_boundaries.py", "--input", pool, "--output", out / "boundaries.csv"])

    count = 1
    if pool.is_file():
        import pyarrow.parquet as pq
        count = min(256, pq.ParquetFile(pool).metadata.num_rows // 8192 + 1)
    shards = out / "shards"
    build.step("split for scoring", [python, "corpus/split_jql_parquet.py", "--input", pool, "--output-dir", shards,
                                     "--shards", count, "--config", config])
    scorer = args.scoring_python
    if not scorer:
        scorer, commands = scoring_python(work)
        if not scorer.exists() and not args.dry_run:
            (work / "done/scoring environment").unlink(missing_ok=True)
        build.step("scoring environment", *commands)
    for first in range(0, count, SHARDS_PER_LOAD):
        ids = range(first, min(count, first + SHARDS_PER_LOAD))
        build.step(f"score {first + 1}-{ids[-1] + 1} of {count}",
                   [scorer, "corpus/score_jql_batch.py", "--shards-dir", shards, "--shard-ids", ",".join(map(str, ids)),
                    "--output-dir", out / "ratings", "--config", config, "--worker-tag", "local", "--claim-token", "local",
                    "--device", args.device, "--max-seconds", 86400, "--work-budget-seconds", 10 ** 8, "--torch-threads", os.cpu_count() or 4,
                    "--watchdog-reference", 1, "--watchdog-fraction", 1e-6, "--watchdog-window-seconds", 3600,
                    "--watchdog-consecutive-windows", 100])
    pruned, selected, treated = out / "jql-consensus-pruned.parquet", out / "selected", out / "treated"
    build.step("rank by quality",
               [python, "corpus/merge_jql_ratings.py", "--input", pool, "--ratings-dir", out / "ratings", "--quality", out / "boundaries.csv",
                "--shards-dir", shards, "--output-csv", out / "jql-consensus-full.csv", "--include-text",
                "--pruned-output-parquet", pruned, "--pruning-summary", out / "jql-pruning-summary.json", "--config", config],
               env={"JQL_EXPECTED_SHARDS": str(count)})
    build.step("select", [python, "corpus/select_jql_consensus.py", "--consensus", pruned, "--output-dir", selected,
                          "--config", config, "--source-run-id", origin["run"]])
    build.step("privacy", [python, "corpus/post_treat_jql_corpus.py", "--input-dir", selected, "--output-dir", treated,
                           "--exclude-ids-file", "config/privacy-manual-exclusions.json"],
               lambda: shutil.copyfile(selected / "selection-manifest.json", treated / "selection-manifest.json"))
    small = ["--target", 10] if args.profile == "test" else []
    others = [python, "corpus/acquire_out_of_scope.py", "acquire", "--out", out / "other-languages", "--leipzig-cache", work / "leipzig", *small]
    # A language that keeps failing is left out and recorded as missing, but not at the first refusal.
    build.step("other languages", others, tries=TRIES, last=["--allow-failures"])
    build.step("dataset",
               [python, "corpus/split_release_sets.py", "--selected", treated, "--out", dataset],
               [python, "corpus/acquire_out_of_scope.py", "assemble", "--inputs", out / "other-languages",
                "--out", dataset / "out_of_scope", "--allow-missing"],
               [python, "corpus/release_documents.py", "--root", dataset, "--new", "all", "--run", origin["run"]])
    if args.even_lengths:
        build.step("long passages",
                   [python, "corpus/acquire_long_texts.py", "acquire", "--out", out / "long"],
                   [python, "corpus/acquire_long_texts.py", "bundle", "--inputs", out / "long", "--out", dataset / "long"])
        build.step("sentence check", [python, "corpus/check_published_sentences.py", "--data", dataset / "data", "--config", config,
                                      "--output", dataset / "sentence-check.json"])
    print(f"Dataset: {dataset}\nNext: langid32 train --data {dataset}")


if __name__ == "__main__":
    main()
