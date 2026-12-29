#!/usr/bin/env python3
"""Score a model trained with --out-of-scope-output neighbours with its neighbours as languages.

The usual evaluation (evaluate_model.py) reads a named neighbour as "other", so its figures
compare with every earlier model. This one keeps the neighbours apart: each is a language of
the test like ours (detection, false positives, F1, in the macro-F1), and "other" is what is
left (the derived other: no language and no neighbour named). Same fixed rule, same test rows;
a test row of a neighbour (source oos:<code>) is relabelled from "other" to its code.

Writes <output>.json (full report, as evaluate_model.py) and <output>.md (summary).
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from langid32.common.metrics import report
from langid32.common.prepared import load_prepared
from langid32.common.settings import load_config
from langid32.training.inference import LanguageIdentifier, neighbour_decision, predict_outputs

OTHER = "other"


def relabel(labels: np.ndarray, sources: list[str], classes: list[str], codes: list[str]) -> np.ndarray:
    """Labels with columns: in-scope classes, the neighbour codes, then other.

    A row from oos:<code> with <code> a neighbour moves from other to that code. An out-of-scope
    piece of unknown language (in a mix) leaves the neighbours unknown (-1).
    """
    other = classes.index(OTHER)
    in_scope = np.delete(labels, other, axis=1)
    rest = labels[:, other].copy()
    extra = np.zeros((len(labels), len(codes)), dtype=labels.dtype)
    for i, source in enumerate(sources):
        if labels[i, other] != 1:
            continue
        code = source.split(":", 1)[1].split("+", 1)[0] if source.startswith("oos:") else ""
        if code in codes:
            extra[i, codes.index(code)] = 1
            rest[i] = 0
        elif not source.startswith(("oos:", "oos-heldout:")):
            extra[i] = -1
    return np.concatenate([in_scope, extra, rest[:, None]], axis=1)


def neighbour_pairs(evaluation_cfg: dict, names: list[str], codes: list[str]) -> list[list[str]]:
    """The usual close-language pairs, plus each neighbour against our languages of its group
    (config/near-languages.toml), e.g. es/glg_Latn and hr/bos_Latn."""
    from langid32.common.near_languages import load_groups
    pairs = [list(p) for p in evaluation_cfg.get("confusion_pairs", []) if set(p) <= set(names)]
    for group in load_groups().values():
        for code in codes:
            if code in group["outside"]:
                pairs += [[ours, code] for ours in group["ours"] if ours in names]
    return pairs


def answers(named: np.ndarray, names: list[str]) -> list[str]:
    return ["+".join(names[j] for j in np.flatnonzero(row)) or "nothing" for row in named]


def evaluate(checkpoint: Path, data: Path, config_path: str | None, split: str) -> dict:
    evaluation_cfg = load_config(config_path)["evaluation"]
    _, classes, splits = load_prepared(data)
    model = LanguageIdentifier(checkpoint)
    if model.hyper.get("oos_output") != "neighbours" or model.classes != classes:
        raise ValueError("needs a checkpoint of mode neighbours with the data's classes")
    codes = [c for c in model.hyper["oos_groups"] if c != OTHER]
    rows = splits[split]
    raw = predict_outputs(model.model, rows.texts, model.route, model.hyper, model.device)
    scores, named = neighbour_decision(raw, model.hyper, merge=False)
    names = [c for c in classes if c != OTHER] + codes + [OTHER]
    evaluation_cfg = dict(evaluation_cfg, confusion_pairs=neighbour_pairs(evaluation_cfg, names, codes))
    labels = relabel(rows.labels, rows.sources, classes, codes)
    full = report(scores, labels, named, names, rows.lengths, rows.sources, evaluation_cfg, texts=rows.texts)
    # Where each neighbour's sentences go, and which of ours are read as a neighbour.
    said = answers(named, names)
    single = rows.language_counts <= 1
    where = {}
    for j, name in enumerate(names):
        mine = single & (labels[:, j] == 1)
        if name != OTHER and mine.any():
            top = Counter(said[i] for i in np.flatnonzero(mine))
            where[name] = {"rows": int(mine.sum()), "answers": dict(top.most_common(6))}
    as_neighbour = {name: float(named[(labels[:, j] == 1) & single][:, len(classes) - 1:-1].any(1).mean())
                    for j, name in enumerate(names[:len(classes) - 1]) if ((labels[:, j] == 1) & single).any()}
    return {"checkpoint": str(checkpoint), "split": split, "neighbours": codes, "classes": names,
            "decision": "fixed rule over ours, the neighbours and a derived other (no rival)",
            "full": full, "answers_by_language": where, "ours_read_as_a_neighbour": as_neighbour}


def markdown(result: dict) -> str:
    full, per = result["full"], result["full"]["per_language"]
    lines = [f"# Neighbours as languages — {Path(result['checkpoint']).parent.name}/{Path(result['checkpoint']).stem}", "",
             f"Macro-F1 over {len(result['classes'])} classes (ours, the {len(result['neighbours'])} neighbours, other): "
             f"**{full['macro_f1']:.4f}**; single-language exact match {full['single_language_exact_match']:.4f}.", "",
             "| Language | Rows | F1 | Detection | False positives | Most frequent answers |", "|---|---:|---:|---:|---:|---|"]
    for name in result["neighbours"] + [OTHER]:
        item, where = per.get(name, {}), result["answers_by_language"].get(name, {})
        top = ", ".join(f"{k} {v}" for k, v in list(where.get("answers", {}).items())[:4])
        def f(key):
            v = item.get(key)
            return f"{v:.4f}" if isinstance(v, float) else "—"
        lines.append(f"| {name} | {where.get('rows', '—')} | {f('f1')} | {f('detection_rate')} | "
                     f"{f('false_positive_rate')} | {top} |")
    lines += ["", "Our sentences read as a neighbour (single-language rows, top 10):", "",
              "| Ours | Read as a neighbour |", "|---|---:|"]
    worst = sorted(result["ours_read_as_a_neighbour"].items(), key=lambda kv: -kv[1])[:10]
    lines += [f"| {k} | {v:.4%} |" for k, v in worst]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Output path without extension")
    parser.add_argument("--config")
    parser.add_argument("--split", default="test", choices=("validation", "test"))
    args = parser.parse_args()
    result = evaluate(args.checkpoint, args.data, args.config, args.split)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.output.with_suffix(".md").write_text(markdown(result), encoding="utf-8")
    print(markdown(result))


if __name__ == "__main__":
    main()
