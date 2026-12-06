import random

import numpy as np

from langid32.evaluation import accepted, check_targets, macro_f1, report, tune_thresholds
from langid32.mixing import is_mixable, make_mixtures, per_anchor_counts
from langid32.out_of_corpus import normalize, paragraphs, sentences, summarize
from langid32.settings import load_config

CLASSES = ["fr", "en", "nb", "nn"]


def test_threshold_is_the_lowest_score_within_the_false_positive_budget():
    # Language 0: negatives score 0.1..0.9; with a 10% budget one negative may pass.
    negatives = np.linspace(0.1, 0.9, 10)
    scores = np.concatenate([negatives, [0.95, 0.97]])[:, None]
    labels = np.array([0] * 10 + [1, 1])[:, None]
    threshold = tune_thresholds(scores, labels, target_fpr=0.1, minimum=0.05, maximum=0.99)[0]
    assert np.isclose(sorted(negatives)[-2], threshold, atol=1e-6) or threshold > sorted(negatives)[-2]
    assert threshold <= sorted(negatives)[-1]
    false_positives = (negatives >= threshold).sum()
    assert false_positives == 1


def test_zero_budget_puts_threshold_just_above_every_negative():
    scores = np.array([[0.2], [0.4], [0.6], [0.9]])
    labels = np.array([[0], [0], [1], [1]])
    threshold = tune_thresholds(scores, labels, 0.0, 0.05, 0.95)[0]
    assert 0.4 < threshold <= 0.6
    assert tune_thresholds(scores, labels, 0.0, 0.05, 0.3)[0] == np.float32(0.3)


def _toy_report():
    labels = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1], [1, 1, 0, 0]])
    scores = np.array([[.9, .1, .1, .1], [.1, .9, .1, .1], [.1, .1, .9, .6], [.1, .1, .2, .8],
                       [.9, .4, .1, .1]])
    lengths = np.array([60, 60, 60, 30, 120])
    cfg = load_config()["evaluation"]
    cfg = dict(cfg, confusion_pairs=[["nb", "nn"]])
    return report(scores, labels, [0.5] * 4, CLASSES, lengths, ["a", "a", "b", "b", "mix"], cfg)


def test_report_counts_detections_false_positives_mixes_and_pairs():
    result = _toy_report()
    assert result["per_language"]["fr"]["detection_rate"] == 1.0
    assert result["per_language"]["nn"]["false_positive_rate"] == 0.25   # nb sentence also flagged nn
    assert result["per_language"]["nn"]["detection_rate"] is None        # only a 30-char nn sentence
    assert result["per_language"]["nn"]["short_text_detection_rate"] == 1.0
    assert result["single_language_exact_match"] == 0.75
    assert result["mixes"]["2"]["language_recall"] == 0.5
    assert result["mixes"]["2"]["exact_set"] == 0.0
    assert result["confusion_pairs"]["nb/nn"]["nb_detected_as_nn"] == 1.0
    assert result["confusion_pairs"]["nb/nn"]["pair_accuracy"] == 0.5
    assert result["by_source"]["b"]["exact_match"] == 0.5
    assert 0 < macro_f1(np.array([[.9, .1, .1, .1]]), np.array([[1, 0, 0, 0]]), 0.5) <= 1


def test_targets_fail_on_the_toy_report():
    checks = check_targets(_toy_report(), load_config()["evaluation"]["targets"])
    names = {c["criterion"]: c for c in checks}
    assert not names["false_positive_rate[nn]"]["passed"]
    assert names["short_text_detection_rate[nn]"]["blocking"] is False
    assert not accepted(checks)


def test_fresh_mixtures_label_every_included_language():
    pools = {lang: [{"text": f"{lang} sentence {i}", "id": f"{lang}{i}"} for i in range(5)]
             for lang in CLASSES}
    rows = make_mixtures(pools, CLASSES, per_anchor_counts(4, {2: .5, 3: .5}), random.Random(1),
                         split="train", seed_tag="t")
    assert len(rows) == len(CLASSES) * 4
    for row in rows:
        assert sum(row["labels"]) == row["language_count"] == len(row["languages"])
        assert all(f"{lang} sentence" in row["text"] for lang in row["languages"])
    assert is_mixable("x" * 20, 20, 180, 80) and not is_mixable("é" * 50, 20, 180, 80)


def test_out_of_corpus_sentence_splitting_and_summary():
    text = "== History ==\nWikipedia is a free encyclopedia. It was launched in 2001!\n短い\n維基百科是一個網路百科全書。它創立於2001年。"
    paras = paragraphs(text)
    assert paras[0].startswith("Wikipedia") and not any(p.startswith("=") for p in paras)
    assert sentences(paras[0], 10) == ["Wikipedia is a free encyclopedia.", "It was launched in 2001!"]
    assert len(sentences(paras[-1], 5)) == 2
    assert normalize("  Ａ  b ") == "a b"
    scores = np.array([[.9, .1, .1, .1], [.1, .1, .1, .1], [.9, .9, .1, .1]])
    inside = summarize(scores, np.full(4, .5), CLASSES, "fr")
    assert inside["detection_rate"] == 2 / 3 and inside["wrong_language_rate"] == 1 / 3
    outside = summarize(scores, np.full(4, .5), CLASSES, None)
    assert outside["rejection_rate"] == 1 / 3 and outside["detected_instead"]["fr"] == 2 / 3


def test_criterion_credit_and_readiness():
    from langid32.evaluation import criterion_credit, readiness

    assert criterion_credit(0.995, ">= 0.99") == 1.0
    assert abs(criterion_credit(0.98, ">= 0.99") - 0.5) < 1e-9      # 2x the error budget
    assert abs(criterion_credit(0.004, "<= 0.001") - 1 / 3) < 1e-9   # 4x the error budget
    assert criterion_credit(None, ">= 0.9") == 0.0
    checks = [{"criterion": "detection_rate[en]", "value": 1.0, "target": ">= 0.99", "blocking": True},
              {"criterion": "short_text_detection_rate[en]", "value": 0.0, "target": ">= 0.95", "blocking": False}]
    result = readiness(checks)
    assert result["groups"]["detection"] == 100.0
    assert result["groups"]["nb_nn"] == 0.0   # missing group counts as not met
