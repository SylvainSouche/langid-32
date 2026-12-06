#!/usr/bin/env python3
"""Per language: do the off-the-shelf detectors agree that our label is right?

Reads eval-data/lid-scores/lid-scores.sqlite (scripts/score_corpus_with_baselines.py). For each
sentence, every detector that can output its language votes with its top-1 answer: "agrees"
when it maps to the sentence's label. Two panels are reported:

* all  — every detector supporting the language (7, or 6 for Maltese: Lingua lacks it);
* modern — GlotLID v4, OpenLID v2 and v3, and NLLB LID: the current, broad detectors.

Categories per panel: unanimous right, unanimous wrong (all name another language), and, without
consensus, majority right / split / majority wrong. For sentences without consensus the report
shows which detectors dissent, what they propose instead, and how length and source relate.

    .venv/bin/python scripts/consensus_report.py [--db eval-data/lid-scores/lid-scores.sqlite]
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

MODERN = ("glotlid-v4", "openlid-v2", "openlid-v3", "nllb-lid218")


def categorize(votes: list[bool]) -> str:
    n, agree = len(votes), sum(votes)
    if agree == n:
        return "unanimous_right"
    if agree == 0:
        return "unanimous_wrong"
    if agree / n >= 2 / 3:
        return "majority_right"
    if agree / n <= 1 / 3:
        return "majority_wrong"
    return "split"


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "—"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=Path("eval-data/lid-scores/lid-scores.sqlite"))
    parser.add_argument("--output", type=Path, default=Path("runs/consensus/consensus"))
    parser.add_argument("--examples", type=int, default=5)
    args = parser.parse_args()
    db = sqlite3.connect(args.db)
    detectors = [r[0] for r in db.execute("SELECT DISTINCT detector FROM predictions ORDER BY detector")]
    languages = [r[0] for r in db.execute("SELECT lang FROM sentences GROUP BY lang ORDER BY lang")]
    result = {"detectors": detectors, "languages": {}}
    for language in languages:
        sentences = {i: (src, chars, text) for i, src, chars, text in
                     db.execute("SELECT id, source, chars, text FROM sentences WHERE lang = ?", (language,))}
        votes: dict[str, dict[str, tuple]] = defaultdict(dict)
        for i, det, label, cls, prob in db.execute(
                "SELECT p.id, p.detector, p.top_label, p.top_class, p.top_prob FROM predictions p "
                "JOIN sentences s ON s.id = p.id WHERE s.lang = ? AND p.supported = 1", (language,)):
            votes[i][det] = (label, cls, prob)
        if not votes:
            continue
        item = {"sentences": len(sentences),
                "detectors": sorted({d for by_detector in votes.values() for d in by_detector})}
        for panel, members in (("all", None), ("modern", MODERN)):
            counts = Counter()
            wrong_alternatives = Counter()
            unanimous_wrong_agreed = 0
            dissent = Counter()
            alternatives = Counter()
            short = Counter()
            sources = defaultdict(Counter)
            examples = defaultdict(list)
            for i, by_detector in votes.items():
                # A tool that returns nothing usable ("unknown") abstains instead of voting.
                chosen = {d: v for d, v in by_detector.items() if (members is None or d in members) and v[1]}
                if not chosen:
                    continue
                flags = [v[1] == language for v in chosen.values()]
                category = categorize(flags)
                counts[category] += 1
                source, chars, text = sentences[i]
                sources[source][category] += 1
                short[category] += chars < 50
                if category == "unanimous_wrong":
                    classes = {v[1] for v in chosen.values()}
                    if len(classes) == 1:
                        unanimous_wrong_agreed += 1
                    wrong_alternatives[Counter(v[1] or "unknown" for v in chosen.values()).most_common(1)[0][0]] += 1
                if category not in ("unanimous_right", "unanimous_wrong"):
                    for d, v in chosen.items():
                        if v[1] != language:
                            dissent[d] += 1
                            alternatives[v[0] or "unknown"] += 1
                if len(examples[category]) < args.examples and category != "unanimous_right":
                    examples[category].append({"text": text[:160], "source": source, "votes":
                                               {d: v[0] for d, v in chosen.items()}})
            total = sum(counts.values())
            no_consensus = total - counts["unanimous_right"] - counts["unanimous_wrong"]
            item[panel] = {
                "counts": dict(counts), "total": total, "no_consensus": no_consensus,
                "unanimous_wrong_same_alternative": unanimous_wrong_agreed,
                "unanimous_wrong_alternatives": dict(wrong_alternatives.most_common(6)),
                "no_consensus_dissent_by_detector": dict(dissent.most_common()),
                "no_consensus_alternatives": dict(alternatives.most_common(8)),
                "short_share": {k: short[k] / counts[k] for k in counts if counts[k]},
                "by_source": {s: dict(c) for s, c in sources.items()},
                "examples": dict(examples),
            }
        result["languages"][language] = item
        print(f"{language}: all-right {item['all']['counts'].get('unanimous_right', 0)}, "
              f"all-wrong {item['all']['counts'].get('unanimous_wrong', 0)}, no consensus {item['all']['no_consensus']}",
              flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    args.output.with_suffix(".md").write_text(markdown(result), encoding="utf-8")
    print(markdown(result))


def markdown(result: dict) -> str:
    lines = ["# Detector consensus on our labels", "",
             f"Detectors: {', '.join(result['detectors'])}. Modern panel: {', '.join(MODERN)}.", "",
             "| Lang | Sentences | Detectors | All agree right | All say wrong | No consensus: majority right / split / majority wrong | Modern agree right | Modern say wrong |",
             "|---|---:|---:|---:|---:|---|---:|---:|"]
    for language, item in result["languages"].items():
        if not item["detectors"]:
            continue
        a, m = item["all"], item["modern"]
        c, mc = a["counts"], m["counts"]
        lines.append(
            f"| {language} | {item['sentences']:,} | {len(item['detectors'])} | {c.get('unanimous_right', 0):,} ({pct(c.get('unanimous_right', 0), a['total'])}) "
            f"| {c.get('unanimous_wrong', 0):,} ({pct(c.get('unanimous_wrong', 0), a['total'])}) "
            f"| {c.get('majority_right', 0):,} / {c.get('split', 0):,} / {c.get('majority_wrong', 0):,} "
            f"| {mc.get('unanimous_right', 0):,} ({pct(mc.get('unanimous_right', 0), m['total'])}) "
            f"| {mc.get('unanimous_wrong', 0):,} ({pct(mc.get('unanimous_wrong', 0), m['total'])}) |")
    lines += ["", "## Without consensus (all detectors)", "",
              "| Lang | No consensus | Short (< 50 chars) | Dissenting most | Proposed instead |", "|---|---:|---:|---|---|"]
    for language, item in result["languages"].items():
        a = item["all"]
        n = a["no_consensus"]
        short = sum(a["short_share"].get(k, 0) * a["counts"].get(k, 0)
                    for k in ("majority_right", "split", "majority_wrong"))
        dissent = ", ".join(f"{d} {v}" for d, v in list(a["no_consensus_dissent_by_detector"].items())[:3])
        alternatives = ", ".join(f"{k} {v}" for k, v in list(a["no_consensus_alternatives"].items())[:5])
        lines.append(f"| {language} | {n:,} | {pct(short, n)} | {dissent} | {alternatives} |")
    lines += ["", "## Unanimously wrong: what the detectors say instead", "",
              "| Lang | All say wrong | Same alternative from all | Alternatives |", "|---|---:|---:|---|"]
    for language, item in result["languages"].items():
        a = item["all"]
        lines.append(f"| {language} | {a['counts'].get('unanimous_wrong', 0):,} | {a['unanimous_wrong_same_alternative']:,} | "
                     + ", ".join(f"{k} {v}" for k, v in a["unanimous_wrong_alternatives"].items()) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
