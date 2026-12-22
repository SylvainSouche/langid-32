import numpy as np

from langid32.common.prepared import Rows
from langid32.evaluation.shared_text import accept_shared

CLASSES = ["fr", "hr", "other"]
WORDS = {"tisuća": frozenset({"hr"}), "uslov": frozenset({"bs", "sr"})}


def rows(*items):
    return Rows([t for _, t, _, _ in items], np.array([l for _, _, l, _ in items], np.int8),
                [i for i, *_ in items], [s for *_, s in items])


def test_second_answer_is_accepted_only_when_the_words_allow_it():
    given = rows(("a", "Dobar dan", [0, 1, 0], "news"), ("b", "tisuća ljudi", [0, 1, 0], "news"),
                 ("c", "Dobar dan svima", [0, 0, 1], "oos:bos_Latn"), ("d", "uslov", [0, 0, 1], "oos:srp_Latn"),
                 ("e", "Добар дан", [0, 0, 1], "oos:srp_Cyrl"), ("f", "Bonjour", [1, 0, 0], "news"),
                 ("g", "uslov", [0, 1, 0], "news"))
    out = accept_shared(given, CLASSES, {}, WORDS)
    assert out.labels.tolist() == [[0, 1, -1], [0, 1, 0], [0, -1, 1], [0, 0, 1], [0, 0, 1], [1, 0, 0], [0, 1, 0]]
    assert given.labels.min() == 0                      # the given rows are left as they were


def test_mixes_and_copies_follow_their_sentences():
    given = rows(("a", "Dobar dan", [0, 1, 0], "news"), ("b", "tisuća", [0, 1, 0], "news"),
                 ("f", "Bonjour", [1, 0, 0], "news"), ("c", "Dobar dan svima", [0, 0, 1], "oos:bos_Latn"),
                 ("m1", "Bonjour Dobar dan", [1, 1, 0], "mix"), ("m2", "Bonjour tisuća", [1, 1, 0], "mix"),
                 ("m3", "Bonjour Dobar dan svima", [1, 0, 1], "mix"), ("m4", "tisuća Dobar dan svima", [0, 1, 1], "mix"),
                 ("n", "Dobar dan Pierre", [0, 1, 0], "names_injected"))
    parts = {"m1": ["f", "a"], "m2": ["f", "b"], "m3": ["f", "c"], "m4": ["b", "c"], "n": ["a"]}
    out = accept_shared(given, CLASSES, parts, WORDS).labels.tolist()
    assert out[4:] == [[1, 1, -1], [1, 1, 0], [1, -1, 1], [0, 1, 1], [0, 1, -1]]
