"""The fixed decision rule, and its copy in the stand-alone runtime."""
import numpy as np

from langid32 import runtime
from langid32.common import decision


def named(scores, derived=None):
    return np.flatnonzero(decision.decide(np.array([scores]), derived)[0]).tolist()


def test_a_language_needs_half_the_confidence_and_a_clear_lead():
    assert named([0.9, 0.1, 0.0]) == [0]
    assert named([0.49, 0.0, 0.0]) == []             # not confident
    assert named([0.52, 0.48, 0.0]) == []            # a coin toss names neither
    assert named([0.9, 0.49, 0.0]) == [0]


def test_a_mix_names_every_confident_language():
    assert named([0.9, 0.8, 0.1]) == [0, 1]
    assert named([0.9, 0.6, 0.45]) == [0]            # the second is too close to the one left out


def test_an_other_derived_from_the_scores_is_no_rival():
    assert named([0.55, 0.0, 0.45]) == []
    assert named([0.55, 0.0, 0.45], derived=2) == [0]
    assert named([0.1, 0.0, 0.9], derived=2) == [2]


def test_no_text():
    assert decision.decide(np.zeros((0, 3))).shape == (0, 3)


def test_the_runtime_uses_the_same_rule():
    scores = np.random.default_rng(0).random((5000, 6)).astype(np.float32)
    assert (runtime.CONFIDENCE, runtime.LEAD) == (decision.CONFIDENCE, decision.LEAD)
    for derived in (None, 5):
        assert np.array_equal(runtime.decide(scores, derived), decision.decide(scores, derived))
