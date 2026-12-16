"""The benchmark registry: what a change recomputes, and the metrics behind a result."""
import json

import numpy as np
import pytest

from langid32.common.prepared import Rows
from langid32.evaluation import benchmark as b

NAMES = b.classes()
MODELS = {"m1": {"name": "m1", "kind": "transformer", "repo": "a/b", "revision": "0" * 40, "output": "softmax"},
          "mine": {"name": "mine", "kind": "ours", "repo": "a/c", "revision": "1" * 40, "file": "x.safetensors"}}
TESTS = {"corpus": {"name": "corpus", "kind": "corpus", "repo": "d/e", "revision": "2" * 40, "shards": 2},
         "ext": {"name": "ext", "kind": "table", "repo": "d/f", "revision": "3" * 40, "files": ["*.csv"],
                 "text": "t", "label": "l", "scheme": "iso3"}}


def copy():
    return json.loads(json.dumps(MODELS)), json.loads(json.dumps(TESTS)), "corpus"


def save_all(results, registry):
    models, tests, calibration = registry
    for m in models:
        for t in tests:
            result, thresholds = b.fingerprints(models[m], tests[t], tests[calibration])
            for path, value in ((results / "results" / t / f"{m}.json", result),
                                (results / "thresholds" / f"{m}.json", thresholds)):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps({"fingerprint": value}))


def test_real_registry_fits_in_one_run(tmp_path):
    models, tests, _ = b.load_registry()
    found = b.plan(tmp_path)
    assert not found["deferred"]
    assert {u for u in found["units"] if u[1] != b.CALIBRATION} == {(m, t) for m in models for t in tests}


def test_first_run_tunes_once_and_never_tunes_ours(tmp_path):
    found = b.plan(tmp_path, copy())
    assert found["units"].count(("m1", b.CALIBRATION)) == 1
    assert ("mine", b.CALIBRATION) not in found["units"]
    assert len(found["jobs"]) == 2 + 2 + 1 + 2 + 1


def test_only_what_changed_is_computed(tmp_path):
    save_all(tmp_path, copy())
    assert b.plan(tmp_path, copy())["jobs"] == []

    models, tests, calibration = copy()              # a new model: that model only
    models["m2"] = {**models["m1"], "name": "m2", "repo": "x/y"}
    assert {m for m, _ in b.plan(tmp_path, (models, tests, calibration))["units"]} == {"m2"}

    models, tests, calibration = copy()              # a new test: every model, no new tuning
    tests["new"] = {**tests["ext"], "name": "new", "repo": "x/z"}
    assert set(b.plan(tmp_path, (models, tests, calibration))["units"]) == {("m1", "new"), ("mine", "new")}

    models, tests, calibration = copy()              # new weights: everything of that model
    models["m1"]["revision"] = "9" * 40
    assert set(b.plan(tmp_path, (models, tests, calibration))["units"]) == {
        ("m1", b.CALIBRATION), ("m1", "corpus"), ("m1", "ext")}

    models, tests, calibration = copy()              # notes and checks recompute nothing
    models["m1"]["about"], tests["ext"]["about"] = "x", "y"
    tests["ext"].update(shards=9, sha256="z")
    assert b.plan(tmp_path, (models, tests, calibration))["jobs"] == []


def test_work_over_the_matrix_limit_is_deferred_whole(tmp_path):
    models, tests, calibration = copy()
    tests["ext"]["shards"] = 250
    found = b.plan(tmp_path, (models, tests, calibration))
    assert len(found["jobs"]) <= b.MAX_JOBS and ("mine", "ext") in found["deferred"]


@pytest.mark.parametrize("change", ['revision = "main"', 'repo = ""', 'typo = 1'])
def test_registry_mistakes_are_refused(tmp_path, change):
    entry = {"name": '"m"', "kind": '"transformer"', "repo": '"a/b"', "revision": f'"{"0" * 40}"', "output": '"softmax"'}
    key, value = change.split(" = ")
    entry[key] = value
    (tmp_path / "models.toml").write_text("[[model]]\n" + "\n".join(f"{k} = {v}" for k, v in entry.items()))
    (tmp_path / "tests.toml").write_text("")
    with pytest.raises(ValueError):
        b.load_registry(tmp_path)


def test_table_rows_map_labels_and_scope(tmp_path):
    (tmp_path / "x.csv").write_text("t,l\nbonjour,fra\nhallo,afr\nignored,xyz\n,fra\n")
    test = {**TESTS["ext"], "labels": {"xyz": "skip"}}
    rows = b.table_rows(test, [("x.csv", tmp_path / "x.csv")], NAMES)
    assert dict(zip(rows.texts, (NAMES[i] for i in rows.labels.argmax(1)))) == {"bonjour": "fr", "hallo": "other"}
    assert b.table_rows({**test, "scope": "out"}, [("x.csv", tmp_path / "x.csv")], NAMES).texts == ["hallo"]


class Fake:
    """Knows French and German; always right, and calls Afrikaans German."""
    languages, own_thresholds = ["fr", "de"], None

    def __call__(self, texts):
        scores = np.zeros((len(texts), len(NAMES)), np.float32)
        for row, text in enumerate(texts):
            for word in text.split():
                scores[row, NAMES.index({"af": "de"}.get(word, word))] = 0.9
        return scores, scores.argmax(1).astype(np.int16)


def make_rows(texts):
    labels = np.zeros((len(texts), len(NAMES)), np.int8)
    for row, text in enumerate(texts):
        for word in text.split():
            labels[row, NAMES.index(word if word in NAMES else "other")] = 1
    return Rows(texts, labels, [str(i) for i in range(len(texts))], list(texts))


def test_shards_to_metrics(tmp_path):
    rows = make_rows(["fr", "de", "fr de", "it", "fr it", "af", "af", "de"])
    paths = []
    for shard in range(3):
        paths.append(tmp_path / f"{shard}.npz")
        np.savez(paths[-1], **b.score_shard(Fake(), rows, NAMES, "table", shard, 3, batch=1))
    merged = b.merge_shards(paths, 3)
    result = b.evaluate(merged, rows, NAMES, TESTS["ext"], {"fr": 0.5, "de": 0.5})
    tuned = result["modes"]["tuned"]
    assert tuned["in_scope"]["rows"] == 4            # rows with Italian are left out
    assert tuned["in_scope"]["macro_f1"] == 1 and tuned["in_scope"]["mix2_exact"] == 1
    assert tuned["out_of_scope"]["rejected_mean"] == 0
    assert result["modes"]["top1"]["in_scope"]["mix2_exact"] == 0
    with pytest.raises(ValueError):
        b.merge_shards(paths[:2], 3)
    with pytest.raises(ValueError):
        b.evaluate(merged, make_rows(["fr"]), NAMES, TESTS["ext"], None)


def test_table_pattern_and_texts_in_several_languages(tmp_path):
    (tmp_path / "a.csv").write_text("id1, en god dag dk\nid2, en god dag sv\nid3, hej med dig dk\n", encoding="utf-8")
    test = {"name": "t", "text": "text", "label": "label", "scheme": "iso1", "labels": {"dk": "da"},
            "pattern": r"\S+ (?P<text>.*) (?P<label>\S+)\s*"}
    files, names = [("a.csv", tmp_path / "a.csv")], b.classes()
    assert len(b.table_rows(test, files, names)) == 3
    rows = b.table_rows({**test, "one_language": True}, files, names)
    assert rows.texts == ["hej med dig"] and names[rows.labels[0].argmax()] == "da"


def test_fasttext_adds_up_the_labels_of_one_class(tmp_path, monkeypatch):
    import sys
    import types

    class Model:
        f = types.SimpleNamespace(predict=lambda text, k, low, errors: [(0.5, "__label__ekk_Latn"), (0.3, "__label__est_Latn"), (0.2, "__label__oci_Latn")])

        def get_labels(self):
            return ["__label__ekk_Latn", "__label__est_Latn", "__label__oci_Latn"]
    monkeypatch.setitem(sys.modules, "fasttext", types.SimpleNamespace(FastText=types.SimpleNamespace(), load_model=lambda path: Model()))
    monkeypatch.setattr(b, "hub_file", lambda *a: "model.bin")
    names = b.classes()
    model = b.load_model({"kind": "fasttext", "repo": "x/y", "file": "m", "revision": "0", "scheme": "iso3"}, names)
    scores, top = model(["tere\npäevast"])
    assert model.languages == ["et"] and names[top[0]] == "et"
    assert abs(scores[0][names.index("et")] - 0.8) < 1e-6 and abs(scores[0][names.index("other")] - 0.2) < 1e-6
