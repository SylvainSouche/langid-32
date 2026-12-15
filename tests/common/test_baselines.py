import numpy as np

from langid32.common.baselines import BaselineIdentifier, class_for

CLASSES = ["nb", "nn", "da", "en", "ar", "zh", "hr", "other"]


def test_label_mapping():
    assert class_for("__label__nob_Latn", "iso3", CLASSES) == "nb"
    assert class_for("__label__arz_Arab", "iso3", CLASSES) == "ar"
    assert class_for("__label__cmn_Hani", "iso3", CLASSES) == "zh"
    assert class_for("__label__fao_Latn", "iso3", CLASSES) == "other"
    assert class_for("no", "iso1", CLASSES) == "nb"
    assert class_for("sh", "iso1", CLASSES) is None   # Serbo-Croatian: not specific enough for hr
    assert class_for("un", "iso1", CLASSES) is None
    assert class_for("uk", "iso1", CLASSES[:-1]) == "other"


def test_top1_and_tuned_matrices_from_a_distribution():
    model = BaselineIdentifier("langid-py", CLASSES, "tuned")
    model._distributions = lambda texts: [[("no", 0.6), ("nb", 0.2), ("da", 0.15), ("uk", 0.05)]]
    tuned = model._matrix(["x"])
    assert np.isclose(tuned[0, CLASSES.index("nb")], 0.8)
    assert np.isclose(tuned[0, CLASSES.index("other")], 0.05)
    model.mode = "top1"
    top1 = model._matrix(["x"])
    assert top1[0].tolist() == [1, 0, 0, 0, 0, 0, 0, 0]
