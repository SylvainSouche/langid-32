#!/usr/bin/env python3
"""One row per acceptance criterion, one column per model, on the screening validation sample.

Also asks, for each model, which few languages hold it back: languages are removed greedily
(the one whose removal raises the readiness score most, up to --drop of them) as if the model
covered only the remaining languages: their rows, mixes containing them and their score column
are left out. Raw scores are cached in runs/screening-scores/ so reruns are quick.

    .venv/bin/python evaluation/criteria_table.py [--checkpoints a1/best a2/best b/best]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from langid32.common.decision import decide  # noqa: E402
from langid32.common.metrics import check_targets, readiness, report  # noqa: E402
from langid32.evaluation.identifiers import load_identifier  # noqa: E402
from langid32.training.inference import LanguageIdentifier, derived_other  # noqa: E402
from langid32.common.settings import load_config  # noqa: E402
from langid32.common.prepared import load_prepared  # noqa: E402
from screen_models import sample  # noqa: E402

CRITERIA = [
    ("Detection rate, each language, ≥ 50 chars", "≥ 99%"),
    ("False positive rate, each language", "≤ 0.1%"),
    ("Single-language exact match", "≥ 98%"),
    ("2-language mixes: languages detected", "≥ 95%"),
    ("2-language mixes: exact set", "≥ 85%"),
    ("3–5-language mixes: languages detected", "≥ 90%"),
    ("nb/nn pair accuracy", "≥ 90%"),
    ("Short text (< 50 chars) detection (not blocking)", "≥ 95%"),
    ("Out of scope, seen languages: other detected", "≥ 95%"),
    ("Out of scope, held-out languages: other detected", "≥ 80%"),
    ("Name-only fragments: nothing detected", "≥ 95%"),
    ("Names inserted: exact match", "≥ 95%"),
]


def evaluate(scores, labels, lengths, sources, named, classes, cfg, drop=()):
    keep_cols = [i for i, c in enumerate(classes) if c not in drop]
    sub_labels = labels[:, keep_cols]
    rows = np.flatnonzero(labels.sum(1) == sub_labels.sum(1))   # rows using only kept languages
    sub_classes = [classes[i] for i in keep_cols]
    sub_cfg = dict(cfg, confusion_pairs=[p for p in cfg.get("confusion_pairs", [])
                                         if p[0] not in drop and p[1] not in drop])
    full = report(scores[rows][:, keep_cols], sub_labels[rows], named[rows][:, keep_cols],
                  sub_classes, lengths[rows], [sources[i] for i in rows], sub_cfg)
    checks = check_targets(full, cfg["targets"])
    groups = readiness(checks)["groups"]
    if "nb/nn" not in full["confusion_pairs"]:
        groups.pop("nb_nn")   # criterion does not apply without nb or nn
    return full, checks, float(np.mean(list(groups.values())))


def values(full: dict, targets: dict) -> list[dict]:
    """The eight criteria for one evaluation, with pass/fail and the languages that fail."""
    per = {k: v for k, v in full["per_language"].items() if k != "other"}
    mixes = full["mixes"]

    def per_language(key, target, higher_is_better):
        items = [(v[key], k) for k, v in per.items() if v[key] is not None]
        failing = sorted((x for x in items if (x[0] < target if higher_is_better else x[0] > target)),
                         reverse=not higher_is_better)
        worst = min(items) if higher_is_better else max(items)
        return {"value": worst[0], "worst": worst[1], "passed": not failing,
                "failing": failing, "count": len(items)}

    def single(value, target):
        return {"value": value, "passed": value is not None and value >= target}

    recall35 = [mixes[k]["language_recall"] for k in ("3", "4", "5") if k in mixes]
    pair = full["confusion_pairs"].get("nb/nn", {}).get("pair_accuracy")
    return [
        per_language("detection_rate", targets["detection_rate_min"], True),
        per_language("false_positive_rate", targets["false_positive_rate_max"], False),
        single(full["single_language_exact_match"], targets["single_language_exact_match_min"]),
        single(mixes["2"]["language_recall"], targets["mix2_language_recall_min"]),
        single(mixes["2"]["exact_set"], targets["mix2_exact_set_min"]),
        single(min(recall35), targets["mix3to5_language_recall_min"]) | {"all": recall35},
        single(pair, targets["nb_nn_pair_accuracy_min"]) if pair is not None else {"value": None, "passed": None},
        per_language("short_text_detection_rate", targets["short_text_detection_rate_min"], True),
        *optional(full, targets),
    ]


def optional(full: dict, targets: dict) -> list[dict]:
    """Criteria for models trained with the out-of-scope set and augmentation (n/a otherwise)."""
    def item(value, key):
        if value is None or key not in targets:
            return {"value": None, "passed": None}
        return {"value": value, "passed": value >= targets[key]}
    oos = full.get("out_of_scope") or {}
    return [item((oos.get("seen") or {}).get("other_detected"), "out_of_scope_detection_min"),
            item((oos.get("held_out") or {}).get("other_detected"), "out_of_scope_held_out_detection_min"),
            item((full.get("names_only") or {}).get("nothing_detected"), "names_only_rejection_min"),
            item((full.get("names_injected") or {}).get("exact_match"), "names_injected_exact_match_min")]


def fmt(v: dict, digits=1) -> str:
    if v["value"] is None:
        return "n/a"
    mark = "✅" if v["passed"] else "❌"
    text = f"{100 * v['value']:.{digits}f}%"
    if "worst" in v:
        passing = v["count"] - len(v["failing"])
        text += f" ({v['worst']}) · {passing}/{v['count']} pass"
    if "all" in v:
        text = "/".join(f"{100 * x:.0f}" for x in v["all"]) + "%"
    return f"{mark} {text}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=Path("runs"))
    parser.add_argument("--data", type=Path, default=Path("runs/training-data"))
    parser.add_argument("--checkpoints", nargs="+", default=["a1/best", "a2/best", "b/best"],
                        help="Keys under --runs (a1/best …) and/or baseline:<name>[:top1]")
    parser.add_argument("--config")
    parser.add_argument("--per-language", type=int, default=400)
    parser.add_argument("--per-mix", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--drop", type=int, default=3, help="Languages to remove greedily")
    parser.add_argument("--subsets", nargs="*", default=["nb+nn+da", "nb+nn+da+en"],
                        help="Fixed language groups to leave out as well, '+'-separated")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--output", type=Path, default=Path("runs/criteria"))
    args = parser.parse_args()

    cfg = load_config(args.config)["evaluation"]
    _, classes, splits = load_prepared(args.data)
    rows = sample(splits["validation"], args.per_language, args.per_mix, args.seed)
    del splits
    lengths, labels = rows.lengths, rows.labels
    cache = args.runs / "screening-scores"
    cache.mkdir(parents=True, exist_ok=True)
    tag = f"{args.per_language}-{args.per_mix}-{args.seed}"
    result = {"classes": classes, "rows": len(rows), "models": {}}
    for key in args.checkpoints:
        if key.startswith("baseline:"):
            model = load_identifier(key, classes)
            scores, derived, epoch = model.scores(rows.texts), None, None
            stored = None
        else:
            path = args.runs / f"{key}.pt"
            stamp = int(path.stat().st_mtime)
            stored = cache / f"{key.replace('/', '_')}-{tag}-{stamp}-fixed.npz"
        if stored is None:
            pass
        elif stored.is_file():
            data = np.load(stored)
            scores, derived, epoch = data["scores"], int(data["derived"]), int(data["epoch"])
        else:
            model = LanguageIdentifier(path, device=args.device)
            scores, derived, epoch = model.scores(rows.texts), derived_other(model.hyper), model.epoch
            np.savez_compressed(stored, scores=scores, derived=-1 if derived is None else derived, epoch=epoch)
        named = decide(scores, derived if derived is not None and derived >= 0 else None)
        full, checks, score = evaluate(scores, labels, lengths, rows.sources, named, classes, cfg)
        steps, dropped = [], []
        for _ in range(args.drop):
            best = None
            for language in classes:
                if language in dropped:
                    continue
                _, c, s = evaluate(scores, labels, lengths, rows.sources, named, classes, cfg,
                                   dropped + [language])
                if best is None or s > best[1]:
                    best = (language, s)
            dropped.append(best[0])
            sub, sub_checks, sub_score = evaluate(scores, labels, lengths, rows.sources, named,
                                                  classes, cfg, dropped)
            steps.append({"dropped": list(dropped), "readiness": sub_score,
                          "criteria": values(sub, cfg["targets"])})
            print(f"{key}: without {'+'.join(dropped)} readiness {sub_score:.1f}", flush=True)
        for subset in args.subsets:
            group = subset.split("+")
            sub, _, sub_score = evaluate(scores, labels, lengths, rows.sources, named, classes, cfg, group)
            steps.append({"dropped": group, "readiness": sub_score, "fixed": True,
                          "criteria": values(sub, cfg["targets"])})
        result["models"][key] = {"epoch": epoch, "readiness": score,
                                 "criteria": values(full, cfg["targets"]), "without": steps}
        print(f"{key} (epoch {epoch}): readiness {score:.1f}", flush=True)

    args.output.with_suffix(".json").write_text(json.dumps(result, indent=1, default=float) + "\n",
                                                encoding="utf-8")
    keys = list(result["models"])
    def heading(k):
        epoch = result["models"][k]["epoch"]
        return k.removeprefix("baseline:") + (f" (epoch {epoch})" if epoch is not None else "")
    lines = ["| Criterion | Target | " + " | ".join(heading(k) for k in keys) + " |",
             "|---|---|" + "---|" * len(keys)]
    for i, (name, target) in enumerate(CRITERIA):
        lines.append(f"| {name} | {target} | " + " | ".join(fmt(result["models"][k]["criteria"][i]) for k in keys) + " |")
    for k in keys:
        lines += ["", f"## {k}: languages holding it back", "",
                  "| Without | Readiness | " + " | ".join(n for n, _ in CRITERIA) + " |",
                  "|---|---:|" + "---|" * len(CRITERIA),
                  f"| (all 34) | {result['models'][k]['readiness']:.1f} | "
                  + " | ".join(fmt(v) for v in result["models"][k]["criteria"]) + " |"]
        for step in result["models"][k]["without"]:
            lines.append(f"| {'+'.join(step['dropped'])}{' (fixed)' if step.get('fixed') else ''} | {step['readiness']:.1f} | "
                         + " | ".join(fmt(v) for v in step["criteria"]) + " |")
        failing = result["models"][k]["criteria"]
        lines += ["", "Failing languages — detection: "
                  + ", ".join(f"{l} {100 * v:.1f}" for v, l in sorted(failing[0]["failing"])),
                  "", "Failing languages — false positives: "
                  + ", ".join(f"{l} {100 * v:.2f}" for v, l in failing[1]["failing"])]
    text = "\n".join(lines) + "\n"
    args.output.with_suffix(".md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
