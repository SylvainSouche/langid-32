#!/usr/bin/env python3
"""Freshly acquire the Leipzig News and Wikipedia corpora for all configured languages."""
from __future__ import annotations
import argparse, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    root = args.root.resolve()
    out = root / "input" / "leipzig"
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        sys.executable, "corpus/acquire_leipzig_balanced.py",
        "--out", str(out), "--config", os.environ.get("LANGID32_CONFIG", str(ROOT / "config/langid32.toml")),
    ], cwd=ROOT, check=True)
    manifest_path = out / "manifest.json"
    if not manifest_path.is_file():
        raise SystemExit("Leipzig acquisition did not produce manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    failures = [item for item in manifest.get("archives", []) if item.get("status") == "error"]
    if failures:
        raise SystemExit(f"Leipzig acquisition incomplete: {len(failures)} archive downloads/parses failed")
    # Keep only the selected source rows and metadata/hash manifest in the encrypted checkpoint.
    import shutil
    shutil.rmtree(out / "archives", ignore_errors=True)
    shutil.rmtree(out / "samples", ignore_errors=True)
    (out / "links.parquet").unlink(missing_ok=True)
    output = out / "leipzig-candidates.jsonl"
    if not output.is_file() or output.stat().st_size == 0:
        raise SystemExit("Leipzig acquisition produced no candidate records")

if __name__ == "__main__":
    main()
