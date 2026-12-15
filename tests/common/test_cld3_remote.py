import json
from types import SimpleNamespace

import numpy as np

from langid32.common import baselines
from langid32.common import cld3_remote

CLASSES = ["en", "fr", "nb", "nn"]


class FakeCld3:
    def FindTopNMostFreqLangs(self, text, n):
        if "|" in text:   # a two-language mix
            return [SimpleNamespace(language="en", probability=0.9, proportion=0.6),
                    SimpleNamespace(language="fr", probability=0.8, proportion=0.4),
                    SimpleNamespace(language="und", probability=0.0, proportion=0.0)]
        return [SimpleNamespace(language="no", probability=0.95, proportion=1.0),
                SimpleNamespace(language="und", probability=0.0, proportion=0.0)]


def test_pairs_weight_probability_by_share():
    pairs = cld3_remote.cld3_pairs(FakeCld3(), "hello | bonjour")
    assert pairs[0][0] == "en" and abs(pairs[0][1] - 0.54) < 1e-9
    assert pairs[1][0] == "fr" and abs(pairs[1][1] - 0.32) < 1e-9
    assert cld3_remote.cld3_pairs(FakeCld3(), "hei") == [("no", 0.95)]


def test_record_then_table_gives_live_scores(tmp_path, monkeypatch):
    texts = ["hello | bonjour", "hei", "hei"]
    monkeypatch.setattr(baselines, "THRESHOLDS", tmp_path / "none")
    monkeypatch.setattr(baselines, "CACHE", tmp_path / "cache")

    record = tmp_path / "texts.jsonl"
    monkeypatch.setenv("LANGID32_CLD3_RECORD", str(record))
    recorded = baselines.BaselineIdentifier("cld3", CLASSES).scores(texts)
    assert not recorded.any()
    assert [json.loads(line) for line in record.read_text().splitlines()] == ["hello | bonjour", "hei"]
    assert not (tmp_path / "cache").exists()   # record runs are never cached

    # What cld3_remote.main writes on the machine with gcld3.
    table = tmp_path / "table.jsonl"
    rows = [{"k": cld3_remote.text_key(t), "p": cld3_remote.cld3_pairs(FakeCld3(), t)}
            for t in json.loads("[" + ",".join(record.read_text().splitlines()) + "]")]
    table.write_text("".join(json.dumps(r) + "\n" for r in rows) + json.dumps({"meta": {"texts_per_second": 1}}) + "\n")
    monkeypatch.delenv("LANGID32_CLD3_RECORD")
    monkeypatch.setenv("LANGID32_CLD3_TABLE", str(table))
    scores = baselines.BaselineIdentifier("cld3", CLASSES).scores(texts)
    np.testing.assert_allclose(scores[0], [0.54, 0.32, 0, 0], atol=1e-6)
    np.testing.assert_allclose(scores[1], [0, 0, 0.95, 0], atol=1e-6)   # "no" counts as Bokmål
    top1 = baselines.BaselineIdentifier("cld3", CLASSES, "top1").scores(texts)
    np.testing.assert_array_equal(top1[0], [1, 0, 0, 0])
