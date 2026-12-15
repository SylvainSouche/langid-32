"""Threshold tuning, metrics and acceptance checks for multi-label language detection.

Every function works on a score matrix (rows x languages, values in [0, 1]) and a
label matrix of the same shape (1 present, 0 absent, -1 not scored for that row), so the
same code serves validation during training, the frozen test split and out-of-corpus tests.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

OTHER = "other"
AUGMENTED_SOURCES = ("names_only", "names_injected", "diacritics_stripped")


def tune_thresholds(scores: np.ndarray, labels: np.ndarray, target_fpr: float,
                    minimum: float, maximum: float) -> np.ndarray:
    """Per language, the lowest threshold whose false positive rate is <= target_fpr.

    The false positive rate of language L is measured on rows whose label for L is 0.
    The lowest admissible threshold detects the most true occurrences of L.
    """
    thresholds = np.full(scores.shape[1], maximum, dtype=np.float32)
    for j in range(scores.shape[1]):
        negatives = np.sort(scores[labels[:, j] == 0, j])[::-1]
        if negatives.size == 0:
            thresholds[j] = minimum
            continue
        allowed = int(np.floor(target_fpr * negatives.size))
        if allowed >= negatives.size:
            value = minimum
        else:
            # Strictly above the (allowed+1)-th highest negative score.
            value = float(np.nextafter(np.float32(negatives[allowed]), np.float32(np.inf)))
        thresholds[j] = min(max(value, minimum), maximum)
    return thresholds


def _f1(tp: np.ndarray, fp: np.ndarray, fn: np.ndarray) -> np.ndarray:
    precision = np.divide(tp, tp + fp, out=np.zeros_like(tp, dtype=float), where=(tp + fp) > 0)
    recall = np.divide(tp, tp + fn, out=np.zeros_like(tp, dtype=float), where=(tp + fn) > 0)
    return np.divide(2 * precision * recall, precision + recall,
                     out=np.zeros_like(precision), where=(precision + recall) > 0)


def macro_f1(scores: np.ndarray, labels: np.ndarray, thresholds) -> float:
    predicted = scores >= np.asarray(thresholds)
    actual = labels == 1
    tp = (predicted & actual).sum(0).astype(float)
    fp = (predicted & (labels == 0)).sum(0).astype(float)
    fn = (~predicted & actual).sum(0).astype(float)
    return float(_f1(tp, fp, fn).mean())


def _rate(numerator, denominator):
    return float(numerator) / float(denominator) if denominator else None


def expected_calibration_error(scores: np.ndarray, labels: np.ndarray, bins: int) -> float:
    known = labels.ravel() >= 0
    flat_scores, flat_labels = scores.ravel()[known], labels.ravel()[known].astype(float)
    edges = np.linspace(0.0, 1.0, bins + 1)
    index = np.clip(np.digitize(flat_scores, edges[1:-1]), 0, bins - 1)
    error = 0.0
    for b in range(bins):
        mask = index == b
        if mask.any():
            error += mask.mean() * abs(flat_scores[mask].mean() - flat_labels[mask].mean())
    return float(error)


def rank_auc(positive: np.ndarray, negative: np.ndarray) -> float | None:
    """Chance that a random positive scores above a random negative (ties count half).

    Threshold-free: 1.0 means every positive outranks every negative, 0.5 is a coin toss.
    """
    if len(positive) == 0 or len(negative) == 0:
        return None
    values = np.concatenate([positive, negative]).astype(np.float64)
    _, inverse, counts = np.unique(values, return_inverse=True, return_counts=True)
    first = np.concatenate([[0], np.cumsum(counts)[:-1]])
    ranks = (first + (counts + 1) / 2.0)[inverse]          # average rank of tied values, from 1
    n = len(positive)
    return float((ranks[:n].sum() - n * (n + 1) / 2.0) / (n * len(negative)))


def separation(scores: np.ndarray, labels: np.ndarray, classes: list[str], single: np.ndarray,
               source_array: np.ndarray, evaluation_cfg: dict) -> dict:
    """How well each language's score ranks its own sentences above a close neighbour's.

    For every confusion pair a/b, both directions (a's score on a vs b sentences, and b's on
    b vs a); for every [evaluation].separation_out_of_scope entry, an in-scope language's
    score on its sentences vs the listed out-of-scope languages' (sources oos:<code> and
    oos-heldout:<code>). Single-language, non-augmented sentences only; rows where the
    language's column is masked (-1) are left out. No threshold is involved, so this shows
    whether a model has learned the difference, not where its decision line sits.
    """
    index = {c: i for i, c in enumerate(classes)}
    actual = labels == 1
    out = {}

    def add(name, column, positive, negative):
        negative = negative & (labels[:, column] == 0)
        out[name] = {"auc": rank_auc(scores[positive, column], scores[negative, column]),
                     "positives": int(positive.sum()), "negatives": int(negative.sum())}

    for a, b in evaluation_cfg.get("confusion_pairs", []):
        if a in index and b in index:
            rows_a, rows_b = single & actual[:, index[a]], single & actual[:, index[b]]
            add(f"{a} vs {b}", index[a], rows_a, rows_b)
            add(f"{b} vs {a}", index[b], rows_b, rows_a)
    for language, codes in evaluation_cfg.get("separation_out_of_scope", []):
        if language not in index:
            continue
        wanted = {f"{prefix}{code}" for code in codes for prefix in ("oos:", "oos-heldout:")}
        negative = np.isin(source_array, list(wanted)) & (actual.sum(1) == 1)
        if negative.any():
            add(f"{language} vs {'+'.join(codes)}", index[language],
                single & actual[:, index[language]], negative)
    return out


DIGIT = re.compile(r"\d")
LATIN_WORD = re.compile(r"[A-Za-z]{2,}")


def by_content(texts: list[str], predicted: np.ndarray, actual: np.ndarray,
               rows: np.ndarray, classes: list[str]) -> dict:
    """Detection rate per language for sentences with and without digits and Latin-script words.

    Latin-script words are only a separate category for languages written in another script
    (most of their sentences have no Latin word); for the others only digits are split out.
    """
    digits = np.array([bool(DIGIT.search(t)) for t in texts])
    latin = np.array([bool(LATIN_WORD.search(t)) for t in texts])
    out = {}
    for j, language in enumerate(classes):
        if language == OTHER:
            continue
        own = rows & actual[:, j]
        if not own.any():
            continue
        if latin[own].mean() < 0.5:
            groups = {"plain": ~digits & ~latin, "digits": digits & ~latin,
                      "latin_words": latin & ~digits, "digits_and_latin_words": digits & latin}
        else:
            groups = {"plain": ~digits, "digits": digits}
        out[language] = {name: {"rows": int((own & g).sum()),
                                "detection_rate": _rate(predicted[own & g, j].sum(), (own & g).sum())}
                         for name, g in groups.items()}
    return out


def report(scores: np.ndarray, labels: np.ndarray, thresholds, classes: list[str],
           lengths: np.ndarray, sources: list[str], evaluation_cfg: dict,
           texts: list[str] | None = None) -> dict:
    """Full metric set described in docs/evaluation-policy.md."""
    thresholds = np.asarray(thresholds, dtype=np.float32)
    predicted = scores >= thresholds
    actual = labels == 1
    known = labels >= 0
    counts = actual.sum(1)
    source_array = np.asarray(sources, dtype=object)
    augmented = np.isin(source_array, AUGMENTED_SOURCES)
    other_index = classes.index(OTHER) if OTHER in classes else None
    out_of_scope_rows = actual[:, other_index] if other_index is not None else np.zeros(len(labels), bool)
    # Base metrics use original in-scope sentences; augmented copies and out-of-scope rows
    # are reported in their own sections below.
    mono = (counts == 1) & ~augmented & ~out_of_scope_rows
    targets = evaluation_cfg.get("targets", {})
    min_chars = int(targets.get("detection_min_characters", 50))
    edges = list(evaluation_cfg.get("length_bucket_edges", [20, 50, 100]))
    exact = ((predicted == actual) | ~known).all(1)
    own_detected = (predicted & actual).sum(1) == counts

    per_language = {}
    for j, language in enumerate(classes):
        rows = (mono | ((counts == 1) & out_of_scope_rows & ~augmented)) & actual[:, j]
        long_rows = rows & (lengths >= min_chars)
        short_rows = rows & (lengths >= edges[0]) & (lengths < min_chars)
        negatives = labels[:, j] == 0
        tp = (predicted[:, j] & actual[:, j]).sum()
        fp = (predicted[:, j] & negatives).sum()
        fn = (~predicted[:, j] & actual[:, j]).sum()
        per_language[language] = {
            "threshold": float(thresholds[j]),
            "detection_rate": _rate(predicted[long_rows, j].sum(), long_rows.sum()),
            "detection_support": int(long_rows.sum()),
            "short_text_detection_rate": _rate(predicted[short_rows, j].sum(), short_rows.sum()),
            "short_text_support": int(short_rows.sum()),
            "false_positive_rate": _rate(fp, negatives.sum()),
            "false_positive_support": int(negatives.sum()),
            "single_language_exact_match": _rate(exact[rows].sum(), rows.sum()),
            "f1": float(_f1(np.array([tp], float), np.array([fp], float), np.array([fn], float))[0]),
        }

    mixes = {}
    for cardinality in sorted(set(int(c) for c in counts if c > 1)):
        rows = (counts == cardinality) & ~augmented
        included = actual[rows].sum()
        mixes[str(cardinality)] = {
            "rows": int(rows.sum()),
            "language_recall": _rate((predicted[rows] & actual[rows]).sum(), included),
            "exact_set": _rate(exact[rows].sum(), rows.sum()),
        }

    bucket_names = ([f"<{edges[0]}"] + [f"{a}-{b - 1}" for a, b in zip(edges, edges[1:])]
                    + [f">={edges[-1]}"])
    bucket_index = np.digitize(lengths, edges)
    by_length = {}
    for b, name in enumerate(bucket_names):
        rows = mono & (bucket_index == b)
        by_length[name] = {"rows": int(rows.sum()),
                           "detection_rate": _rate(own_detected[rows].sum(), rows.sum()),
                           "exact_match": _rate(exact[rows].sum(), rows.sum())}

    by_source = {}
    for source in sorted(set(source_array[mono])):
        rows = mono & (source_array == source)
        by_source[source] = {"rows": int(rows.sum()),
                             "detection_rate": _rate(own_detected[rows].sum(), rows.sum()),
                             "exact_match": _rate(exact[rows].sum(), rows.sum())}

    index = {language: i for i, language in enumerate(classes)}
    pairs = {}
    for a, b in evaluation_cfg.get("confusion_pairs", []):
        ia, ib = index[a], index[b]
        rows_a, rows_b = mono & actual[:, ia], mono & actual[:, ib]
        both = rows_a | rows_b
        correct = (rows_a & predicted[:, ia] & ~predicted[:, ib]) | (rows_b & predicted[:, ib] & ~predicted[:, ia])
        pairs[f"{a}/{b}"] = {
            f"{a}_detected_as_{b}": _rate(predicted[rows_a, ib].sum(), rows_a.sum()),
            f"{b}_detected_as_{a}": _rate(predicted[rows_b, ia].sum(), rows_b.sum()),
            "pair_accuracy": _rate(correct[both].sum(), both.sum()),
        }

    in_scope = [i for i, c in enumerate(classes) if c != OTHER]
    any_in_scope = (predicted[:, in_scope] & known[:, in_scope]).any(1)
    nothing = ~predicted.any(1)
    sections = {}
    if other_index is not None:
        def oos_summary(rows):
            n = int(rows.sum())
            return {"rows": n,
                    "other_detected": _rate(predicted[rows, other_index].sum(), n),
                    "in_scope_detected": _rate(any_in_scope[rows].sum(), n),
                    "rejected_from_in_scope": _rate((~any_in_scope[rows]).sum(), n)}
        oos_mono = (counts == 1) & out_of_scope_rows & ~augmented
        seen = oos_mono & np.array([str(s).startswith("oos:") for s in source_array])
        held = oos_mono & np.array([str(s).startswith("oos-heldout:") for s in source_array])
        by_language = {}
        for source in sorted(set(source_array[oos_mono])):
            rows = oos_mono & (source_array == source)
            item = oos_summary(rows)
            confused = predicted[rows][:, in_scope].sum(0)
            item["detected_as"] = {classes[in_scope[k]]: _rate(confused[k], rows.sum())
                                   for k in np.argsort(-confused)[:3] if confused[k]}
            by_language[source] = item
        mixed = (counts > 1) & out_of_scope_rows
        sections["out_of_scope"] = {"seen": oos_summary(seen), "held_out": oos_summary(held),
                                    "in_mixes": {"rows": int(mixed.sum()),
                                                 "other_detected": _rate(predicted[mixed, other_index].sum(), mixed.sum())},
                                    "by_language": by_language}
    names_only = source_array == "names_only"
    if names_only.any():
        sections["names_only"] = {"rows": int(names_only.sum()),
                                  "nothing_detected": _rate(nothing[names_only].sum(), names_only.sum())}
    for source in ("names_injected", "diacritics_stripped"):
        rows = source_array == source
        if rows.any():
            sections[source] = {"rows": int(rows.sum()), "exact_match": _rate(exact[rows].sum(), rows.sum()),
                                "own_language_detected": _rate(own_detected[rows].sum(), rows.sum())}

    detection = [v["detection_rate"] for k, v in per_language.items()
                 if v["detection_rate"] is not None and k != OTHER]
    return {
        "rows": int(len(labels)),
        "single_language_rows": int(mono.sum()),
        "macro_f1": macro_f1(scores, labels, thresholds),
        "single_language_exact_match": _rate(exact[mono].sum(), mono.sum()),
        "minimum_detection_rate": min(detection) if detection else None,
        "maximum_false_positive_rate": max(v["false_positive_rate"] or 0.0 for v in per_language.values()),
        # Note: per_language includes "other" when present; its false positive rate is the
        # rate of in-scope or name-only text wrongly flagged as out of scope.
        "expected_calibration_error": expected_calibration_error(
            scores, labels.astype(float), int(evaluation_cfg.get("calibration_bins", 15))),
        "per_language": per_language,
        "mixes": mixes,
        "by_length": by_length,
        "by_source": by_source,
        "confusion_pairs": pairs,
        "separation": separation(scores, labels, classes, mono, source_array, evaluation_cfg),
        **({"by_content": by_content(texts, predicted, actual, mono, classes)} if texts is not None else {}),
        **sections,
    }


def load_language_targets(targets: dict) -> dict | None:
    """Per-language targets (evaluation/build_targets.py) named by targets.per_language_file."""
    name = targets.get("per_language_file")
    if not name:
        return None
    path = Path(name)
    if not path.is_absolute():
        path = Path(__file__).resolve().parents[3] / path
    return json.loads(path.read_text(encoding="utf-8"))


def check_targets(result: dict, targets: dict) -> list[dict]:
    """Compare a test report with the acceptance targets; one row per criterion."""
    checks = []

    def add(name, value, target, passed, blocking=True):
        checks.append({"criterion": name, "value": value, "target": target,
                       "passed": bool(passed) if value is not None else False,
                       "blocking": blocking})

    per = load_language_targets(targets)

    def own(measure, key, default):
        entry = (per.get(measure) or {}).get(key) if per else None
        return entry["target"] if entry else default

    languages = result["per_language"]
    for language, item in languages.items():
        fpr = item["false_positive_rate"]
        limit = own("false_positive_rate", language, targets["false_positive_rate_max"])
        add(f"false_positive_rate[{language}]", fpr, f"<= {limit}", fpr is not None and fpr <= limit)
        if language == OTHER:
            continue   # "other" has its own detection criteria below
        rate = item["detection_rate"]
        floor = own("detection_rate", language, targets["detection_rate_min"])
        add(f"detection_rate[{language}]", rate, f">= {floor}", rate is not None and rate >= floor)
        short = item["short_text_detection_rate"]
        floor = own("short_text_detection_rate", language, targets["short_text_detection_rate_min"])
        add(f"short_text_detection_rate[{language}]", short, f">= {floor}",
            short is not None and short >= floor, blocking=bool(per))
    value = result["single_language_exact_match"]
    entry = (per or {}).get("single_language_exact_match")
    floor = entry["target"] if entry else targets["single_language_exact_match_min"]
    add("single_language_exact_match", value, f">= {floor}", value is not None and value >= floor)
    mix2 = result["mixes"].get("2", {})
    add("mix2_language_recall", mix2.get("language_recall"), f">= {targets['mix2_language_recall_min']}",
        (mix2.get("language_recall") or 0) >= targets["mix2_language_recall_min"])
    add("mix2_exact_set", mix2.get("exact_set"), f">= {targets['mix2_exact_set_min']}",
        (mix2.get("exact_set") or 0) >= targets["mix2_exact_set_min"])
    for cardinality in ("3", "4", "5"):
        recall = result["mixes"].get(cardinality, {}).get("language_recall")
        add(f"mix{cardinality}_language_recall", recall, f">= {targets['mix3to5_language_recall_min']}",
            (recall or 0) >= targets["mix3to5_language_recall_min"])
    if per and per.get("pair_accuracy"):
        for name, entry in per["pair_accuracy"].items():
            pair = result["confusion_pairs"].get(name, {}).get("pair_accuracy")
            add(f"pair_accuracy[{name}]", pair, f">= {entry['target']}", (pair or 0) >= entry["target"])
    else:
        pair = result["confusion_pairs"].get("nb/nn", {}).get("pair_accuracy")
        add("nb_nn_pair_accuracy", pair, f">= {targets['nb_nn_pair_accuracy_min']}",
            (pair or 0) >= targets["nb_nn_pair_accuracy_min"])
    oos = result.get("out_of_scope")
    if oos and "out_of_scope_detection_min" in targets:
        add("out_of_scope_detection", oos["seen"]["other_detected"],
            f">= {targets['out_of_scope_detection_min']}",
            (oos["seen"]["other_detected"] or 0) >= targets["out_of_scope_detection_min"])
        add("out_of_scope_held_out_detection", oos["held_out"]["other_detected"],
            f">= {targets['out_of_scope_held_out_detection_min']}",
            (oos["held_out"]["other_detected"] or 0) >= targets["out_of_scope_held_out_detection_min"])
    names = result.get("names_only")
    if names and "names_only_rejection_min" in targets:
        add("names_only_rejection", names["nothing_detected"], f">= {targets['names_only_rejection_min']}",
            (names["nothing_detected"] or 0) >= targets["names_only_rejection_min"])
    injected = result.get("names_injected")
    if injected and "names_injected_exact_match_min" in targets:
        add("names_injected_exact_match", injected["exact_match"],
            f">= {targets['names_injected_exact_match_min']}",
            (injected["exact_match"] or 0) >= targets["names_injected_exact_match_min"])
    return checks


def accepted(checks: list[dict]) -> bool:
    return all(check["passed"] for check in checks if check["blocking"])


# Groups of blocking criteria that make up the readiness score, each weighted equally.
READINESS_GROUPS = {
    "detection": "detection_rate[",
    "false_positives": "false_positive_rate[",
    "exact_match": "single_language_exact_match",
    "mix2_recall": "mix2_language_recall",
    "mix2_exact_set": "mix2_exact_set",
    "mix3to5_recall": ("mix3_language_recall", "mix4_language_recall", "mix5_language_recall"),
    "close_pairs": ("nb_nn_pair_accuracy", "pair_accuracy["),
    "short_text": "short_text_detection_rate[",   # blocking only with per-language targets
    "out_of_scope": ("out_of_scope_detection", "out_of_scope_held_out_detection"),
    "names": ("names_only_rejection", "names_injected_exact_match"),
}


def criterion_credit(value: float | None, target: str) -> float:
    """1.0 when a criterion passes; below that, credit shrinks with how many times over its error budget it is.

    The error is 1 - value for a ">= t" target (budget 1 - t) and the value itself for a "<= t" target
    (budget t). At r = error / budget, credit = 1 / (1 + log2 r): 2x over budget gives 0.5, 4x 0.33,
    16x 0.2.
    """
    if value is None:
        return 0.0
    operator, number = target.split()
    limit = float(number)
    error, budget = (1.0 - value, 1.0 - limit) if operator == ">=" else (value, limit)
    if error <= budget:
        return 1.0
    if budget <= 0:
        return 0.0
    return 1.0 / (1.0 + float(np.log2(error / budget)))


def readiness(checks: list[dict]) -> dict:
    """One 0-100 score over the blocking criteria (100 = accepted), plus each group's score."""
    groups = {}
    for group, prefixes in READINESS_GROUPS.items():
        prefixes = (prefixes,) if isinstance(prefixes, str) else prefixes
        credits = [criterion_credit(c["value"], c["target"]) for c in checks
                   if c["blocking"] and c["criterion"].startswith(prefixes)]
        if not credits and group in ("out_of_scope", "names", "short_text"):
            continue   # no out-of-scope data or augmentation; short text not blocking
        groups[group] = 100.0 * float(np.mean(credits)) if credits else 0.0
    return {"score": float(np.mean(list(groups.values()))), "groups": groups}
