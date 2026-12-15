"""The stages stay apart: which part of the code may import which."""
import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {
    "common": {"common"},
    "corpus": {"common", "corpus"},
    "training": {"common", "training", "runtime"},
    "evaluation": {"common", "training", "evaluation", "runtime"},
    "ci": {"common", "ci"},
}


def imported(path):
    """Every `langid32.<part>` and `<stage folder>` imported by a file, lazy imports included."""
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, f"{path}: use absolute imports"
            names = [f"{node.module}.{alias.name}" for alias in node.names]
        else:
            continue
        for name in names:
            parts = name.split(".")
            if parts[0] == "langid32" and len(parts) > 1:
                yield parts[1]
            elif parts[0] in ALLOWED:
                yield parts[0]


@pytest.mark.parametrize("stage", ALLOWED)
def test_stage_imports_only_what_it_may(stage):
    files = [*(ROOT / "src/langid32" / stage).rglob("*.py"), *(ROOT / stage).rglob("*.py")]
    assert files
    wrong = [f"{path.relative_to(ROOT)} imports {part}"
             for path in files for part in imported(path) if part not in ALLOWED[stage]]
    assert not wrong, wrong


def test_runtime_stands_alone():
    assert not list(imported(ROOT / "src/langid32/runtime.py"))
