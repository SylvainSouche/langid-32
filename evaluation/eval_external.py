#!/usr/bin/env python3
"""Score checkpoints and third-party tools on published external test sets.

Local copies live in eval-data/external/<set>/ (test data only, never published):

  parlasent-bcs  ParlaSent-BCS (classla/ParlaSent, CC BY-SA 4.0): parliament sentences labelled
                 by the speaker's country (HR, SRB, BiH); both files, 5,200 sentences.
  bcms-twitter   VarDial 2024 DSL-ML BCMS (Zenodo 10998042, CC BY-SA 4.0): one instance per Twitter
                 user (all their tweets), multi-label test split (123 users).
  slide          SLIDE test set (ltgoslo/slide): multi-label da/nb/nn/sv sentences plus "other".
  nordic-dsl     Nordic DSL 50k test (strombergnlp/nordic_langid, CC BY-SA 3.0): lower-cased
                 Wikipedia sentences, da/sv/nb/nn/is/fo.
  commonlid      CommonLID (commoncrawl/CommonLID, gated, Common Crawl terms): web lines.

Gold labels map to our classes. Bosnian, Serbian, Montenegrin, Faroese and every language outside
our classes count as "other". Texts already in our corpus (normalized hash) are dropped.

Our models: languages are named by the fixed rule (langid32.common.decision); checkpoints with clusters also give
cluster answers (e.g. nb|nn: one of these); nothing detected counts as "other". Tools: their top label, as in OpenLID-v3 and CommonLID.

Metrics per set: per gold language, recall (and recall counting a cluster answer that contains
it); per label, false positive rate on texts without it; for multi-label sets, loose accuracy
(non-empty prediction within the gold labels) and exact match.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from langid32.evaluation.identifiers import load_identifier
from langid32.evaluation.out_of_corpus import corpus_hashes, text_hash
from langid32.common.settings import load_config

ROOT = Path("eval-data/external")
OTHER = "other"


def _map(code: str, classes: list[str], extra: dict[str, str] | None = None) -> str:
    code = (extra or {}).get(code, code)
    return code if code in classes else OTHER


def load_set(name: str, classes: list[str], cap: int = 0) -> list[tuple[str, frozenset]]:
    if name == "parlasent-bcs":
        country = {"HR": "hr", "SRB": OTHER, "BiH": OTHER}
        rows = []
        for path in ("ParlaSent_BCS.jsonl", "ParlaSent_BCS_test.jsonl"):
            for line in (ROOT / name / path).read_text(encoding="utf-8").splitlines():
                item = json.loads(line)
                rows.append((item["sentence"], frozenset([country[item["country"]]])))
        return rows
    if name == "bcms-twitter":
        rows = []
        for line in (ROOT / name / "VarDial2024_DSL-ML_BCMS" / "test.tsv").read_text(encoding="utf-8").splitlines():
            labels, text = line.split("\t", 1)
            rows.append((text, frozenset(_map(c, classes) for c in labels.split(","))))
        return rows
    if name == "slide":
        rows = []
        for line in (ROOT / name / "test_other_2_new.jsonl").read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            rows.append((item["text"], frozenset(_map(c, classes) for c in item["languages"])))
        return rows
    if name == "nordic-dsl":
        rows = []
        for line in (ROOT / name / "nordic_dsl_50000test.csv").read_text(encoding="utf-8").splitlines():
            tokens = line.strip().split(" ")
            rows.append((" ".join(tokens[1:-1]).strip(), frozenset([_map(tokens[-1], classes, {"dk": "da"})])))
        return rows
    if name == "commonlid":
        # A line annotated in several languages appears once per tag: merge into one multi-label row.
        tags: dict[str, set[str]] = {}
        for path in sorted((ROOT / name / "data").glob("*.jsonl")):
            for line in filter(None, path.read_text(encoding="utf-8").split("\n")):   # texts may hold U+2028
                item = json.loads(line)
                tags.setdefault(item["text"].strip(), set()).add(_iso3(item["tag"], classes))
        rows = [(text, frozenset(labels)) for text, labels in tags.items()]
        if cap:
            # At most `cap` rows per gold label set, drawn with a fixed seed (CommonLID has 373k lines).
            rng = np.random.default_rng(0)
            groups: dict[frozenset, list] = {}
            for row in rows:
                groups.setdefault(row[1], []).append(row)
            rows = [group[i] for group in groups.values()
                    for i in sorted(rng.permutation(len(group))[:cap])]
        return rows
    raise ValueError(f"unknown set {name!r}")


def _iso3(code: str, classes: list[str]) -> str:
    from langid32.common.baselines import ISO3
    code = code.split("_")[0].split("-")[0]
    for ours, codes in ISO3.items():
        if code in codes and ours in classes:
            return ours
    return OTHER


def predictions(spec: str, texts: list[str], classes: list[str]) -> tuple[list[set[str]], dict[str, set[str]]]:
    """Per text the predicted labels; and per cluster answer its members (OTHER for out-of-scope)."""
    if spec.startswith("baseline:"):
        model = load_identifier(spec + ":top1", classes)
        scores = model.scores(texts)
        return [{classes[int(i)]} if row.max() > 0 else set() for i, row in zip(scores.argmax(1), scores)], {}
    model = load_identifier(spec, classes, device="cpu")
    if list(model.classes) != classes:
        raise ValueError(f"{spec}: classes differ from the configuration")
    members = {c["name"]: {classes[i] for i in c["public"]} | ({OTHER} if c["oos"] else set())
               for c in getattr(model, "clusters", None) or []}
    # Nothing detected means the text is outside our languages: "other", as a tool's unknown label.
    return [set(found) or {OTHER} for found in model.detect(texts)], members


def metrics(gold: list[frozenset], predicted: list[set[str]], members: dict[str, set[str]]) -> dict:
    labels = sorted({g for gs in gold for g in gs})
    def expand(p):  # cluster answers -> their members
        out = set()
        for label in p:
            out |= members.get(label, {label})
        return out
    plain = [{p for p in ps if p not in members} for ps in predicted]
    out = {"texts": len(gold), "per_language": {}}
    for label in labels + [l for l in sorted({p for ps in plain for p in ps}) if l not in labels]:
        has = np.array([label in g for g in gold])
        hit = np.array([label in p for p in plain])
        hedged = np.array([label in p or any(label in members[c] for c in ps if c in members)
                           for p, ps in zip(plain, predicted)])
        entry = {"n": int(has.sum()),
                 "recall": float(hit[has].mean()) if has.any() else None,
                 "recall_with_cluster": float(hedged[has].mean()) if has.any() and members else None,
                 "false_positive_rate": float(hit[~has].mean()) if (~has).any() else None,
                 "precision": float(has[hit].mean()) if hit.any() else None}
        out["per_language"][label] = entry
    multi = any(len(g) > 1 for g in gold)
    out["exact_match"] = float(np.mean([p == set(g) for p, g in zip(plain, gold)]))
    out["no_answer"] = float(np.mean([not ps for ps in predicted]))
    if multi or members:
        out["loose_accuracy"] = float(np.mean([bool(p) and p <= g for p, g in zip(plain, gold)]))
        if members:
            out["loose_accuracy_with_cluster"] = float(np.mean(
                [bool(ps) and all((members[x] & g) if x in members else x in g for x in ps)
                 for ps, g in zip(predicted, gold)]))
    out["top_predictions"] = dict(Counter("+".join(sorted(ps)) or "none" for ps in predicted).most_common(8))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sets", nargs="+", default=["parlasent-bcs", "bcms-twitter", "slide", "nordic-dsl"])
    parser.add_argument("--models", nargs="+", required=True,
                        help="checkpoint paths and baseline:<tool> names")
    parser.add_argument("--corpus-dirs", nargs="*", default=["runs/r4/snapshot/data", "runs/r6/out_of_scope_45k"],
                        help="directories of Parquet files with a 'sentence' column, for overlap removal")
    parser.add_argument("--cap", type=int, default=3000, help="CommonLID: rows per gold label set (0 = all)")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    classes = list(load_config()["project"]["languages"]) + [OTHER]
    known = set()
    for directory in args.corpus_dirs:
        known |= corpus_hashes(Path(directory))
    report = {"sets": {}, "models": args.models}
    saved: dict = {}
    gold_by_set: dict = {}   # per-text predictions (no text), for later analysis
    for name in args.sets:
        rows = load_set(name, classes, args.cap)
        kept = [(t, g) for t, g in rows if t and text_hash(t) not in known]
        texts, gold = [t for t, _ in kept], [g for _, g in kept]
        gold_by_set[name] = gold
        entry = {"texts": len(rows), "removed_as_in_corpus": len(rows) - len(kept),
                 "gold": dict(Counter("+".join(sorted(g)) for g in gold).most_common()), "models": {}}
        print(name, {k: entry[k] for k in ("texts", "removed_as_in_corpus")}, flush=True)
        for spec in args.models:
            predicted, members = predictions(spec, texts, classes)
            label = spec.removeprefix("runs/").removesuffix(".pt")
            entry["models"][label] = metrics(gold, predicted, members)
            saved.setdefault(name, {})[label] = ["+".join(sorted(p)) for p in predicted]
            print("  ", label, json.dumps({k: entry["models"][label][k] for k in ("exact_match", "no_answer")}),
                  flush=True)
        report["sets"][name] = entry
        args.output.with_suffix(".json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        args.output.with_suffix(".predictions.json").write_text(json.dumps(
            {"gold": {n: ["+".join(sorted(g)) for g in gl] for n, gl in gold_by_set.items()}, "predictions": saved}),
            encoding="utf-8")


if __name__ == "__main__":
    main()
