#!/usr/bin/env python3
"""Side-by-side comparison of our models and baseline tools on the same tests and metrics.

Reads test reports written by evaluate_model.py (one per model, ours or baseline:<name>) and,
when present, the FLORES+ and Wikipedia reports, and writes one Markdown table: one row per
acceptance criterion, one column per model.

    .venv/bin/python evaluation/compare_models.py --reports runs/a1/test-report.json ... --output runs/comparison.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from criteria_table import CRITERIA, fmt, values  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.settings import load_config  # noqa: E402


def out_of_corpus(report: dict | None, route: str) -> tuple[str, str]:
    if not report or route not in report["models"]:
        return "—", "—"
    cells = []
    for scope, key in (("in", "detection_rate"), ("out", "rejection_rate")):
        values_ = [(item["sentences"][route][key], lang) for lang, item in report["languages"].items()
                   if item.get("scope") == scope and item.get("sentences", {}).get(route, {}).get("texts")]
        if not values_:
            cells.append("—")
            continue
        mean = sum(v for v, _ in values_) / len(values_)
        worst = min(values_)
        cells.append(f"{100 * mean:.1f}% / {100 * worst[0]:.0f}% ({worst[1]})")
    return cells[0], cells[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reports", nargs="+", type=Path, required=True)
    parser.add_argument("--flores", type=Path)
    parser.add_argument("--wikipedia", type=Path)
    parser.add_argument("--config")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    targets = load_config(args.config)["evaluation"]["targets"]
    reports = [json.loads(p.read_text(encoding="utf-8")) for p in args.reports]
    flores = json.loads(args.flores.read_text()) if args.flores and args.flores.is_file() else None
    wikipedia = json.loads(args.wikipedia.read_text()) if args.wikipedia and args.wikipedia.is_file() else None

    names = [r["route"] + (f" (ep. {r['best_epoch']})" if r.get("best_epoch") is not None else "") for r in reports]
    lines = ["| Criterion | Target | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(reports)]
    per_model = [values(r["full"], targets) for r in reports]
    for i, (name, target) in enumerate(CRITERIA):
        cells = [fmt(v[i]) for v in per_model]
        if all(c == "n/a" for c in cells):
            continue
        lines.append(f"| {name} | {target} | " + " | ".join(cells) + " |")
    extra = [
        ("Macro-F1", lambda r: f"{r['full']['macro_f1']:.4f}"),
        ("Blocking criteria passed", lambda r: f"{sum(c['passed'] for c in r['checks'] if c['blocking'])}/"
                                               f"{sum(c['blocking'] for c in r['checks'])}"),
        ("First 20 characters: exact match", lambda r: f"{100 * r['first_20_characters']['single_language_exact_match']:.1f}%"),
        ("First 50 characters: exact match", lambda r: f"{100 * r['first_50_characters']['single_language_exact_match']:.1f}%"),
        ("nb/nn pair accuracy", lambda r: f"{100 * r['full']['confusion_pairs']['nb/nn']['pair_accuracy']:.1f}%"),
        ("da/nb pair accuracy", lambda r: f"{100 * r['full']['confusion_pairs']['da/nb']['pair_accuracy']:.1f}%"),
        ("hr/sl pair accuracy", lambda r: f"{100 * r['full']['confusion_pairs']['hr/sl']['pair_accuracy']:.1f}%"),
        ("Texts per second (CPU unless noted)", lambda r: f"{r['texts_per_second']:,.0f}" if r.get("texts_per_second") else "—"),
    ]
    for label, getter in extra:
        cells = []
        for r in reports:
            try:
                cells.append(getter(r))
            except (KeyError, TypeError):
                cells.append("—")
        lines.append(f"| {label} | | " + " | ".join(cells) + " |")
    for title, report in (("FLORES+ devtest", flores), ("Wikipedia article", wikipedia)):
        if report:
            pairs = [out_of_corpus(report, r["route"]) for r in reports]
            lines.append(f"| {title}: 34 languages detected (mean / worst) | | " + " | ".join(p[0] for p in pairs) + " |")
            lines.append(f"| {title}: out of scope rejected (mean / worst) | | " + " | ".join(p[1] for p in pairs) + " |")
    text = "\n".join(lines) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
