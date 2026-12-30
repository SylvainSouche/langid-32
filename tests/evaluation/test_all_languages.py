"""Every output scored as a language: labels of close languages, of shared sentences and of mixes."""
import importlib.util
from pathlib import Path

import numpy as np

from langid32.common.prepared import Rows

spec = importlib.util.spec_from_file_location("eval_all_languages", Path(__file__).resolve().parents[2] / "evaluation/eval_all_languages.py")
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)
CLASSES, CODES = ["es", "hr", "other"], ["glg_Latn", "bos_Latn", "srp_Latn"]
NAMES = ["es", "hr", *CODES, "other"]
WORDS = {"tisuća": frozenset({"hr"}), "uslov": frozenset({"bs", "sr"})}


def test_labels_of_close_shared_and_mixed_texts():
    texts = ["hola", "dobar dan", "tisuća", "bo día", "uslov", "saluton", "hola bo día", "tisuća saluton", "hola lost"]
    ours = [[1, 0, 0], [0, 1, 0], [0, 1, 0], [0, 0, 1], [0, 0, 1], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 0, 1]]
    sources = ["web", "web", "web", "oos:glg_Latn", "oos:bos_Latn", "oos:epo_Latn", "mix", "mix", "mix"]
    ids = [str(i) for i in range(len(texts))]
    parts = {"6": ["0", "3"], "7": ["2", "5"], "8": ["0", "gone"]}
    labels = e.all_labels(Rows(texts, np.array(ours, dtype=np.int8), ids, sources), CLASSES, CODES, NAMES, parts, WORDS)
    assert labels.tolist() == [[1, 0, 0, 0, 0, 0], [0, 1, 0, -1, -1, 0], [0, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, 1, -1, 0],
                               [0, 0, 0, 0, 0, 1], [1, 0, 1, 0, 0, 0], [0, 1, 0, 0, 0, 1], [-1] * 6]


def test_a_second_right_answer_is_no_error():
    labels = np.array([[0, 1, 0, -1, -1, 0]] * 4)
    named = np.array([[0, 1, 0, 0, 0, 0], [0, 1, 0, 1, 1, 0], [0, 0, 0, 1, 0, 0], [1, 1, 0, 0, 0, 0]], dtype=bool)
    assert e.right(named, labels).tolist() == [True, True, False, False]
    found = e.language_scores(named, labels, ["x" * 60] * 4, NAMES)
    assert found["hr"]["detected_long"] == 0.75 and found["bos_Latn"]["false_positives"] == 0 and found["es"]["false_positives"] == 0.25


def test_serbian_in_latin_script():
    assert e.to_latin("Љубав, џеп и ЊЕГОШ. Ђак 5") == "Ljubav, džep i NJEGOŠ. Đak 5"


def test_built_mixes_have_both_languages_and_no_close_pair():
    names = ["es", "fr", "glg_Latn", "other"]
    texts = [f"{n} sentence number {i:02d}" for n in names for i in range(5)]
    labels = np.repeat(np.eye(4, dtype=np.int8), 5, axis=0)
    mixes, truth, pairs = e.built_mixes(texts, labels, names, {"glg_Latn": {"es"}}, each=5)
    assert len(mixes) == 15 and (truth.sum(1) == 2).all() and not truth[:, 3].any()
    assert all(other == "fr" for name, other in pairs if name == "glg_Latn")
    assert all(name in text and other in text for text, (name, other) in zip(mixes, pairs))
