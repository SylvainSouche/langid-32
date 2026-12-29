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
    return json.loads(json.dumps(MODELS)), json.loads(json.dumps(TESTS))


def save_all(results, registry):
    models, tests = registry
    for m in models:
        for t in tests:
            path = results / "results" / t / f"{m}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"fingerprint": b.fingerprint(models[m], tests[t])}))


def test_real_registry_fits_in_one_run(tmp_path):
    models, tests = b.load_registry()
    found = b.plan(tmp_path)
    assert not found["deferred"]
    assert set(found["units"]) == {(m, t) for m in models for t in tests}


def test_a_fast_model_takes_one_job_per_test_and_keeps_its_results(tmp_path):
    models, tests = b.load_registry()
    slow = {k: v for k, v in models["a2-r18-int8"].items() if k != "shards"}
    for t in tests.values():
        assert b.shards_of(models["a2-r18-int8"], t) == 1
        assert b.fingerprint(slow, t) == b.fingerprint(models["a2-r18-int8"], t)


def test_first_run_scores_each_pair_once(tmp_path):
    found = b.plan(tmp_path, copy())
    assert len(found["units"]) == 4
    assert len(found["jobs"]) == 2 + 1 + 2 + 1


def test_only_what_changed_is_computed(tmp_path):
    save_all(tmp_path, copy())
    assert b.plan(tmp_path, copy())["jobs"] == []

    models, tests = copy()              # a new model: that model only
    models["m2"] = {**models["m1"], "name": "m2", "repo": "x/y"}
    assert {m for m, _ in b.plan(tmp_path, (models, tests))["units"]} == {"m2"}

    models, tests = copy()              # a new test: every model
    tests["new"] = {**tests["ext"], "name": "new", "repo": "x/z"}
    assert set(b.plan(tmp_path, (models, tests))["units"]) == {("m1", "new"), ("mine", "new")}

    models, tests = copy()              # new weights: everything of that model
    models["m1"]["revision"] = "9" * 40
    assert set(b.plan(tmp_path, (models, tests))["units"]) == {("m1", "corpus"), ("m1", "ext")}

    models, tests = copy()              # notes and checks recompute nothing
    models["m1"]["about"], tests["ext"]["about"] = "x", "y"
    tests["ext"].update(shards=9, sha256="z")
    assert b.plan(tmp_path, (models, tests))["jobs"] == []


def test_work_over_the_matrix_limit_is_deferred_whole(tmp_path):
    models, tests = copy()
    tests["ext"]["shards"] = 250
    found = b.plan(tmp_path, (models, tests))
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
    languages, derived_other = ["fr", "de"], None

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
    result = b.evaluate(merged, rows, NAMES, TESTS["ext"])
    fixed = result["modes"]["fixed"]
    assert fixed["in_scope"]["rows"] == 4            # rows with Italian are left out
    assert fixed["in_scope"]["macro_f1"] == 1 and fixed["in_scope"]["mix2_exact"] == 1
    assert fixed["out_of_scope"]["rejected_mean"] == 0
    assert result["modes"]["top1"]["in_scope"]["mix2_exact"] == 0
    with pytest.raises(ValueError):
        b.merge_shards(paths[:2], 3)
    with pytest.raises(ValueError):
        b.evaluate(merged, make_rows(["fr"]), NAMES, TESTS["ext"])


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


def test_npm_tool_gives_its_own_answer_and_its_scores(tmp_path, monkeypatch):
    import shutil
    if not shutil.which("node"):
        pytest.skip("needs Node")
    package = tmp_path / "node_modules" / "tinyld"
    package.mkdir(parents=True)
    (package / "index.js").write_text("""
        exports.supportedLanguages = ["fra", "nob", "swa"];
        exports.toISO2 = (code) => ({ fra: "fr", nob: "no", swa: "sw" })[code];
        exports.detectAll = (text) => text.includes("hei") ? [{ lang: "no", accuracy: 0.7 }, { lang: "fr", accuracy: 0.6 }]
          : text.includes("habari") ? [{ lang: "sw", accuracy: 1 }] : [];
        exports.detect = (text) => exports.detectAll(text)[0]?.lang ?? "";""")
    monkeypatch.setattr(b, "npm_folder", lambda model: tmp_path)
    model = b.load_model({"kind": "npm", "module": "tinyld"}, NAMES)
    scores, top = model(["hei\n\u2028\"du\" \ud83d\ude00", "habari", ""])
    assert model.languages == ["fr", "nb"]
    assert top.tolist() == [NAMES.index("nb"), -2, -1]
    assert scores[0, NAMES.index("nb")] == pytest.approx(0.7) and scores[0, NAMES.index("fr")] == pytest.approx(0.6)
    assert scores[1, NAMES.index("other")] == 1 and not scores[2].any()


def test_a_model_that_names_its_languages_itself_is_believed(tmp_path):
    class Own(Fake):
        def __call__(self, texts):
            scores, top = super().__call__(texts)
            return scores, top, np.zeros(scores.shape, bool)       # names nothing, whatever the scores
    rows = make_rows(["fr", "de", "af"])
    for shard in range(2):
        np.savez(tmp_path / f"{shard}.npz", **b.score_shard(Own(), rows, NAMES, "table", shard, 2, batch=1))
    fixed = b.evaluate(b.merge_shards(sorted(tmp_path.glob("*.npz")), 2), rows, NAMES, TESTS["ext"])["modes"]["fixed"]
    assert fixed["in_scope"]["macro_f1"] == 0 and fixed["out_of_scope"]["rejected_mean"] == 1
