#!/usr/bin/env python3
"""Score every language a model has an output for: our 34 and the close languages outside them.

The usual evaluation (evaluate_model.py) reads a close language as "other". Here each one is a language like
ours: same fixed rule, over all outputs. "other" is what remains: a text in none of them.

Labels of the test rows:
- a sentence filed under a close language (source oos:<code>) gets that code instead of "other";
- Croatian, Bosnian and Serbian: another of the three that the word list finds right is neither required nor an error;
- a mix follows the sentences it is made of.

The test has few mixes with a close language, so the same number of mixes of 2 is also built for every language:
a test sentence of it, and one of another of our languages that is not close to it, in either order.

External texts, optional (--external): folders of the benchmark (runs/benchmark), for the close languages they have.
FLORES+ has Serbian in Cyrillic only; it is written in Latin script here, letter for letter.

Writes <output>.json and <output>.md.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from langid32.common.near_languages import load_groups
from langid32.common.prepared import load_prepared
from langid32.common.settings import load_config
from langid32.common.word_lists import fits, load_words
from langid32.evaluation.shared_text import read_parts
from langid32.training.inference import LanguageIdentifier, neighbour_decision, predict_outputs

OTHER = "other"
WORD_LIST = {"hr": "hr", "bos_Latn": "bs", "srp_Latn": "sr"}          # our codes and those of the word list
CYRILLIC = dict(zip("абвгдђежзијклљмнњопрстћуфхцчџш", "a b v g d đ e ž z i j k l lj m n nj o p r s t ć u f h c č dž š".split()))
EXTERNAL = {"flores-out": {"arg_Latn": "arg_Latn", "ast_Latn": "ast_Latn", "bos_Latn": "bos_Latn", "fao_Latn": "fao_Latn",
                           "glg_Latn": "glg_Latn", "oci_Latn": "oci_Latn", "srp_Cyrl": "srp_Latn", "yue_Hant": "yue_Hani"},
            "commonlid": {"arg": "arg_Latn", "oci": "oci_Latn", "yue": "yue_Hani"},
            "nordic-dsl": {"fo": "fao_Latn"}}
NAMES = {"flores-out": "FLORES+", "commonlid": "CommonLID", "nordic-dsl": "Nordic DSL"}


def to_latin(text: str) -> str:
    """Serbian Cyrillic to Latin script, letter for letter."""
    out = []
    for i, c in enumerate(text):
        latin = CYRILLIC.get(c.lower(), c)
        if c != c.lower() and latin != c:
            shout = len(latin) > 1 and text[i + 1:i + 2].isupper()
            latin = latin.upper() if shout else latin.capitalize()
        out.append(latin)
    return "".join(out)


def sentence_labels(text: str, own: str, names: list[str], words: dict) -> np.ndarray:
    """1 for the language a sentence is filed under, -1 for another that the word list finds right, else 0."""
    row = np.zeros(len(names), dtype=np.int8)
    row[names.index(own)] = 1
    if own in WORD_LIST:
        left, _ = fits(text, words)
        if WORD_LIST[own] in left:
            for code, short in WORD_LIST.items():
                if code != own and short in left and code in names:
                    row[names.index(code)] = -1
    return row


def own_language(labels: np.ndarray, source: str, classes: list[str], codes: list[str]) -> str:
    """The language a single sentence is filed under; OTHER for a language without an output."""
    own = classes[int(np.argmax(labels == 1))]
    code = source.split(":", 1)[1].split("+", 1)[0] if own == OTHER and ":" in source else ""
    return code if code in codes else own


def combine(rows: list[np.ndarray]) -> np.ndarray:
    """Labels of a text made of several sentences: a language is there (1), may be (-1) or is not (0)."""
    block = np.stack(rows)
    return np.where((block == 1).any(0), 1, np.where((block == -1).any(0), -1, 0)).astype(np.int8)


def all_labels(rows, classes: list[str], codes: list[str], names: list[str], parts: dict, words: dict) -> np.ndarray:
    """Labels over `names`; rows of -1 where a mix has a sentence that is not in the split."""
    known = {}
    for i, name in enumerate(rows.ids):
        if name not in parts and (rows.labels[i] == 1).sum() == 1:
            own = own_language(rows.labels[i], rows.sources[i], classes, codes)
            known[name] = sentence_labels(rows.texts[i], own, names, words)
    unknown, out = np.full(len(names), -1, dtype=np.int8), []
    for i, name in enumerate(rows.ids):
        pieces = [known.get(p) for p in parts.get(name, [name])]
        if all(p is not None for p in pieces):
            out.append(combine(pieces))
        elif rows.labels[i][classes.index(OTHER)] == 0:                # only languages of ours: the row says it all
            row = np.zeros(len(names), dtype=np.int8)
            row[[names.index(classes[j]) for j in np.flatnonzero(rows.labels[i] == 1)]] = 1
            out.append(row)
        else:
            out.append(unknown)
    return np.stack(out)


def right(named: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """Every language of the text named and none that is absent."""
    return ((labels != 1) | named).all(1) & ~((labels == 0) & named).any(1)


def language_scores(named: np.ndarray, labels: np.ndarray, texts: list[str], names: list[str]) -> dict:
    """Per language: detection from 50 characters and under (sentences alone), false positives and F1 (all texts), mixes."""
    count, size = (labels == 1).sum(1), np.array([len(t) for t in texts])
    exact, found = right(named, labels), {}
    share = lambda hits, rows: float(hits[rows].mean()) if rows.any() else None
    for j, name in enumerate(names):
        mine, absent = labels[:, j] == 1, labels[:, j] == 0
        alone, hit = mine & (count == 1), named[:, j]
        tp, fp, fn = int((mine & hit).sum()), int((absent & hit).sum()), int((mine & ~hit).sum())
        wrong = Counter("+".join(names[k] for k in np.flatnonzero(named[i] & (labels[i] != -1))) or "nothing"
                        for i in np.flatnonzero(alone & ~exact))
        found[name] = {
            "rows": int(alone.sum()), "rows_long": int((alone & (size >= 50)).sum()), "rows_short": int((alone & (size < 50)).sum()),
            "detected_long": share(hit, alone & (size >= 50)), "detected_short": share(hit, alone & (size < 50)),
            "exact": share(exact, alone), "false_positives": fp / max(1, int(absent.sum())), "precision": tp / max(1, tp + fp),
            "f1": 2 * tp / max(1, 2 * tp + fp + fn),
            "mixes": int((mine & (count > 1)).sum()), "found_in_mixes": share(hit, mine & (count > 1)),
            "mistaken_for": dict(wrong.most_common(5)),
            "false_positives_from": dict(Counter(names[k] for i in np.flatnonzero(absent & hit) for k in np.flatnonzero(labels[i] == 1)).most_common(5))}
    return found


def built_mixes(texts: list[str], labels: np.ndarray, names: list[str], close: dict[str, set], each: int = 300) -> tuple[list[str], np.ndarray, list]:
    """Mixes of 2 for every language: (texts, labels, [(language, the other one)]). Sentences of 20 to 200 characters."""
    random = np.random.default_rng(0)
    usable = np.array([20 <= len(t) <= 200 for t in texts]) & ((labels == 1).sum(1) == 1)
    of = {name: np.flatnonzero(usable & (labels[:, j] == 1)) for j, name in enumerate(names)}
    ours, out, truth, pairs = [n for n in names if "_" not in n and n != OTHER], [], [], []
    for name in names[:-1]:
        others = [n for n in ours if n != name and n not in close.get(name, ())]
        for i in random.permutation(of[name])[:each]:
            other = others[random.integers(len(others))]
            k = random.choice(of[other])
            first, second = (i, k) if random.random() < 0.5 else (k, i)
            out.append(f"{texts[first]} {texts[second]}")
            truth.append(combine([labels[i], labels[k]]))
            pairs.append((name, other))
    return out, np.stack(truth), pairs


def close_languages() -> dict[str, set]:
    """For each language, those of its group in config/near-languages.toml."""
    groups = [set(g["ours"]) | set(g["outside"]) for g in load_groups().values()]
    return {name: set().union(*(g for g in groups if name in g)) - {name} for g in groups for name in g}


def external_rows(folder: Path, codes: list[str]):
    """(test, code, text) of the benchmark folders given."""
    import pyarrow.parquet as pq
    for path in sorted(folder.glob("*/*/test.parquet")):
        test = next((t for t in EXTERNAL if path.parent.name.startswith(t)), None)
        if test is None:
            continue
        table = pq.read_table(path, columns=["text", "source"])
        for text, source in zip(table["text"].to_pylist(), table["source"].to_pylist()):
            code = EXTERNAL[test].get(source)
            if code in codes:
                yield test, code, to_latin(text) if source == "srp_Cyrl" else text


def evaluate(checkpoint: Path, data: Path, config_path: str | None, external: Path | None) -> dict:
    words = load_words(load_config(config_path)["evaluation"]["shared_words"])
    _, classes, splits = load_prepared(data)
    model, rows = LanguageIdentifier(checkpoint), splits["test"]
    if model.hyper.get("oos_output") != "neighbours" or model.classes != classes:
        raise ValueError("needs a checkpoint of mode neighbours with the data's classes")
    codes = [c for c in model.hyper["oos_groups"] if c != OTHER]
    names = [c for c in classes if c != OTHER] + codes + [OTHER]

    def name_languages(texts):
        return neighbour_decision(predict_outputs(model.model, texts, model.route, model.hyper, model.device), model.hyper, merge=False)[1]

    labels = all_labels(rows, classes, codes, names, read_parts(data, "test"), words)
    named, count = name_languages(rows.texts), (labels == 1).sum(1)
    per, exact = language_scores(named, labels, rows.texts, names), right(named, labels)
    result = {"checkpoint": str(checkpoint), "languages": names[:-1], "close": codes, "texts": len(labels),
              "not_scored": int((labels == -1).all(1).sum()),
              "single_exact": float(exact[count == 1].mean()),
              "mix_exact": {str(k): float(exact[count == k].mean()) for k in (2, 3, 4, 5)},
              "macro_f1": float(np.mean([per[n]["f1"] for n in names])),
              "macro_f1_languages": float(np.mean([per[n]["f1"] for n in names[:-1]])), "per_language": per, "built_mixes": {}, "external": {}}
    texts, truth, pairs = built_mixes(rows.texts, labels, names, close_languages())
    said = name_languages(texts)
    ok = right(said, truth)
    for name in names[:-1]:
        mine = [i for i, (n, _) in enumerate(pairs) if n == name]
        if mine:
            result["built_mixes"][name] = {
                "rows": len(mine), "found": float(said[mine, names.index(name)].mean()), "exact": float(ok[mine].mean()),
                "other_one_found": float(np.mean([said[i, names.index(pairs[i][1])] for i in mine])),
                "answered_other": float(said[mine, -1].mean())}
    if external:
        found = {}
        for test, code, text in dict.fromkeys(external_rows(external, codes)):
            found.setdefault((test, code), []).append(text)
        for (test, code), texts in found.items():
            truth = np.stack([sentence_labels(t, code, names, words) for t in texts])
            said = name_languages(texts)
            wrong = Counter("+".join(names[k] for k in np.flatnonzero(n & (l != -1))) or "nothing" for n, l, ok in zip(said, truth, right(said, truth)) if not ok)
            result["external"].setdefault(test, {})[code] = {"rows": len(texts), "detected": float(said[:, names.index(code)].mean()),
                "exact": float(right(said, truth).mean()), "mistaken_for": dict(wrong.most_common(4))}
    return result


def markdown(result: dict) -> str:
    p = lambda v, d=1: "–" if v is None else f"{100 * v:.{d}f}"
    top = lambda d, n=3: ", ".join(f"{k} {v}" for k, v in list(d.items())[:n])
    lines = [f"# {len(result['languages'])} languages: {Path(result['checkpoint']).parent.name}/{Path(result['checkpoint']).stem}", "",
             f"{result['texts']:,} texts. One language, exactly right: **{p(result['single_exact'])}**. Mixes of 2 to 5: "
             + ", ".join(p(v) for v in result["mix_exact"].values()) + f". Macro-F1 of the languages: {p(result['macro_f1_languages'])}.", "",
             "| Language | Texts alone | Detected, 50 characters or more | Detected, under 50 | Exactly right | False positives | F1 | Found in mixes | Mistaken for |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name in result["close"] + [n for n in result["per_language"] if n not in result["close"]]:
        x = result["per_language"][name]
        lines.append(f"| {name} | {x['rows']} | {p(x['detected_long'])} | {p(x['detected_short'])} | {p(x['exact'])} | "
                     f"{p(x['false_positives'], 2)} | {p(x['f1'])} | {p(x['found_in_mixes'])} ({x['mixes']}) | {top(x['mistaken_for'])} |")
    lines += ["", "Mixes of 2 built for every language, with another of ours:", "",
              "| Language | Mixes | It is found | The other one is found | Exactly right | Answered other |", "|---|---:|---:|---:|---:|---:|"]
    lines += [f"| {n} | {x['rows']} | {p(x['found'])} | {p(x['other_one_found'])} | {p(x['exact'])} | {p(x['answered_other'])} |"
              for n, x in sorted(result["built_mixes"].items(), key=lambda kv: "_" not in kv[0])]
    for test, by_code in result["external"].items():
        lines += ["", f"{NAMES[test]}:", "", "| Language | Texts | Detected | Exactly right | Mistaken for |", "|---|---:|---:|---:|---|"]
        lines += [f"| {c} | {x['rows']} | {p(x['detected'])} | {p(x['exact'])} | {top(x['mistaken_for'])} |" for c, x in by_code.items()]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Output path without extension")
    parser.add_argument("--config")
    parser.add_argument("--external", type=Path, help="Folder with the benchmark's rows (runs/benchmark)")
    args = parser.parse_args()
    result = evaluate(args.checkpoint, args.data, args.config, args.external)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    args.output.with_suffix(".md").write_text(markdown(result), encoding="utf-8")
    print(markdown(result))


if __name__ == "__main__":
    main()
