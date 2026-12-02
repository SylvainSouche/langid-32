#!/usr/bin/env python3
"""Acquire the Korean Parallel Bible corpus, Korean text only."""
import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args().root
    subprocess.run([
        sys.executable, "scripts/acquire_waiting_sources.py",
        "--source", "korean_parallel_bible", "--out",
        str(root / "input/waiting/korean_parallel_bible"),
    ], check=True)


if __name__ == "__main__":
    main()
