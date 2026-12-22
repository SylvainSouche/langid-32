"""[training.shared_labels]: sentences valid in Croatian, Bosnian and Serbian get every label they fit."""
import json
import tomllib
from argparse import Namespace
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from langid32.common.settings import load_config
from langid32.common.word_lists import fits, load_words
from langid32.training import shared_labels

CLASSES = ["hr", "fr", "other"]
WORDS = {"tisuća": frozenset({"hr"}), "uslov": frozenset({"bs", "sr", "me"}), "gdje": frozenset({"hr", "bs", "me"}),
         "gde": frozenset({"sr"})}


def row(i, text, source, split="train", origin=None):
    code = source.split(":", 1)[1] if source.startswith("oos:") else None
    hr = code is None and source != "fr"
    return {"id": f"{source}:{i}" if code else i, "text": text, "split": split, "languages": ["other" if code else "hr" if hr else "fr"],
            "labels": [int(hr), int(source == "fr"), int(code is not None)], "source_ids": [origin or i], "language_count": 1, "source": source}


def test_a_sentence_fits_the_languages_all_its_words_allow():
    assert fits("Dobar dan", WORDS) == (frozenset({"hr", "bs", "sr"}), 0)
    assert fits("Gdje je uslov?", WORDS) == (frozenset({"bs"}), 2)


def test_rows_get_every_label_and_the_test_never_changes():
    rows = [row("a", "Dobar dan", "news"), row("b", "Gdje je?", "news"), row("c", "Gde je?", "oos:srp_Latn"),
            row("d", "Uslov je dobar", "oos:bos_Latn"), row("e", "Tisuća ljudi", "oos:bos_Latn"),
            row("f", "Gde je?", "news", "validation"), row("g", "Dobar dan svima", "news", "test"), row("h", "Bonjour", "fr"),
            row("copy", "Gdje je Paris?", "names_injected", origin="b"), row("lost", "Gdje je Rome?", "names_injected", origin="x")]
    out, counts = shared_labels.relabel(rows, CLASSES, WORDS)
    found = {r["id"]: r for r in out}
    assert found["oos:bos_Latn+srp_Latn:a"]["labels"] == [1, 0, 1]
    assert found["oos:bos_Latn:b"]["labels"] == [1, 0, 1]
    assert found["oos:srp_Latn:c"]["labels"] == [0, 0, 1]
    assert found["oos:bos_Latn+srp_Latn:d"]["labels"] == [0, 0, 1]
    assert not any("Tisuća" in r["text"] for r in out)                  # Croatian text filed as Bosnian
    assert found["f"] == rows[5] and found["g"] == rows[6] and found["h"] == rows[7]
    assert found["oos:bos_Latn:copy"]["labels"] == [1, 0, 1] and not any("Rome" in r["text"] for r in out)
    assert all(sum(r["labels"]) == r["language_count"] for r in out)
    assert counts["bs train: ruled out"] == 1


def test_added_sentences_are_new_and_fit_where_they_were_found(tmp_path):
    path = tmp_path / "shared.parquet"
    pq.write_table(pa.Table.from_pylist([{"text": "Hvala lijepa", "languages": "hr+bs"}, {"text": "Dobar dan svima", "languages": "hr+sr"},
                                         {"text": "Tisuća puta", "languages": "hr+sr"}]), path)
    out, _ = shared_labels.added(path, [row("g", "Dobar dan svima", "news", "test")], CLASSES, WORDS)
    assert [(r["text"], r["split"]) for r in out] == [("Hvala lijepa", "train")]


def test_off_by_default_and_the_published_list_is_readable():
    for name in ("langid32", "langid32-40k", "langid32-debug", "langid32-test"):
        assert not shared_labels.enabled(load_config(f"config/{name}.toml"))
    words = load_words("config/word-lists/hr-bs-sr.json")
    assert words["tisuća"] == {"hr"} and all(v <= {"hr", "bs", "sr", "me"} for v in words.values())


def switched_on(tmp_path) -> Path:
    path = tmp_path / "on.toml"
    text = Path("config/langid32-test.toml").read_text()
    path.write_text(text.replace("[training.shared_labels]", "[training.shared_labels]\n#on", 1).replace("enabled = false\nwords", "enabled = true\nwords", 1))
    assert tomllib.loads(path.read_text())["training"]["shared_labels"]["enabled"] is True
    return path


def test_switched_on_in_the_configuration_it_changes_data_and_model(tmp_path):
    from test_training_data import _fake_corpus, _fake_out_of_scope
    from langid32.training.train import args_from_config
    from langid32.training.training_data import prepare
    config = switched_on(tmp_path)
    source, others = _fake_corpus(tmp_path, load_config()["project"]["languages"]), _fake_out_of_scope(tmp_path)
    manifest = prepare(source, tmp_path / "prepared", config, others)
    assert any("hr+bs+sr" in name for name in manifest["shared_labels"])
    rows = pq.read_table(tmp_path / "prepared" / "monolingual.parquet").to_pylist()
    assert any(r["language_count"] == 2 for r in rows) and all(r["language_count"] <= 1 for r in rows if r["split"] == "test")
    args = args_from_config(Namespace(config=str(config), route="a2", clusters=None))
    assert args.shared_leans is True and args.out_of_scope_output == "neighbours" and "srp_Latn" in args.neighbour_codes
    assert not getattr(args_from_config(Namespace(config="config/langid32-test.toml", route="a2")), "shared_leans", None)


def test_a_wrong_setting_is_refused(tmp_path):
    path = switched_on(tmp_path)
    path.write_text(path.read_text().replace('"srp_Latn", ', "", 1))
    with pytest.raises(ValueError, match="neighbour_outputs"):
        load_config(path)
