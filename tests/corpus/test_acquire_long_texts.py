import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corpus"))
from acquire_long_texts import runs  # noqa: E402


def test_runs_are_consecutive_usable_sentences_of_the_right_length():
    found = runs(["a" * 100, "b" * 100, None, "c" * 150, "d" * 160, "e" * 400], 300, 500, 2)
    assert found == [["c" * 150, "d" * 160]]
    assert runs(["x" * 350], 300, 500, 2) == []             # one sentence is not a passage
