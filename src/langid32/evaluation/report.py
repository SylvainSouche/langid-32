"""Write the benchmark report: one page for all models, and one page of details per model.

Two sources are joined: evaluation/results/ (measured on our machine, see measure.py) and the
benchmark-results branch (measured on GitHub, see benchmark.py). Every figure in the pages comes
from these files; the text only explains them, so the pages can be rebuilt at any time.
"""
from __future__ import annotations

import json
from pathlib import Path

from langid32.common.settings import load_config
from langid32.evaluation import benchmark, measure

DASH = "–"
OUTSIDE = {
    "parlasent-bcs": ("ParlaSent", "Parliament sentences from Croatia, Bosnia and Serbia, labelled by the speaker's country"),
    "bcms-twitter": ("BCMS Twitter", "All tweets of one user as one text: Croatian, Bosnian, Serbian or Montenegrin"),
    "slide": ("SLIDE", "Danish, Norwegian Bokmål and Nynorsk, Swedish and other sentences, some with several labels"),
    "nordic-dsl": ("Nordic DSL", "Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic, Faroese"),
    "commonlid": ("CommonLID", "Lines of web pages, at most 3,000 per language"),
}
NAMES = {"ar": "Arabic", "bg": "Bulgarian", "bs": "Bosnian", "ca": "Catalan", "cs": "Czech", "da": "Danish", "de": "German",
         "el": "Greek", "en": "English", "es": "Spanish", "et": "Estonian", "fi": "Finnish", "fr": "French",
         "ga": "Irish", "hr": "Croatian", "hu": "Hungarian", "is": "Icelandic", "it": "Italian", "ja": "Japanese",
         "ko": "Korean", "lt": "Lithuanian", "lv": "Latvian", "mt": "Maltese", "nb": "Bokmål", "nl": "Dutch",
         "nn": "Nynorsk", "pl": "Polish", "pt": "Portuguese", "ro": "Romanian", "ru": "Russian", "sk": "Slovak",
         "sl": "Slovenian", "sv": "Swedish", "tr": "Turkish", "zh": "Chinese", "other": "other languages",
         "af": "Afrikaans", "be": "Belarusian", "cy": "Welsh", "eu": "Basque", "fa": "Persian", "fo": "Faroese",
         "gd": "Scottish Gaelic", "gl": "Galician", "hi": "Hindi", "id": "Indonesian", "lb": "Luxembourgish",
         "mk": "Macedonian", "oc": "Occitan", "sq": "Albanian", "sr": "Serbian (Cyrillic)", "th": "Thai",
         "uk": "Ukrainian", "ur": "Urdu", "vi": "Vietnamese", "yue": "Cantonese"}


# --- small helpers ------------------------------------------------------------------------
def pct(value, digits: int = 1) -> str:
    return DASH if value is None else f"{100 * value:.{digits}f}"


def language(code: str) -> str:
    return f"{NAMES[code]} ({code})" if code in NAMES and code != "other" else NAMES.get(code, code)


def size(count: int | None) -> str:
    return DASH if count is None else f"{count / 1e6:.1f} MB"


def mean(values) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def cell(text) -> str:
    return str(text).replace("|", " / ")


def table(header: list[str], rows: list[list], left: int = 1) -> list[str]:
    """A Markdown table; the first `left` columns are text, the others are numbers."""
    if not rows:
        return []
    marks = ["---" if i < left else "---:" for i in range(len(header))]
    return ["| " + " | ".join(map(cell, row)) + " |" for row in [header, marks, *rows]] + [""]


def folded(title: str, lines: list[str]) -> list[str]:
    return [f"<details><summary>{title}</summary>", "", *lines, "</details>", ""] if lines else []


def best(values: list[float | None], digits: int = 1, high: bool = True) -> list[str]:
    """Percentages with the best one in bold (all of them when they print the same)."""
    shown = [pct(v, digits) for v in values]
    known = [v for v in values if v is not None]
    if len(known) < 2:
        return shown
    top = pct(max(known) if high else min(known), digits)
    return [f"**{s}**" if s == top else s for s in shown]


# --- the data -----------------------------------------------------------------------------
def collect(store: Path, results: Path | None) -> dict:
    """{name: {title, kind, about, notes, tests: {test: result}, measured, outdated}} in report order."""
    local, _ = measure.load_local()
    models, tests = benchmark.load_registry()
    found = {}
    for name, model in local.items():
        entry = found[name] = {**model, "tests": {}, "measured": [], "outdated": []}
        for test in measure.tests_of(model, tests):
            saved = measure.stored(name, test, store)
            if saved:
                entry["tests"][test] = saved["result"]
                entry["measured"].append(saved["measured"])
    for name, model in models.items():
        entry = found.setdefault(name, {"title": name, **model, "tests": {}, "measured": [], "outdated": []})
        for test in tests:
            path = (results / "results" / test / f"{name}.json") if results else None
            if path is None or not path.is_file():
                continue
            saved = json.loads(path.read_text(encoding="utf-8"))
            entry["tests"][test] = saved
            if saved["fingerprint"] != benchmark.fingerprint(model, tests[test]):
                entry["outdated"].append(test)
    return found


def failed_checks(split: dict) -> list[dict]:
    return [c for c in split["checks"] if c["blocking"] and not c["passed"]]


def average_recall(one: dict, minimum: int = 20) -> float | None:
    return mean(v["recall"] for v in one["per_language"].values() if v["n"] >= minimum)


def flores_mean(flores: dict, scope: str) -> float | None:
    key = "detection_rate" if scope == "in" else "rejection_rate"
    return mean(v[key] for v in flores["languages"].values() if v["scope"] == scope)


def called(model: dict, wiki: str, unit: str = "sentences") -> float:
    """Share of one wiki's sentences called Croatian. Tools keep their own codes there (hr or hrv)."""
    found = model[wiki][unit]
    return found["hr_detected"] if "hr_detected" in found else sum(found["top"].get(c, 0.0) for c in ("hr", "hrv"))


# Rows of the figures on our test split: (label, function of the report, higher is better).
SPLIT_ROWS = [
    ("Macro-F1, 34 languages and \"other\"", lambda r: r["full"]["macro_f1"]),
    ("One language: exact answer", lambda r: r["full"]["single_language_exact_match"]),
    ("First 50 characters only: exact answer", lambda r: r["first_50_characters"]["single_language_exact_match"]),
    ("First 20 characters only: exact answer", lambda r: r["first_20_characters"]["single_language_exact_match"]),
    *[(f"Mix of {k} languages: all found, nothing else", lambda r, k=k: r["full"]["mixes"][str(k)]["exact_set"]) for k in (2, 3, 4, 5)],
    ("Other languages seen in training: none of ours named", lambda r: r["full"]["out_of_scope"]["seen"]["rejected_from_in_scope"]),
    ("Other languages never seen in training: none of ours named", lambda r: r["full"]["out_of_scope"]["held_out"]["rejected_from_in_scope"]),
    ("Bare names: no language given", lambda r: r["full"]["names_only"]["nothing_detected"]),
    ("Without accents: exact answer", lambda r: r["full"]["diacritics_stripped"]["exact_match"]),
]


def split_table(columns: list[tuple[str, dict]], bold: bool = True) -> list[str]:
    rows = []
    for label, value in SPLIT_ROWS:
        values = []
        for _, report in columns:
            try:
                values.append(value(report))
            except (KeyError, TypeError):
                values.append(None)
        if any(v is not None for v in values):
            rows.append([label, *(best(values) if bold else map(pct, values))])
    return table(["", *(title for title, _ in columns)], rows)


# --- page for all models ------------------------------------------------------------------
def link(name: str, entry: dict) -> str:
    return f"[{entry['title']}](models/{name}.md)"


OBJECTIVE = Path(__file__).resolve().parents[3] / "docs/objective.md"      # the same statement on every front page


def overview(data: dict) -> str:
    ours = {n: e for n, e in data.items() if e["kind"] == "ours" and "test-split" in e["tests"]}
    local = {n: e for n, e in data.items() if "test-split" in e["tests"] or "external" in e["tests"]}
    dates = sorted(d for e in data.values() for d in e["measured"])
    lines = ["# Language identification benchmark", "", OBJECTIVE.read_text(encoding="utf-8"),
             "How well our models and other identifiers recognise 34 languages, on our own test and on public tests. "
             "Every name links to a page with all the details of that model.", "",
             "Generated by `evaluation/benchmark_report.py`; do not edit."
             + (f" Latest measurement on our machine: {dates[-1]}." if dates else ""),
             "Every model is read by the same fixed rule: a language is named when its score is at least 50% and at least "
             "20 points above every language left out. Nothing is tuned, so the false alarms are those of the model. "
             "All values are percentages unless a unit is given. The best value of a row is in bold.", ""]
    if ours:
        lines += ["## Our models at a glance", ""]
        rows = []
        for name, e in ours.items():
            split, facts, speed = e["tests"]["test-split"], e["tests"].get("info", {}), e["tests"].get("speed", {})
            sizes = facts.get("bytes", {})
            small = min(sizes, key=sizes.get) if sizes else None
            checks = [c for c in split["checks"] if c["blocking"]]
            rows.append([link(name, e), e.get("about", ""), size(sizes.get("FP32")),
                         f"{size(sizes[small])} ({small})" if small and small != "FP32" else DASH,
                         f"{speed['texts_per_second_batched']:,.0f}" if speed else DASH,
                         pct(split["full"]["macro_f1"], 2), f"{len(checks) - len(failed_checks(split))} of {len(checks)}"])
        lines += table(["Model", "What it is", "Full size", "Smallest tested", "Texts per second", "Macro-F1", "Checks passed"], rows, 2)
        accepted = [e["title"] for e in ours.values() if not failed_checks(e["tests"]["test-split"])]
        lines += ["A model is accepted only when it passes every check of the evaluation policy. "
                  + (f"Accepted: {', '.join(accepted)}." if accepted else "**No model is accepted yet.**")
                  + " Speed is measured on one processor core, in batches of 512.", ""]
    splits = [(link(n, e), e["tests"]["test-split"]) for n, e in local.items() if "test-split" in e["tests"]]
    if splits:
        full = splits[0][1]["full"]
        lines += ["## Our test", "",
                  f"{full['rows']:,} texts kept out of training: single sentences, mixes of 2 to 5 languages, texts in other "
                  "languages, and altered texts.", "", *split_table(splits)]
        if len(splits) > len(ours):
            lines += ["Our test comes from the same sources as our training data, which favours our models. "
                      "The public tests below do not have this bias.", ""]
    outside = [(n, e) for n, e in local.items() if "external" in e["tests"] or "flores" in e["tests"]]
    if outside:
        lines += ["## Public tests", "", "Sentences that are also in our training data are removed first.", ""]
        rows = []
        get = lambda e, f, *path: _dig(e["tests"], f, *path)
        for label, value in [
            ("FLORES+: our 34 languages, detected", lambda e: flores_mean(e["tests"]["flores"], "in")),
            ("FLORES+: 21 other languages, none of ours named", lambda e: flores_mean(e["tests"]["flores"], "out")),
            *[(f"{title}: exact answer", lambda e, s=s: e["tests"]["external"]["sets"][s]["exact_match"]) for s, (title, _) in OUTSIDE.items()],
            ("CommonLID: average over languages", lambda e: average_recall(e["tests"]["external"]["sets"]["commonlid"])),
        ]:
            values = []
            for _, e in outside:
                try:
                    values.append(value(e))
                except KeyError:
                    values.append(None)
            rows.append([label, *best(values)])
        lines += table(["", *(link(n, e) for n, e in outside)], rows)
        lines += [f"- **{title}**: {about} ({_texts(outside, s)} texts)." for s, (title, about) in OUTSIDE.items()]
        lines += ["- **FLORES+**: the same 1,012 sentences translated into every language (both scripts for Chinese).", ""]
        lines += croatian(outside)
    lines += transformers(data)
    if ours:
        lines += ["## Where our models fall short", "",
                  "Languages with the lowest detection, and checks that fail, on our test.", ""]
        rows = []
        for name, e in ours.items():
            per = {k: v for k, v in e["tests"]["test-split"]["full"]["per_language"].items() if k != "other"}
            low = sorted(per, key=lambda k: per[k]["detection_rate"])[:4]
            alarms = sorted(per, key=lambda k: -per[k]["false_positive_rate"])[:4]
            rows.append([link(name, e), ", ".join(f"{NAMES[k]} {pct(per[k]['detection_rate'])}" for k in low),
                         ", ".join(f"{NAMES[k]} {pct(per[k]['false_positive_rate'], 2)}" for k in alarms),
                         len(failed_checks(e["tests"]["test-split"]))])
        lines += table(["Model", "Least detected", "Most false alarms", "Checks failed"], rows, 3)
        lines += [f"- **{e['title']}**: {note}" for e in ours.values() for note in e.get("notes", [])]
        lines += [""]
    lines += ["## How to read the figures", "",
              "- **Exact answer**: the model names every language of the text and no other.",
              "- **Detected**: the language of the text is named, possibly with others.",
              "- **False alarm**: a language is named in a text that does not contain it.",
              "- **Macro-F1**: detection and false alarms in one figure, averaged over the languages with equal weight.",
              "- **None of ours named**: for a text in another language, the model stays silent or answers \"other\".", ""]
    pending = [(n, e) for n, e in data.items() if not e["tests"]]
    if pending:
        lines += ["No result yet: " + ", ".join(e["title"] for _, e in pending) + ".", ""]
    return "\n".join(lines)


def _dig(value, *path):
    for key in path:
        value = value[key]
    return value


def _texts(outside, name: str) -> str:
    for _, e in outside:
        one = e["tests"].get("external", {}).get("sets", {}).get(name)
        if one:
            return f"{one['texts']:,}"
    return DASH


def croatian(outside) -> list[str]:
    """Croatian against Bosnian and Serbian: exact answers hide which way a model errs."""
    rows = []
    for name, e in outside:
        hr = e["tests"].get("external", {}).get("sets", {}).get("parlasent-bcs", {}).get("per_language", {}).get("hr")
        flores, wiki = e["tests"].get("flores", {}).get("languages", {}), e["tests"].get("wiki-pairs", {}).get("model")
        rows.append([link(name, e), pct(hr and hr["recall"]), pct(hr and hr["false_positive_rate"]),
                     pct(flores.get("hr", {}).get("detection_rate")), pct(flores.get("bs", {}).get("detected_instead", {}).get("hr", 0.0) if "bs" in flores else None),
                     pct(called(wiki, "hr") if wiki else None), pct(called(wiki, "bs") if wiki else None)])
    return ["### Croatian or Bosnian?", "",
            "Share of texts called Croatian. The Croatian columns should be high, the Bosnian and Serbian ones low.", "",
            *table(["Model", "ParlaSent: Croatian", "ParlaSent: Bosnian, Serbian", "FLORES+: Croatian", "FLORES+: Bosnian",
                    "Wikipedia: Croatian", "Wikipedia: Bosnian"], rows)]


def transformers(data: dict) -> list[str]:
    """Models measured on GitHub, next to ours read on the same languages and rows."""
    _, tests = benchmark.load_registry()
    lines = []
    for test, settings in tests.items():
        blocks: dict[tuple, list[str]] = {}                          # models that know the same languages
        for name, e in data.items():
            if test in e["tests"] and e["kind"] != "ours":
                blocks.setdefault(tuple(sorted(e["tests"][test]["languages"])), []).append(name)
        rows = []
        for codes in sorted(blocks, key=len, reverse=True):
            def add(title, modes, wanted):
                for mode, label in wanted:
                    if mode in modes:
                        inside, outside = modes[mode].get("in_scope") or {}, modes[mode].get("out_of_scope") or {}
                        rows.append([len(codes), title, label, pct(inside.get("macro_f1")), pct(inside.get("single_exact")),
                                     pct(inside.get("mix2_exact")), pct(inside.get("mix5_exact")), pct(outside.get("rejected_mean"))])
            for name in blocks[codes]:
                e = data[name]
                add(link(name, e) + (" (outdated)" if test in e["outdated"] else ""), e["tests"][test]["modes"],
                    (("fixed", "fixed rule"), ("top1", "best label")))
            for mine, o in data.items():
                same = o["tests"].get(test, {}).get("same_languages", {}) if o["kind"] == "ours" else {}
                found = next((same[name] for name in blocks[codes] if name in same), None)
                if found:
                    add(f"**{link(mine, o)}**", found, (("fixed", "fixed rule"),))
        if rows:
            header = ["Languages", "Model", "Decision", "Macro-F1", "One language", "Mix of 2", "Mix of 5", "None named"]
            used = [i for i in range(len(header)) if i < 3 or any(r[i] != DASH for r in rows)]
            lines += [f"### {settings.get('title', test)}", "", settings.get("about", ""), "",
                      *table([header[i] for i in used], [[r[i] for i in used] for r in rows], 3)]
    if not lines:
        return []
    return ["## Tests run on GitHub", "",
            "Each identifier is read on the languages it shares with ours. For each number of languages, our models (in bold) are read on "
            "the same languages and the same texts. *Fixed rule* is the rule above; *best label* always gives one answer. "
            "The columns are macro-F1, then the share of exact answers.", "", *lines]


# --- page per model -----------------------------------------------------------------------
def model_page(name: str, entry: dict) -> str:
    tests = entry["tests"]
    lines = [f"# {entry['title']}", "", "[All models](../README.md)", "", entry.get("about", ""), ""]
    if entry.get("repo"):
        lines += [f"Weights: [{entry['repo']}](https://huggingface.co/{entry['repo']}/tree/{entry['revision']})", ""]
    facts, speed = tests.get("info"), tests.get("speed")
    if facts:
        lines += table(["Size", ""], [["Parameters", f"{facts['parameters']:,}"],
                                      *([f"File, {k}", size(v)] for k, v in facts["bytes"].items())])
    if speed:
        lines += [f"Speed on one core ({speed['processor']}, PyTorch): {speed['texts_per_second_batched']:,.0f} texts per "
                  f"second in batches, {speed['milliseconds_per_text_one_at_a_time']:.1f} ms for one text at a time.", ""]
    lines += [f"- {note}" for note in entry.get("notes", [])] + ([""] if entry.get("notes") else [])
    if "test-split" in tests:
        variants = [(test.partition("--")[2] or "FP32", r) for test, r in tests.items() if test.startswith("test-split")]
        if entry["kind"] != "ours":
            variants = [("Score", variants[0][1])]
        lines += split_page(tests["test-split"], variants)
    if "external" in tests or "flores" in tests or "wiki-pairs" in tests:
        lines += ["## Public tests", ""]
        for key, one in tests.get("external", {}).get("sets", {}).items():
            lines += external_section(key, one)
        if "flores" in tests:
            lines += flores_section(tests["flores"])
        if "wiki-pairs" in tests:
            lines += wiki_section(tests["wiki-pairs"])
    registered = benchmark.load_registry()[1]
    shown = [t for t in registered if t in tests]
    if shown:
        lines += ["## Tests run on GitHub", ""]
        for test in shown:
            lines += registered_section(test, registered[test], tests[test], test in entry["outdated"])
    if not tests:
        lines += ["No result yet.", ""]
    return "\n".join(lines)


def split_page(report: dict, variants: list[tuple[str, dict]]) -> list[str]:
    full = report["full"]
    failed, checks = failed_checks(report), [c for c in report["checks"] if c["blocking"]]
    lines = ["## Our test", "", f"{full['rows']:,} texts kept out of training. Values are percentages.", "", *split_table(variants, bold=False)]
    lines += ["### Acceptance checks", "", f"{len(checks) - len(failed)} of {len(checks)} passed.", ""]
    check_rows = lambda found: [[check_name(c["criterion"]), pct(c["value"], 3), target(c["target"]), "yes" if c["passed"] else "no"]
                                for c in found]
    lines += table(["Failed check", "Value", "Target"], [r[:3] for r in check_rows(failed)])
    lines += folded("All checks", table(["Check", "Value", "Target", "Passed"], check_rows(checks)))
    rows = [[language(code), f"{v['detection_support']:,}", pct(v["detection_rate"]), pct(v["short_text_detection_rate"]),
             pct(v["false_positive_rate"], 3), pct(v["f1"])] for code, v in full["per_language"].items()]
    lines += ["### By language", "", "*Detected* counts texts of at least 50 characters, *short texts* the others.", "",
              *table(["Language", "Texts", "Detected", "Short texts", "False alarms", "F1"], rows)]
    groups = report.get("clusters") or {}
    lines += (["### Answers for a group of languages", "", "When it cannot decide, the model names the group.", "",
               *table(["Group", "Texts", "Detected", "Short texts", "False alarms"],
                      [[k, f"{v['detection_support']:,}", pct(v["detection_rate"]), pct(v["short_text_detection_rate"]),
                        pct(v["false_positive_rate"], 3)] for k, v in groups.items()])] if groups else [])
    lines += ["### By text length, in characters", "",
              *table(["Length", "Texts", "Detected", "Exact answer"], [[k, f"{v['rows']:,}", pct(v["detection_rate"]), pct(v["exact_match"])]
                                                                       for k, v in full["by_length"].items()])]
    lines += ["### Mixed texts", "", *table(["Languages in the text", "Texts", "Languages found", "Exact answer"],
              [[k, f"{v['rows']:,}", pct(v["language_recall"]), pct(v["exact_set"])] for k, v in full["mixes"].items()])]
    lines += ["### Close languages", "", *table(["Pair", "Told apart"], [[k, pct(v["pair_accuracy"])] for k, v in full["confusion_pairs"].items()])]
    scope = full.get("out_of_scope") or {}
    if scope:
        label = {"seen": "Seen in training", "held_out": "Never seen in training"}
        lines += ["### Other languages", "", *table(["", "Texts", "Called \"other\"", "None of ours named"],
                  [[label[k], f"{scope[k]['rows']:,}", pct(scope[k]["other_detected"]), pct(scope[k]["rejected_from_in_scope"])] for k in label if k in scope])]
        by = scope.get("by_language", {})
        lines += folded(f"Each of the {len(by)} groups of texts, worst first", ["English is not counted as an error for Scots, nor for Hindi and Urdu in Latin letters, "
                        "because their texts often contain it.", ""] + table(["Source", "Texts", "None of ours named", "Named instead"],
                        [[k, f"{v['rows']:,}", pct(v["rejected_from_in_scope"]), instead(v["detected_as"])]
                         for k, v in sorted(by.items(), key=lambda item: item[1]["rejected_from_in_scope"])]))
    altered = [(title, full[k]) for title, k in (("Foreign names inserted", "names_injected"), ("Accents removed", "diacritics_stripped")) if full.get(k)]
    lines += ["### Altered texts", "", *table(["", "Texts", "Own language found", "Exact answer"],
              [[title, f"{v['rows']:,}", pct(v["own_language_detected"]), pct(v["exact_match"])] for title, v in altered])] if altered else []
    lines += folded("By source", table(["Source", "Texts", "Detected", "Exact answer"],
                    [[k, f"{v['rows']:,}", pct(v["detection_rate"]), pct(v["exact_match"])] for k, v in full["by_source"].items()]))
    content = [[language(code), kind.replace("_", " "), f"{v['rows']:,}", pct(v["detection_rate"])]
               for code, kinds in (full.get("by_content") or {}).items() for kind, v in kinds.items()]
    return lines + folded("By content: plain text, digits, words in Latin letters", table(["Language", "Content", "Texts", "Detected"], content, 2))


CHECKS = {"false_positive_rate": "false alarms", "detection_rate": "detected", "short_text_detection_rate": "detected in short texts",
          "pair_accuracy": "told apart", "single_language_exact_match": "One language: exact answer",
          "out_of_scope_detection": "Other languages called \"other\"",
          "out_of_scope_held_out_detection": "Other languages never seen in training called \"other\"",
          "names_only_rejection": "Bare names: no language given", "names_injected_exact_match": "Foreign names inserted: exact answer",
          "diacritics_stripped_exact_match": "Accents removed: exact answer"}


def check_name(criterion: str) -> str:
    """'detection_rate[hr]' -> 'Croatian (hr): detected'. An unknown criterion keeps its name."""
    kind, _, subject = criterion.rstrip("]").partition("[")
    if subject:
        who = " and ".join(language(c) for c in subject.split("/"))
        return f"{who[0].upper()}{who[1:]}: {CHECKS.get(kind, kind)}"
    if kind.startswith("mix") and kind[3:4].isdigit():
        what = {"language_recall": "languages found", "exact_set": "exact answer"}.get(kind[5:], kind[5:])
        return f"Mix of {kind[3]} languages: {what}"
    return CHECKS.get(kind, kind)


def target(text: str) -> str:
    """'>= 0.95' -> 'at least 95'."""
    sign, _, value = text.partition(" ")
    words = {">=": "at least", "<=": "at most"}
    return f"{words[sign]} {float(f'{100 * float(value):.3f}'):g}" if sign in words else text


def instead(found: dict, limit: int = 3) -> str:
    top = sorted(found.items(), key=lambda item: -item[1])[:limit]
    return ", ".join(f"{NAMES.get(k, k)} {pct(v)}" for k, v in top if v >= 0.0005) or DASH


def external_section(key: str, one: dict) -> list[str]:
    title, about = OUTSIDE[key]
    removed = one["removed_as_in_corpus"]
    lines = [f"### {title}", "", f"{about}. {one['texts']:,} texts{f', {removed} of them left out because they are in our data' if removed else ''}.", "",
             f"Exact answer: **{pct(one['exact_match'])}**."
             + (f" Counting a group answer that contains the right language: {pct(one['loose_accuracy_with_cluster'])}."
                if one.get("loose_accuracy_with_cluster") is not None else ""), ""]
    per = [[language(code), f"{v['n']:,}", pct(v["recall"]), pct(v["recall_with_cluster"]), pct(v["false_positive_rate"], 2), pct(v["precision"])]
           for code, v in per_language(one) if v["n"]]
    rows = table(["Language", "Texts", "Detected", "Detected or group named", "False alarms", "Answers that are right"], per)
    return lines + (folded("By language", rows) if len(per) > 10 else rows)


def per_language(one: dict):
    return sorted(one["per_language"].items(), key=lambda item: (item[0] == "other", item[0]))


def flores_section(flores: dict) -> list[str]:
    inside = {k: v for k, v in flores["languages"].items() if v["scope"] == "in"}
    outside = {k: v for k, v in flores["languages"].items() if v["scope"] == "out"}
    return ["### FLORES+", "", f"The same sentences in every language. Our {len(inside)} languages are detected in "
            f"**{pct(flores_mean(flores, 'in'))}** of the texts on average; for {len(outside)} other languages, none of ours is named "
            f"in **{pct(flores_mean(flores, 'out'))}**.", "",
            *folded("Our languages", table(["Language", "Texts", "Detected", "Exact answer", "Named instead or as well"],
                    [[language(k), f"{v['texts']:,}", pct(v["detection_rate"]), pct(v["exact_match"]), instead(v["detected_instead"])] for k, v in inside.items()])),
            *folded("Other languages", table(["Language", "Texts", "None of ours named", "Named instead"],
                    [[language(k), f"{v['texts']:,}", pct(v["rejection_rate"]), instead(v["detected_instead"])] for k, v in outside.items()]))]


def wiki_section(pairs: dict) -> list[str]:
    names = {"sentences": "All sentences", "sentences: identical in the other wiki": "Identical in both",
             "sentences: near-identical (similarity >= 0.85)": "Almost identical", "sentences: different": "Different"}
    rows = []
    for wiki in pairs["wikis"]:
        for unit, label in names.items():
            if pairs["model"][wiki].get(unit):
                rows.append([language(wiki), label, f"{pairs['counts'][wiki][unit]:,}", pct(called(pairs["model"], wiki, unit))])
    return ["### Croatian and Bosnian Wikipedia", "", "Sentences of the same articles in both Wikipedias. The Croatian ones should be "
            "called Croatian, the Bosnian ones should not.", "", *table(["Wikipedia", "Sentences", "Count", "Called Croatian"], rows, 2)]


MODES = {"fixed": "fixed rule", "top1": "best label"}


def registered_section(test: str, settings: dict, saved: dict, outdated: bool) -> list[str]:
    lines = [f"### {settings.get('title', test)}" + (" (outdated)" if outdated else ""), "", settings.get("about", ""), "",
             f"Read on its {len(saved['languages'])} languages among ours: {', '.join(saved['languages'])}.", ""]
    inside = {m: v["in_scope"] for m, v in saved["modes"].items() if m in MODES and v.get("in_scope")}
    outside = {m: v["out_of_scope"] for m, v in saved["modes"].items() if m in MODES and v.get("out_of_scope")}
    if inside:
        lines += table(["Decision", "Texts", "Macro-F1", "One language", "Mix of 2", "Mix of 3", "Mix of 4", "Mix of 5"],
                       [[MODES[m], f"{v['rows']:,}", pct(v["macro_f1"]), pct(v["single_exact"]), *(pct(v.get(f"mix{k}_exact")) for k in (2, 3, 4, 5))]
                        for m, v in inside.items()])
        header = ["Language", *(f"{what}, {MODES[m]}" for m in inside for what in ("F1", "False alarms"))]
        lines += folded("By language", table(header, [[language(c), *(x for v in inside.values() for x in (pct(v["f1"].get(c)), pct(v["false_positive_rate"][c], 3)))]
                                                       for c in saved["languages"]]))
    if outside:
        lines += table(["Decision", "Texts", "Languages", "None named"], [[MODES[m], f"{v['rows']:,}", v["languages"], pct(v["rejected_mean"])] for m, v in outside.items()])
        first = next(iter(outside.values()))["per_language"]
        lines += folded("Each language, worst first", table(["Language", *(f"None named, {MODES[m]}" for m in outside)],
                        [[c, *(pct(v["per_language"][c]) for v in outside.values())] for c in sorted(first, key=lambda c: (min(v["per_language"][c] for v in outside.values()), c))]))
    return lines


# --- files --------------------------------------------------------------------------------
def write(out: Path, store: Path = measure.STORE, results: Path | None = None) -> list[Path]:
    """Write README.md and models/<name>.md in `out`; pages of models that are gone are removed."""
    data = collect(store, results)
    pages = {out / "README.md": overview(data), **{out / "models" / f"{n}.md": model_page(n, e) for n, e in data.items()}}
    (out / "models").mkdir(parents=True, exist_ok=True)
    for old in set((out / "models").glob("*.md")) - set(pages):
        old.unlink()
    for path, text in pages.items():
        path.write_text(text.rstrip() + "\n", encoding="utf-8")
    return list(pages)
