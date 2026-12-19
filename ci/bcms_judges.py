#!/usr/bin/env python3
"""Two outside judges of Bosnian, Croatian and Serbian, run on GitHub only (never on the Mac).

The judges are CLARIN.SI's published classifiers from BENCHić-lang (github.com/clarinsi/benchich,
Rupnik, Kuzman and Ljubešić, VarDial 2023), both trained on web text labelled by country domain
(.ba, .hr, .rs), so neither depends on our labels:
  nb     web+NaiveBayes, about 1,200 distinctive words (lang/systems/web/classify.joblib);
  char6  character 6-grams, SGD classifier, 3 classes (lang/systems/clean-char-6gram-web/clf3.joblib).

Input: a Parquet of id, text, label (hr, bs, sr). Output: a Parquet of id, label, and each judge's
answer and scores; no text. Also summarises, without text, the VarDial 2024 multi-label BCMS set.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

LANGS = ["bs", "hr", "sr"]


def clean(text: str) -> str:
    """As char6 was trained: letters and spaces only."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]|[\d_]", " ", text)).strip()


def find_estimator(obj, seen=None):
    """An object with predict_proba or decision_function inside a pickled callable, if any."""
    seen = seen or set()
    if id(obj) in seen:
        return None
    seen.add(id(obj))
    if hasattr(obj, "predict_proba") or hasattr(obj, "decision_function"):
        return obj
    inner = []
    if callable(obj):
        inner += [c.cell_contents for c in (getattr(obj, "__closure__", None) or []) if c.cell_contents is not None]
        inner += [v for k, v in (getattr(obj, "__globals__", {}) or {}).items() if not k.startswith("__")]
        inner += list(getattr(obj, "keywords", {}).values()) + [getattr(obj, "func", None)]
    for item in inner:
        if item is not None and not isinstance(item, (str, int, float, type(sys))):
            found = find_estimator(item, seen) if callable(item) or hasattr(item, "predict") else None
            if found is not None:
                return found
    return None


def scores(model, texts: list[str]) -> tuple[list[str], np.ndarray | None, list[str]]:
    labels = [str(x) for x in model.predict(texts)]
    classes = [str(c) for c in model.classes_]
    if hasattr(model, "predict_proba"):
        try:
            return labels, model.predict_proba(texts), classes
        except Exception:
            pass
    if hasattr(model, "decision_function"):
        values = model.decision_function(texts)
        e = np.exp(values - values.max(1, keepdims=True))
        return labels, e / e.sum(1, keepdims=True), classes      # softmax of the margins
    return labels, None, classes


def parts(obj) -> list:
    """Objects held by a pickled function (closure, globals, partial arguments)."""
    found = [c.cell_contents for c in (getattr(obj, "__closure__", None) or [])]
    found += list((getattr(obj, "__globals__", {}) or {}).values())
    found += list(getattr(obj, "keywords", {}).values()) + list(getattr(obj, "args", ()))
    return [f for f in found if f is not None]


def judge(name: str, path: Path, texts: list[str], info: dict) -> dict:
    obj = joblib.load(path)
    if hasattr(obj, "predict"):                       # a whole pipeline
        labels, probs, classes = scores(obj, texts)
        info[name] = {"type": type(obj).__name__, "classes": classes}
    else:                                             # a function: its answer, and vectoriser + classifier for scores
        held = parts(obj)
        vectoriser = next((h for h in held if hasattr(h, "vocabulary_") and hasattr(h, "transform")), None)
        classifier = next((h for h in held if hasattr(h, "predict_proba") and hasattr(h, "classes_")), None)
        labels = [str(obj(t)) for t in texts]
        info[name] = {"type": type(obj).__name__, "vectoriser": type(vectoriser).__name__,
                      "classifier": type(classifier).__name__, "held": sorted({type(h).__name__ for h in held})[:30]}
        probs, classes = None, LANGS
        if vectoriser is not None and classifier is not None:
            features = vectoriser.transform(texts)
            features = features.toarray() if hasattr(features, "toarray") else features
            probs = classifier.predict_proba(features)
            classes = [str(c) for c in classifier.classes_]
            same = np.mean([classes[int(k)] == l for k, l in zip(probs.argmax(1), labels)])
            info[name].update(classes=classes, scores_agree_with_answers=round(float(same), 4))
    out = {f"{name}_label": labels}
    if probs is not None:
        for j, c in enumerate(classes):
            out[f"{name}_{c}"] = np.asarray(probs)[:, j].astype(np.float32)
    return out


def vardial(path: Path, judges: dict) -> dict:
    """The VarDial 2024 DSL-ML BCMS set: structure, label combinations, and each judge's agreement."""
    summary = {"files": {}}
    with zipfile.ZipFile(path) as z:
        for member in z.namelist():
            if member.endswith("/"):
                continue
            data = z.read(member)
            item = {"bytes": len(data)}
            text = data.decode("utf-8", "replace")
            lines = [l for l in text.splitlines() if l.strip()]
            item["lines"] = len(lines)
            fields = [len(l.split("\t")) for l in lines[:200]]
            item["tab_fields"] = dict(Counter(fields))
            # Only values that look like labels are counted (short, letters and commas): never text.
            label_like = re.compile(r"^[A-Za-z]{2}(?:[,; ]+[A-Za-z]{2})*$")
            for k in range(max(fields, default=0)):
                values = Counter(l.split("\t")[k] for l in lines if len(l.split("\t")) > k)
                if values and all(label_like.match(v) for v in values):
                    item[f"labels_field_{k}"] = dict(values.most_common(20))
            summary["files"][member] = item
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--benchich", type=Path, required=True)
    parser.add_argument("--vardial", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.benchich / "lang" / "systems" / "web"))   # its own helpers, if the pickle needs them
    rows = pd.read_parquet(args.input)
    texts = rows["text"].tolist()
    info: dict = {}
    out = {"id": rows["id"], "label": rows["label"]}
    out.update(judge("nb", args.benchich / "lang/systems/web/classify.joblib", texts, info))
    out.update(judge("char6", args.benchich / "lang/systems/clean-char-6gram-web/clf3.joblib",
                     [clean(t) for t in texts], info))
    table = pd.DataFrame(out)
    args.output.mkdir(parents=True, exist_ok=True)
    table.to_parquet(args.output / "bcms-judges.parquet", index=False)
    summary = {"rows": len(table), "models": info, "agreement": {}}
    for name in ("nb", "char6"):
        right = table[f"{name}_label"] == table["label"]
        summary["agreement"][name] = {l: round(float(right[table["label"] == l].mean()), 4) for l in LANGS}
    if args.vardial:
        summary["vardial"] = vardial(args.vardial, info)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
