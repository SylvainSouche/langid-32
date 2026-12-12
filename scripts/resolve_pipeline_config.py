#!/usr/bin/env python3
"""Resolve the allowlisted policy profile selected by the guarded pipeline command."""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_CONFIGS = {"config/langid32.toml", "config/langid32-40k.toml", "config/langid32-debug.toml",
                   "config/langid32-test.toml"}


def main() -> None:
    trigger = json.loads((ROOT / "pipeline-trigger.json").read_text(encoding="utf-8"))
    config_path = trigger.get("config_path")
    if config_path not in ALLOWED_CONFIGS:
        raise SystemExit(
            "pipeline-trigger.json must select one of: "
            + ", ".join(sorted(ALLOWED_CONFIGS))
        )
    if not (ROOT / config_path).is_file():
        raise SystemExit(f"Selected pipeline config does not exist: {config_path}")
    output = os.environ.get("GITHUB_OUTPUT")
    if not output:
        raise SystemExit("GITHUB_OUTPUT is required")
    with open(output, "a", encoding="utf-8") as stream:
        stream.write(f"config_path={config_path}\n")
    print(f"Selected pipeline config: {config_path}")


if __name__ == "__main__":
    main()
