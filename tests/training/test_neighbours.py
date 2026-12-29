"""Mode neighbours: close out-of-scope languages with outputs of their own, answered as "other"."""
import importlib.util
import json
from argparse import Namespace
from pathlib import Path

import numpy as np
import pytest

from langid32.training.inference import named_from_raw, neighbour_decision, output_count, public_scores
from langid32.training.train import FAR, internal_targets

# columns: es, pt, other (index 2); neighbours glg_Latn, ast_Latn
HYPER = {"oos_output": "neighbours", "other_index": 2, "oos_groups": ["glg_Latn", "ast_Latn"]}


def test_targets_neighbour_far_and_unknown():
    labels = np.array([[1, 0, 0], [0, 0, 1], [0, 0, 1], [1, 0, 1]], dtype=np.int8)
    groups = np.array([-1, 0, FAR, -2])
    assert internal_targets(labels, groups, "neighbours", 2, 2).tolist() == [
        [1, 0, 0, 0],      # Spanish: no neighbour
        [0, 0, 1, 0],      # Galician
        [0, 0, 0, 0],      # a far language: none of ours, none of the neighbours
        [1, 0, -1, -1]]    # a mix with an out-of-scope piece of unknown language


def test_answers_read_neighbours_as_other():
    assert output_count(HYPER, 3) == 4
    raw = np.array([[0.90, 0.05, 0.10, 0.02],    # Spanish, clear
                    [0.55, 0.05, 0.45, 0.02],    # Spanish but Galician close: lead 0.1, not named
                    [0.30, 0.05, 0.90, 0.02],    # Galician: other
                    [0.05, 0.02, 0.85, 0.80],    # Galician or Asturian: other either way
                    [0.02, 0.03, 0.01, 0.02],    # a far language: other (derived)
                    [0.55, 0.10, 0.10, 0.05]],   # weak Spanish: named, the derived other is no rival
                   dtype=np.float32)
    scores, named = named_from_raw(raw, HYPER)
    assert named.tolist() == [[True, False, False], [False, False, False], [False, False, True],
                              [False, False, True], [False, False, True], [True, False, False]]
    assert np.allclose(scores[:, 2], [0.10, 0.45, 0.90, 0.85, 0.97, 0.45])
    assert np.allclose(public_scores(raw, HYPER), scores)
    # Both at 0.5 or more: both named, a mix (Spanish and "other"), as the rule does for any two.
    assert named_from_raw(np.array([[0.6, 0.05, 0.5, 0.02]], dtype=np.float32), HYPER)[1].tolist() == [[True, False, True]]
    # The neighbours kept apart: two close neighbours name neither (the fixed rule, unchanged).
    ext, named_ext = neighbour_decision(raw, HYPER, merge=False)
    assert ext.shape == (6, 5)
    assert named_ext[2].tolist() == [False, False, True, False, False]
    assert named_ext[3].tolist() == [False, False, True, True, False]   # both at 0.5 or more: a mix
    assert named_ext[4].tolist() == [False, False, False, False, True]


def load_script(name):
    path = Path(__file__).resolve().parents[2] / "evaluation" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_relabel_moves_neighbour_rows_out_of_other():
    relabel = load_script("eval_neighbours").relabel
    labels = np.array([[1, 0, 0], [0, 0, 1], [0, 0, 1], [1, 0, 1], [0, 0, 1]], dtype=np.int8)
    sources = ["x", "oos:glg_Latn", "oos:abk_Cyrl", "mix", "oos-heldout:kat_Geor"]
    out = relabel(labels, sources, ["es", "pt", "other"], ["glg_Latn", "ast_Latn"])
    # columns: es, pt, glg_Latn, ast_Latn, other
    assert out.tolist() == [[1, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 1], [1, 0, -1, -1, 1], [0, 0, 0, 0, 1]]


@pytest.mark.parametrize("own_other", [False, True])
def test_training_and_both_evaluations(tmp_path, own_other):
    pytest.importorskip("torch")
    import pyarrow as pa
    import pyarrow.parquet as pq
    from langid32.training.inference import LanguageIdentifier
    from langid32.training.train import train

    classes = ["es", "pt", "other"]
    data = tmp_path / "data"
    data.mkdir()
    words = {"es": "el perro come la manzana", "pt": "o cão come a maçã", "glg_Latn": "o can come a mazá",
             "ast_Latn": "el perru come la mazana", "abk_Cyrl": "ажәа ахаҭа"}
    mono = []
    for split in ("train", "validation", "test"):
        for k in range(12):
            for code, text in words.items():
                language = code if code in classes else "other"
                source = "leipzig_news" if code in classes else f"oos:{code}"
                row_id = f"{split}-{code}-{k}" if code in classes else f"oos:{code}:{split}{k}"
                mono.append({"id": row_id, "text": f"{text} {k}", "split": split, "languages": [language],
                             "labels": [int(c == language) for c in classes], "source_ids": [row_id],
                             "language_count": 1, "source": source})
    pq.write_table(pa.Table.from_pylist(mono), data / "monolingual.parquet")
    (data / "dataset-manifest.json").write_text(json.dumps({"language_order": classes}))
    for cardinality in (2, 3, 4, 5):
        rows = [{"id": f"{split}-{cardinality}", "text": "el perro o cão", "split": split, "languages": ["es", "pt"],
                 "labels": [1, 1, 0], "source_ids": ["a", "b"], "language_count": 2, "source": "mix"}
                for split in ("train", "validation", "test")]
        pq.write_table(pa.Table.from_pylist(rows), data / f"multilingual_{cardinality}.parquet")
    args = Namespace(seed=7, device="cpu", data=str(data), route="a2", max_epochs=2, batch_size=16,
                     learning_rate=0.01, schedule="plateau", warmup_steps=0, max_bytes=64, ngram_buckets=256,
                     embedding_dimension=8, hidden_dimension=16, patience=2, min_delta=0.0, fresh_mixing=True,
                     mix_share=0.0, output=str(tmp_path / "run"), out_of_scope_output="neighbours",
                     neighbour_codes=["glg_Latn", "ast_Latn"], own_other=own_other)
    train(args)
    model = LanguageIdentifier(tmp_path / "run" / "best.pt", device="cpu")
    assert model.hyper["oos_groups"] == ["glg_Latn", "ast_Latn"] + ["other"] * own_other
    scores = model.scores(["o can come a mazá 3", "el perro come 1"])
    assert scores.shape == (2, 3) and model.decide(scores).shape == (2, 3)
    with pytest.raises(ValueError):
        model.decide(scores.copy())
    result = load_script("eval_neighbours").evaluate(tmp_path / "run" / "best.pt", data, None, "test")
    assert result["classes"] == ["es", "pt", "glg_Latn", "ast_Latn", "other"]
    assert result["answers_by_language"]["glg_Latn"]["rows"] == 12
    assert set(result["full"]["per_language"]) >= {"glg_Latn", "ast_Latn", "other"}


def test_targets_row_valid_in_several_neighbours():
    labels = np.array([[1, 0, 1], [0, 0, 1]], dtype=np.int8)
    groups = np.array([0, 0])
    # Spanish and Galician; Galician and Asturian
    assert internal_targets(labels, groups, "neighbours", 2, 2, {0: [0], 1: [0, 1]}).tolist() == [
        [1, 0, 1, 0], [0, 0, 1, 1]]


def test_a_sentence_valid_in_several_languages_is_trained_every_epoch():
    """Round 17 left out its 11,417 such rows: they were taken for prepared mixes."""
    from langid32.common.prepared import Rows
    from langid32.training.train import every_epoch, sentences
    ids = ["a", "oos:bos_Latn:b", "oos:bos_Latn+srp_Latn:c", "oos:bos_Latn+glg_Latn:d", "e", "names_only:f"]
    labels = np.array([[1, 0], [1, 1], [1, 1], [0, 1], [1, 1], [0, 0]], dtype=np.int8)
    rows = Rows(["x"] * 6, labels, ids, ["leipzig_news", "oos:bos_Latn", "oos:bos_Latn+srp_Latn", "oos:bos_Latn+glg_Latn", "mix", "names_only"])
    assert sentences(rows).tolist() == [True, True, True, True, False, True]
    assert every_epoch(rows, ["bos_Latn", "srp_Latn"]).tolist() == [False, True, True, False, False, False]


def test_presence_knows_rows_valid_in_several_neighbours():
    from langid32.training import clusters
    group = clusters.resolve(["hr,bos_Latn,srp_Latn"], ["hr", "sl", "other"], "neighbours", 2)
    labels = np.array([[0, 0, 1], [1, 0, 1], [0, 0, 1]], dtype=np.int8)
    assert clusters.presence_labels(labels, ["oos:bos_Latn+srp_Latn", "oos:bos_Latn", "oos:glg_Latn"], group, 2)[:, 0].tolist() == [1, 1, 0]


OWN = {**HYPER, "oos_groups": ["glg_Latn", "ast_Latn", "other"]}


def test_other_keeps_its_own_output():
    labels = np.array([[1, 0, 0], [0, 0, 1], [0, 0, 1], [1, 0, 1], [1, 0, -1], [0, 0, 0]], dtype=np.int8)
    groups = np.array([-1, 0, FAR, -2, -1, -1])
    assert internal_targets(labels, groups, "neighbours", 2, 3, own_other=True).tolist() == [
        [1, 0, 0, 0, 0],       # Spanish
        [0, 0, 1, 0, 1],       # Galician: itself and other
        [0, 0, 0, 0, 1],       # a far language
        [1, 0, -1, -1, 1],     # a mix with an unknown language: other is known, the neighbours are not
        [1, 0, -1, -1, -1],    # other neither trained nor scored
        [0, 0, 0, 0, 0]]       # names only: nothing
    assert output_count(OWN, 3) == 5
    raw = np.array([[0.90, 0.05, 0.10, 0.02, 0.05],     # Spanish
                    [0.30, 0.05, 0.90, 0.02, 0.95],     # Galician: other
                    [0.02, 0.03, 0.01, 0.02, 0.90],     # a far language: other
                    [0.02, 0.03, 0.01, 0.02, 0.05],     # names only: nothing, no derived other
                    [0.95, 0.03, 0.01, 0.02, 0.90]],    # Spanish mixed with a far language: both
                   dtype=np.float32)
    scores, named = named_from_raw(raw, OWN)
    assert named.tolist() == [[True, False, False], [False, False, True], [False, False, True],
                              [False, False, False], [True, False, True]]
    assert np.allclose(scores[:, 2], [0.10, 0.95, 0.90, 0.05, 0.90])
    ext, apart = neighbour_decision(raw, OWN, merge=False)
    assert ext.shape == (5, 5)
    assert apart[1].tolist() == [False, False, True, False, False]     # Galician by its name, not also "other"
    assert apart[2].tolist() == [False, False, False, False, True]
