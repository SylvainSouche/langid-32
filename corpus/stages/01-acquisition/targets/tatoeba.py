#!/usr/bin/env python3
"""Freshly download and stage the Tatoeba CC0 export."""
from __future__ import annotations
import argparse, os, subprocess, sys, tarfile
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
URLS = {
    "sentences_CC0.tar.bz2": "https://downloads.tatoeba.org/exports/sentences_CC0.tar.bz2",
    "sentences_base.tar.bz2": "https://downloads.tatoeba.org/exports/sentences_base.tar.bz2",
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    out = args.root.resolve() / "input" / "tatoeba"
    out.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        archive = out / name
        subprocess.run(["curl", "--fail", "--location", "--retry", "5",
                        "--retry-all-errors", "--retry-delay", "3",
                        "--user-agent", "langid-32-corpus-acquisition/1.0",
                        "--output", str(archive), url], check=True)
        with tarfile.open(archive, "r:bz2") as bundle:
            members = [m for m in bundle.getmembers() if m.isfile()]
            if not members:
                raise SystemExit(f"Empty Tatoeba export archive: {name}")
            bundle.extractall(out, members=members, filter="data")
    cc0, base = out / "sentences_CC0.csv", out / "sentences_base.csv"
    if not cc0.is_file() or not base.is_file():
        raise SystemExit("Tatoeba export is missing sentences_CC0.csv or sentences_base.csv")
    release = "weekly-" + datetime.now(timezone.utc).strftime("%Y-%m-%d")
    subprocess.run([
        sys.executable, "corpus/stage_tatoeba.py",
        "--sentences-cc0", str(cc0), "--sentences-base", str(base),
        "--source-release", release,
        "--output", str(out / "tatoeba-cc0-staged.jsonl"),
        "--config", os.environ.get("LANGID32_CONFIG", str(ROOT / "config/langid32.toml")),
    ], cwd=ROOT, check=True)
    # The source hashes and row provenance are in the manifest; do not checkpoint raw exports.
    for path in (cc0, base, out / "sentences_CC0.tar.bz2", out / "sentences_base.tar.bz2"):
        path.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
