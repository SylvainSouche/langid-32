#!/usr/bin/env python3
"""Freshly download the five official DGT-TM 2021 volumes and stage them."""
from __future__ import annotations
import argparse, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
BASE = "https://wt-public.emm4u.eu/Resources/DGT-TM-2021"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    out = args.root.resolve() / "input" / "dgt"
    archives = out / "archives"
    archives.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "langid32.corpus.dgt_tmx_stage"]
    for index in range(1, 6):
        archive = archives / f"Vol_2020_{index}.zip"
        subprocess.run([
            "curl", "--fail", "--location", "--retry", "5",
            "--retry-all-errors", "--retry-delay", "3",
            "--user-agent", "langid-32-corpus-acquisition/1.0",
            "--output", str(archive), f"{BASE}/Vol_2020_{index}.zip",
        ], check=True)
        command.extend(["--archive", str(archive)])
    command.extend([
        "--output", str(out / "dgt-tm-2021-staged.jsonl"),
        "--source-release", "DGT-TM-release-2021",
        "--config", os.environ.get("LANGID32_CONFIG", str(ROOT / "config/langid32.toml")),
    ])
    subprocess.run(command, cwd=ROOT, check=True)
    # The staging manifest records the hashes of all five downloaded volumes.
    import shutil
    shutil.rmtree(archives, ignore_errors=True)

if __name__ == "__main__":
    main()
