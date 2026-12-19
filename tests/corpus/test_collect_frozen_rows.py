"""Frozen test rows are collected again exactly, or not at all."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "corpus"))
from collect_frozen_rows import LISTS, collect, fingerprint, read_list, split_of  # noqa: E402
from langid32.common.out_of_scope import load_config, normalized_hash  # noqa: E402

CONFIG = load_config()
SOURCE = "leipzig:example"


def pages(split, n=1):
    found = (f"http://example.org/{i}" for i in range(10_000))
    return [p for p, _ in zip((p for p in found if split_of(f"bos_Latn:{p}", CONFIG["splits"]) == split), range(n))]


def test_collects_the_listed_sentence_from_its_own_page_only():
    sentence = "Ovo je rečenica iz testa."
    key = normalized_hash(sentence)[:24]
    other, page = pages("test", 2)
    documents = [(pages("train")[0], [sentence]), (other, [sentence]), (page, [sentence.upper(), sentence])]
    rows = collect("bos_Latn", {SOURCE: {fingerprint(f"bos_Latn:{page}", sentence)}}, CONFIG, lambda source: documents)
    assert [(r["id"], r["sentence"], r["group_id"]) for r in rows] == [
        (f"oos:bos_Latn:{key}", sentence, "bos_Latn:" + page)]


def test_a_missing_sentence_stops():
    with pytest.raises(SystemExit, match="1 of 1 frozen"):
        collect("bos_Latn", {SOURCE: {"0" * 24}}, CONFIG, lambda source: [(pages("test")[0], ["Nešto drugo."])])


def test_lists_name_configured_sources_and_hold_no_text():
    for path in LISTS.glob("*.txt"):
        for source, ids in read_list(path).items():
            name = "fineweb2" if source == f"fineweb2:{path.stem}" else source
            assert name in CONFIG["languages"][path.stem]["sources"]
            assert all(len(i) == 24 and set(i) <= set("0123456789abcdef") for i in ids)
