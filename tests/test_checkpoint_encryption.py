from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "checkpoint.py"


def _run(mode: str, root: Path, archive: Path, key_env: str, value: str):
    env = os.environ.copy()
    env[key_env] = value
    return subprocess.run(
        [sys.executable, str(SCRIPT), mode, "--root", str(root),
         "--archive", str(archive), "--key-env", key_env],
        env=env, text=True, capture_output=True,
    )


def test_export_key_is_independent_from_checkpoint_key(tmp_path):
    source = tmp_path / "source"
    (source / "out").mkdir(parents=True)
    (source / "out" / "sample.txt").write_text("reviewable export payload")
    archive = tmp_path / "export.bin"
    checkpoint_key = "checkpoint-secret-" + "a" * 40
    export_key = "export-secret-" + "b" * 40

    packed = _run("pack", source, archive, "EXPORT_LANGID32_KEY", export_key)
    assert packed.returncode == 0, packed.stderr

    restored = tmp_path / "restored"
    unpacked = _run("unpack", restored, archive, "EXPORT_LANGID32_KEY", export_key)
    assert unpacked.returncode == 0, unpacked.stderr
    assert (restored / "out" / "sample.txt").read_text() == "reviewable export payload"

    wrong_key = _run("unpack", tmp_path / "wrong", archive,
                     "LANGID32_CHECKPOINT_KEY", checkpoint_key)
    assert wrong_key.returncode != 0


def test_checkpoint_key_remains_the_default(tmp_path):
    source = tmp_path / "source"
    (source / "input").mkdir(parents=True)
    (source / "input" / "sample.txt").write_text("legacy key path")
    archive = tmp_path / "checkpoint.bin"
    key = "existing-checkpoint-secret-" + "c" * 40
    env = os.environ.copy()
    env["LANGID32_CHECKPOINT_KEY"] = key
    packed = subprocess.run(
        [sys.executable, str(SCRIPT), "pack", "--root", str(source),
         "--archive", str(archive)],
        env=env, text=True, capture_output=True,
    )
    assert packed.returncode == 0, packed.stderr
    restored = tmp_path / "restored"
    unpacked = subprocess.run(
        [sys.executable, str(SCRIPT), "unpack", "--root", str(restored),
         "--archive", str(archive)],
        env=env, text=True, capture_output=True,
    )
    assert unpacked.returncode == 0, unpacked.stderr
    assert (restored / "input" / "sample.txt").read_text() == "legacy key path"
