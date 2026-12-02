from pathlib import Path

import pytest

from langid32.korean_parallel_bible import iter_korean_verses


def test_iter_korean_verses_preserves_verse_keys_and_text(tmp_path: Path):
    source = tmp_path / "bible.txt"
    source.write_text(
        "* Genesis1.1  태초에 하나님이 천지를 창조하셨다.\n"
        "* Genesis1.2  땅이 혼돈하고 공허하며, 어둠이 깊음 위에 있다.\n",
        encoding="utf-8",
    )
    assert list(iter_korean_verses(source)) == [
        ("Genesis1.1", "태초에 하나님이 천지를 창조하셨다."),
        ("Genesis1.2", "땅이 혼돈하고 공허하며, 어둠이 깊음 위에 있다."),
    ]


def test_iter_korean_verses_rejects_duplicate_keys(tmp_path: Path):
    source = tmp_path / "bible.txt"
    source.write_text(
        "* Genesis1.1  첫 번째 본문입니다.\n"
        "* Genesis1.1  중복 본문입니다.\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate verse key"):
        list(iter_korean_verses(source))


def test_iter_korean_verses_rejects_malformed_rows(tmp_path: Path):
    source = tmp_path / "bible.txt"
    source.write_text("not a verse row\n", encoding="utf-8")
    with pytest.raises(ValueError, match="malformed verse row"):
        list(iter_korean_verses(source))
