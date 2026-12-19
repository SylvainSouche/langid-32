#!/usr/bin/env python3
"""Per-language acceptance targets from the best existing tool on the same test split.

"Do better with less" means matching the best general tool where it is strong and keeping our
own ambition where the tools do better than it. For every language (and close pair) and
every measure, the target is

    detection-type measures:   min(ambition, best tool - noise)
    false positive rate:       max(budget,   best tool + noise)

where "best tool" is the best value any scored tool reaches on that cell (each tool with its
cut-offs tuned on our validation split, as our models were until round 14), and "noise" is the
95% half-width of that measurement (1.96 x sqrt(p(1-p)/n)), so a model is not failed by
sampling noise alone. Ambitions are the absolute targets of [evaluation.targets]. Measures
the tools are not built for (mixed-language text, names, "other") keep their absolute targets.

    python evaluation/build_targets.py --reports runs/r2/baselines/*/test-report.json \
        --output config/targets-per-language.json --basis "round-2 test split, release a6bc1a9f"
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from langid32.common.settings import load_config  # noqa: E402

OTHER = "other"


def noise(p: float, n: int) -> float:
    return 1.96 * math.sqrt(max(p * (1 - p), 1e-12) / n) if n else 0.0


def best_cell(cells: list[tuple[str, float, int]], higher_is_better: bool):
    cells = [c for c in cells if c[1] is not None and c[2]]
    if not cells:
        return None
    return (max if higher_is_better else min)(cells, key=lambda c: c[1])


def build(reports: dict[str, dict], targets: dict) -> dict:
    languages = sorted({l for r in reports.values() for l in r["per_language"] if l != OTHER})
    out = {"detection_rate": {}, "short_text_detection_rate": {}, "false_positive_rate": {},
           "pair_accuracy": {}, "single_language_exact_match": None}

    def detection_like(measure, support_key, ambition, language):
        cells = [(tool, r["per_language"][language].get(measure), r["per_language"][language].get(support_key))
                 for tool, r in reports.items() if language in r["per_language"]]
        best = best_cell(cells, True)
        if best is None:
            return None
        tool, value, n = best
        margin = noise(value, n)
        return {"target": round(min(ambition, value - margin), 4), "ambition": ambition,
                "best_tool": tool, "best_value": round(value, 4), "noise": round(margin, 4), "n": n}

    for language in languages:
        out["detection_rate"][language] = detection_like(
            "detection_rate", "detection_support", targets["detection_rate_min"], language)
        out["short_text_detection_rate"][language] = detection_like(
            "short_text_detection_rate", "short_text_support", targets["short_text_detection_rate_min"], language)
        cells = []
        for tool, r in reports.items():
            item = r["per_language"].get(language)
            if item and item.get("false_positive_rate") is not None:
                negatives = item.get("false_positive_support") or r["rows"] - (item.get("detection_support") or 0)
                cells.append((tool, item["false_positive_rate"], negatives))
        best = best_cell(cells, False)
        if best:
            tool, value, n = best
            margin = noise(value, n)
            budget = targets["false_positive_rate_max"]
            out["false_positive_rate"][language] = {
                "target": round(max(budget, value + margin), 5), "budget": budget, "best_tool": tool,
                "best_value": round(value, 5), "noise": round(margin, 5), "n": n}
    pairs = sorted({p for r in reports.values() for p in r["confusion_pairs"]})
    pair_ambition = targets.get("pair_accuracy_min", 0.98)
    for pair in pairs:
        a, b = pair.split("/")
        cells = []
        for tool, r in reports.items():
            value = r["confusion_pairs"].get(pair, {}).get("pair_accuracy")
            n = sum((r["per_language"].get(x, {}).get("detection_support") or 0) for x in (a, b))
            cells.append((tool, value, n))
        best = best_cell(cells, True)
        if best:
            tool, value, n = best
            margin = noise(value, n)
            out["pair_accuracy"][pair] = {"target": round(min(pair_ambition, value - margin), 4),
                                          "ambition": pair_ambition, "best_tool": tool,
                                          "best_value": round(value, 4), "noise": round(margin, 4), "n": n}
    cells = [(tool, r["single_language_exact_match"], r.get("single_language_rows")) for tool, r in reports.items()]
    best = best_cell(cells, True)
    if best:
        tool, value, n = best
        margin = noise(value, n)
        ambition = targets["single_language_exact_match_min"]
        out["single_language_exact_match"] = {"target": round(min(ambition, value - margin), 4),
                                              "ambition": ambition, "best_tool": tool,
                                              "best_value": round(value, 4), "noise": round(margin, 4), "n": n}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reports", nargs="+", required=True, help="Tool test reports (test-report.json)")
    parser.add_argument("--output", required=True)
    parser.add_argument("--basis", required=True, help="Which test split the reports were scored on")
    parser.add_argument("--config", default="config/langid32.toml")
    args = parser.parse_args()
    targets = load_config(args.config)["evaluation"]["targets"]
    reports = {}
    for path in args.reports:
        data = json.loads(Path(path).read_text())
        reports[Path(path).parent.name] = data["full"]
    result = {"basis": args.basis, "built": date.today().isoformat(), "tools": sorted(reports),
              "rule": ("detection-type: min(ambition, best tool - noise); false positive rate: "
                       "max(budget, best tool + noise); noise = 95% half-width of the best tool's value"),
              **build(reports, targets)}
    Path(args.output).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(f"{args.output}: {len(result['detection_rate'])} languages, {len(result['pair_accuracy'])} pairs, "
          f"tools {', '.join(result['tools'])}")


if __name__ == "__main__":
    main()
