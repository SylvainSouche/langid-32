#!/usr/bin/env python3
"""Compare trained routes side by side from their training, test and out-of-corpus reports.

Reads runs/<route>/training-report.json, runs/<route>/test-report.json and, when present,
runs/wikipedia.json and runs/flores.json. Writes one Markdown summary.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def pct(value, digits=1):
    return "—" if value is None else f"{100 * value:.{digits}f}%"


def out_of_corpus_rows(report: dict, routes: list[str]) -> list[str]:
    lines = []
    for scope, label in (("in", "34 languages: detected (mean / worst)"),
                         ("out", "Out of scope: rejected (mean / worst)")):
        cells = []
        for route in routes:
            values = []
            for language, item in report["languages"].items():
                s = item.get("sentences", {}).get(route)
                if item.get("scope") != scope or not s or not s.get("texts"):
                    continue
                values.append((s["detection_rate"] if scope == "in" else s["rejection_rate"], language))
            if values:
                mean = sum(v for v, _ in values) / len(values)
                worst = min(values)
                cells.append(f"{pct(mean)} / {pct(worst[0])} ({worst[1]})")
            else:
                cells.append("—")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=Path("runs"))
    parser.add_argument("--routes", nargs="+", default=["a1", "a2", "b", "b1", "b2"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    routes = [r for r in args.routes if (args.runs / r / "training-report.json").is_file()]
    training = {r: load(args.runs / r / "training-report.json") for r in routes}
    tests = {r: load(args.runs / r / "test-report.json") for r in routes}
    header = "| | " + " | ".join(r.upper() for r in routes) + " |"
    rule = "|---|" + "---:|" * len(routes)

    def row(label, getter):
        cells = []
        for r in routes:
            try:
                cells.append(getter(r))
            except (KeyError, TypeError):
                cells.append("—")
        return f"| {label} | " + " | ".join(cells) + " |"

    lines = ["# Model comparison", "", "## Training", "", header, rule,
             row("Parameters", lambda r: f"{training[r]['parameter_count']:,}"),
             row("Epochs run / best", lambda r: f"{len(training[r]['history'])} / {training[r]['best_epoch']}"),
             row("Minutes per epoch", lambda r: f"{sum(h['epoch_seconds'] for h in training[r]['history']) / len(training[r]['history']) / 60:.0f}"),
             row("Stopped because", lambda r: training[r]["stop_reason"]),
             row("Validation macro-F1", lambda r: f"{training[r]['best_validation_macro_f1']:.4f}"),
             "", "## Frozen test split", "", header, rule,
             row("Accepted", lambda r: "yes" if tests[r]["accepted"] else "no"),
             row("Blocking criteria failed", lambda r: str(sum(1 for c in tests[r]["checks"] if c["blocking"] and not c["passed"]))),
             row("Macro-F1", lambda r: f"{tests[r]['full']['macro_f1']:.4f}"),
             row("Single-language exact match", lambda r: pct(tests[r]["full"]["single_language_exact_match"], 2)),
             row("Worst detection rate (≥ 50 chars)", lambda r: pct(tests[r]["full"]["minimum_detection_rate"], 2)),
             row("Worst false positive rate", lambda r: pct(tests[r]["full"]["maximum_false_positive_rate"], 3)),
             row("First 20 characters: exact match", lambda r: pct(tests[r]["first_20_characters"]["single_language_exact_match"])),
             row("First 50 characters: exact match", lambda r: pct(tests[r]["first_50_characters"]["single_language_exact_match"]))]
    for k in ("2", "3", "4", "5"):
        lines.append(row(f"{k}-language mixes: languages detected",
                         lambda r, k=k: pct(tests[r]["full"]["mixes"][k]["language_recall"])))
    for pair in ("nb/nn", "cs/sk", "da/nb", "es/ca", "es/pt", "hr/sl", "ru/bg", "zh/ja"):
        lines.append(row(f"{pair} pair accuracy",
                         lambda r, pair=pair: pct(tests[r]["full"]["confusion_pairs"][pair]["pair_accuracy"])))
    for name in ("wikipedia", "flores"):
        report = load(args.runs / f"{name}.json")
        if report:
            present = [r for r in routes if r in report["models"]]
            lines += ["", f"## Out of corpus — {'Wikipedia article' if name == 'wikipedia' else 'FLORES+ devtest'}",
                      "", "| | " + " | ".join(r.upper() for r in present) + " |",
                      "|---|" + "---|" * len(present)] + out_of_corpus_rows(report, present)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
