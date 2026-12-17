#!/usr/bin/env python3
"""Write the dataset card, ATTRIBUTION.md and data/release-manifest.json from the data itself.

Prose is in huggingface/*.template.md and facts about sources in config/sources.toml. Every figure,
date, list of languages and list of sources is computed here at each publication, so none is typed.
The publication stops if a source has no attribution, or a template has a mark with no value.

    # in a publishing workflow: hf-publish/ holds the part being published, the Hub the other one
    python corpus/release_documents.py --root hf-publish --repo SylvainSouche/langid-32 --new main --run 123

--new is the part being published: main (data/ and extra/), out_of_scope, all for a dataset built in
one go, or none when only the wording changed. The settings described in the card are those the published data was made with: they
are stored in the release manifest, and change only with the data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tomllib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
from langid32.common.out_of_scope import load_config as load_out_of_scope  # noqa: E402
from langid32.common.settings import load_config  # noqa: E402

PARTS = {"main": ["data/*", "extra/*"], "out_of_scope": ["out_of_scope/*"]}
MANIFEST = "data/release-manifest.json"
MARK = re.compile(r"\{\{(\w+)\}\}")


def number(value: int | float) -> str:
    return f"{round(value):,}"


def day(iso: str) -> str:
    date = datetime.strptime(iso, "%Y-%m-%d")
    return f"{date.day} {date:%B %Y}"


def code_list(codes) -> str:
    codes = [f"`{c}`" for c in codes]
    return codes[0] if len(codes) == 1 else ", ".join(codes[:-1]) + " and " + codes[-1] if codes else "none"


def table(header: list[str], rows: list[list], right: int = 1) -> str:
    """Markdown table; columns from index `right` on are numbers."""
    lines = [header, ["---" if i < right else "---:" for i in range(len(header))], *rows]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines)


def config_of(selection: dict, folder: Path) -> Path:
    """The profile the data was selected with, recognised by its hash in the selection manifest."""
    for path in sorted(folder.glob("langid32*.toml")):
        if hashlib.sha256(path.read_bytes()).hexdigest() == selection["config_sha256"]:
            return path
    raise SystemExit(f"no file in {folder} is the one this selection was made with: give the folder of the selection's commit")


def settings_of(part: str, config: Path | None, out_of_scope_config: Path | None) -> dict:
    """The settings the card describes, for a part made with the current configuration."""
    if part == "main":
        check = load_config(config)["acquisition"]
        # The small profiles leave these checks out: the card then does not mention them.
        segment, whole = check.get("segment_check", {}), check.get("whole_sentence_check", {})
        cut = {"segment_row_words": 2 * int(segment["min_words"]), "segment_probability": segment["min_probability"]} if segment.get("enabled") else {}
        return {**cut, "whole_sentence_check": {"detectors": whole["detectors"], "probability": whole["min_probability"]}
                if whole.get("enabled") else None}
    web = load_out_of_scope(out_of_scope_config)["acquisition"]
    return {"min_characters": web["min_sentence_characters"], "max_characters": web["max_sentence_characters"],
            "per_document": web["max_sentences_per_document"], "probability": web["glotlid_min_probability"]}


def count_main(root: Path) -> dict:
    """{language: {"main": rows, "extra": rows, "sources": {source: rows}}} and file hashes."""
    languages, files = {}, {}
    for folder, release_set in (("data", "main"), ("extra", "extra")):
        for path in sorted((root / folder).glob("*.parquet")):
            entry = languages.setdefault(path.stem, {"main": 0, "extra": 0, "sources": Counter()})
            sources = pq.read_table(path, columns=["source"]).column("source").to_pylist()
            entry[release_set] += len(sources)
            entry["sources"].update(sources)
            files[f"{folder}/{path.name}"] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not languages:
        raise SystemExit("no Parquet file in data/")
    return {"languages": languages, "files": files}


def count_out_of_scope(root: Path) -> dict:
    sources: Counter = Counter()
    files, rows = {}, 0
    for path in sorted((root / "out_of_scope").glob("*.parquet")):
        names = pq.read_table(path, columns=["source"]).column("source").to_pylist()
        sources.update(name.split(":")[0] for name in names)
        rows += len(names)
        files[f"out_of_scope/{path.name}"] = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"rows": rows, "sources": sources, "files": files}


def source_of(sources: list[dict], value: str) -> dict:
    for source in sources:
        if value in source["kinds"]:
            return source
    raise SystemExit(f"source {value!r} has no entry in config/sources.toml: add its licence and attribution before publishing")


def outside_source(sources: list[dict], value: str) -> dict:
    for source in sources:
        if source.get("out_of_scope") == value:
            return source
    raise SystemExit(f"out-of-scope source {value!r} has no entry in config/sources.toml: add its licence and attribution before publishing")


def language_cell(found: set[str], everyone: set[str]) -> str:
    missing = sorted(everyone - found)
    if not missing:
        return f"all {len(everyone)}"
    if len(missing) <= 2:
        return "all but " + code_list(missing)
    return code_list(sorted(found)) if len(found) <= 4 else f"{len(found)} languages"


def anchor(title: str) -> str:
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def values(main: dict, outside: dict, releases: dict, sources: list[dict], selection: dict, treatment: dict,
           outside_manifest: dict) -> dict[str, str]:
    """The value of every mark of the templates."""
    languages = main["languages"]
    everyone = set(languages)
    total = sum(e["main"] + e["extra"] for e in languages.values())
    by_source: dict[str, dict] = {}
    kinds: Counter = Counter()
    by_language: dict[str, Counter] = defaultdict(Counter)
    for language, entry in languages.items():
        for value, rows in entry["sources"].items():
            source = source_of(sources, value)
            found = by_source.setdefault(source["name"], {"source": source, "rows": 0, "languages": set(), "values": set()})
            found["rows"] += rows
            found["languages"].add(language)
            found["values"].add(value)
            kinds[source["kinds"][value]] += rows
            by_language[language][source["kinds"][value]] += rows
    ordered = sorted(by_source.values(), key=lambda f: -f["rows"])
    outside_sources = [(outside_source(sources, value), rows) for value, rows in outside["sources"].most_common()]
    credited = [f["source"] for f in ordered]
    credited += [s for s, _ in outside_sources if s["name"] not in {c["name"] for c in credited}]

    notices = []
    for source in credited:
        notice = "\n".join("> " + line for line in source["notice"].strip().split("\n"))
        details = source["details"].strip()
        if "{{greynir_revision}}" in details:
            from langid32.corpus.greynir import REVISION
            details = details.replace("{{greynir_revision}}", REVISION)
        notices.append(f"### {source['name']}\n\n{notice}\n\n{details}")

    names = [k for k, _ in kinds.most_common()]
    share = lambda part, whole: "" if not part else f"{100 * part / whole:.0f}%" if part >= 0.01 * whole else "<1%"  # noqa: E731
    pools, main_pools = selection["selection"], selection["selection"].get("main")
    per_language = pools["total_per_language"]
    first, second = pools["first_pool_per_language"], pools["second_pool_per_language"]
    main_first = main_pools["first_pool_per_language"] if main_pools else first
    main_second = main_pools["second_pool_per_language"] if main_pools else second
    short = {c: e["selected_rows"] for c, e in selection["languages"].items() if e["selected_rows"] < per_language}

    larger: dict[int, list[str]] = defaultdict(list)
    for code, entry in sorted(selection["languages"].items()):
        if entry.get("train_extra_rows"):
            larger[entry["train_extra_rows"]].append(code)
    near_text = "" if not larger else (
        "Languages easily confused with another one get more sentences, drawn at random from the candidates left over: "
        + "; ".join(f"{number(n)} more for {code_list(codes)}" for n, codes in sorted(larger.items(), reverse=True))
        + ". They are in the extra set, with `selection_pool` = `third_train_extra`, and are meant for training only.\n")
    entries = {c: e for c, e in outside_manifest["languages"].items()}
    filled = {c: e for c, e in entries.items() if e["rows"]}
    groups = {g: {c: e for c, e in entries.items() if e["group"] == g} for g in ("neighbour", "distant")}
    usual = {g: Counter(e["target"] for e in found.values()).most_common(1)[0][0] for g, found in groups.items()}
    higher: dict[int, list[str]] = defaultdict(list)
    for code, entry in sorted(groups["neighbour"].items()):
        if entry["target"] > usual["neighbour"]:
            higher[entry["target"]].append(code)
    empty = sorted(set(entries) - set(filled))
    held = outside_manifest["held_out_languages"]
    masks: dict[tuple, list[str]] = defaultdict(list)
    for code, against in outside_manifest["masks"].items():
        masks[tuple(against)].append(code)
    main_settings, outside_settings = releases["main"]["settings"], releases["out_of_scope"]["settings"]
    whole = main_settings.get("whole_sentence_check")
    whole_text = "" if not whole else (
        f"- **Sentences in another language.** A sentence cut from a document takes the document's language, even when it is a\n"
        f"  quotation or a title in another one. Every sentence is read whole, and dropped when {len(whole['detectors'])} identifiers\n"
        f"  ({', '.join(whole['detectors'])}) all name the same other language, each with probability at least {whole['probability']}.\n")
    segment_text = "" if "segment_row_words" not in main_settings else (
        f"- **Mixed-language rows.** A sentence of at least {main_settings['segment_row_words']} words is cut at its sentence breaks,\n"
        f"  dashes and halfway point. If GlotLID v4 and OpenLID-v3 both read one of the parts as the\n"
        f"  same other language, each with probability at least {main_settings['segment_probability']}, the row is dropped: it starts in\n"
        f"  one language and goes on in another. Pairs that the two tools cannot tell apart reliably\n"
        f"  are not checked against each other: nb, nn, da and sv; cs and sk; hr and sl; es, ca and pt;\n"
        f"  bg and ru. Chinese and Japanese are not checked.\n")
    return {
        "main_date": day(releases["main"]["date"]), "main_run": releases["main"]["run"],
        "oos_date": day(releases["out_of_scope"]["date"]), "oos_run": releases["out_of_scope"]["run"],
        "main_rows_total": number(total),
        "source_table": table(["Source", "Value of `source`", "Languages", "Terms stated by the publisher", "Sentences"], [
            [f"[{f['source']['name']}](#{anchor(f['source']['name'])})", ", ".join(f"`{v}`" for v in sorted(f["values"])),
             language_cell(f["languages"], everyone), f["source"]["licence"], number(f["rows"])] for f in ordered], right=4),
        "out_of_scope_sources": f"The out-of-scope set has {number(outside['rows'])} sentences in {len(filled)} languages: "
                                + ", ".join(f"{number(rows)} from {s['name']}" for s, rows in outside_sources) + ".",
        "notices": "\n\n".join(notices),
        "source_references": "\n".join("- " + r for s in credited for r in s.get("references", []))
                             + "\n- Every source, with its link and notice: [ATTRIBUTION.md](ATTRIBUTION.md).",
        "kind_table": table(["Kind of text", "Share", "Sentences"], [[k, share(n, total), number(n)] for k, n in kinds.most_common()]),
        "language_table": table(["", "Main", "Extra", *names], [
            [f"`{c}`", number(e["main"]), number(e["extra"]), *(share(by_language[c][k], e["main"] + e["extra"]) for k in names)]
            for c, e in sorted(languages.items())]),
        "shortfall": "Languages short of their target at selection: " + ", ".join(f"`{c}` ({number(n)})" for c, n in sorted(short.items())) + "."
                     if short else "Every language reached its target at selection.",
        "per_language": number(per_language), "first_pool": number(first), "second_pool": number(second),
        "main_per_language": number(main_first + main_second), "main_first": number(main_first), "main_second": number(main_second),
        "extra_per_language": number(per_language - main_first - main_second),
        "privacy_removed": f"{treatment['removed_rows'] / treatment['input_rows']:.0%}",
        "main_mean": number(sum(e["main"] for e in languages.values()) / len(languages)),
        "extra_mean": number(sum(e["extra"] for e in languages.values()) / len(languages)),
        "segment_check": segment_text,
        "whole_sentence_check": whole_text,
        "near_languages": near_text,
        "oos_languages": str(len(entries)), "oos_rows": number(outside["rows"]),
        "oos_source_names": " and ".join(f"{s['name']} ({s['licence']})" for s, _ in outside_sources),
        "oos_min_chars": str(outside_settings["min_characters"]), "oos_max_chars": str(outside_settings["max_characters"]),
        "oos_per_document": str(outside_settings["per_document"]), "oos_probability": str(outside_settings["probability"]),
        "oos_neighbours": str(len(groups["neighbour"])), "oos_neighbour_rows": number(sum(e["rows"] for e in groups["neighbour"].values())),
        "oos_neighbour_target": number(usual["neighbour"]),
        "oos_higher_targets": "; ".join(f"{number(t)} for {code_list(codes)}" for t, codes in sorted(higher.items(), reverse=True)) or "none",
        "oos_distant": str(len(groups["distant"])), "oos_distant_rows": number(sum(e["rows"] for e in groups["distant"].values())),
        "oos_distant_target": number(usual["distant"]),
        "oos_held_out_count": str(len(held)), "oos_held_out": code_list(held),
        "oos_masks": "; ".join(f"{code_list(sorted(codes))} for {code_list(against)}" for against, codes in masks.items()) or "none",
        "oos_short_count": str(sum(e["rows"] < e["target"] for e in entries.values())),
        "oos_empty": f"No sentence was found for {code_list(empty)}." if empty else "",
    }


def fill(template: str, marks: dict[str, str]) -> str:
    unknown = sorted(set(MARK.findall(template)) - set(marks))
    if unknown:
        raise SystemExit("marks without a value: " + ", ".join(unknown))
    return re.sub(r"[ \t]+\n", "\n", MARK.sub(lambda m: marks[m[1]], template))


def for_publisher(text: str, project: dict) -> str:
    """The templates are written for the original project. Another publisher gets their own addresses."""
    github = os.environ.get("GITHUB_REPOSITORY") or project["github"]
    if github == project["github"]:
        return text
    contact = os.environ.get("LANGID32_CONTACT", "")
    if "@" not in contact:
        raise SystemExit("The dataset card needs your address for removal requests: langid32 setup --contact <address>")
    dataset = os.environ.get("HF_DATASET_REPO") or github
    text = text.replace(project["contact"], contact)
    text = text.replace(f"huggingface.co/datasets/{project['dataset']}", f"huggingface.co/datasets/{dataset}")
    text = text.replace(f"github.com/{project['github']}", f"github.com/{github}").replace(f"[{project['github']}]", f"[{github}]")
    return text.rstrip() + f"\n\nMade with a copy of the [langid-32 project](https://github.com/{project['github']}).\n"


def build(root: Path, releases: dict, templates: Path, sources_path: Path) -> dict[str, str]:
    """{file name: content} for a folder laid out like the Hub repository."""
    read = lambda name: json.loads((root / name).read_text(encoding="utf-8"))  # noqa: E731
    facts = tomllib.loads(sources_path.read_text(encoding="utf-8"))
    sources, project = facts["source"], facts["project"]
    main, outside = count_main(root), count_out_of_scope(root)
    outside_manifest = read("out_of_scope/out-of-scope-manifest.json")
    marks = values(main, outside, releases, sources, read("data/selection-manifest.json"),
                   read("data/post-treatment-manifest.json"), outside_manifest)
    kinds = {value: s["kinds"][value] for s in sources for value in s["kinds"]}
    manifest = {
        "schema_version": 1, "main": releases["main"], "out_of_scope": releases["out_of_scope"],
        "sources": {v: {"name": s["name"], "licence": s["licence"], "kind": k} for s in sources for v, k in s["kinds"].items()
                    if any(v in e["sources"] for e in main["languages"].values())},
        "languages": {c: {"main": e["main"], "extra": e["extra"], "by_source": dict(e["sources"].most_common()),
                          "by_kind": dict(_by_kind(e["sources"], kinds).most_common())} for c, e in sorted(main["languages"].items())},
        "out_of_scope_rows": outside["rows"], "out_of_scope_sources": dict(outside["sources"]),
        "sha256": main["files"] | outside["files"],
    }
    return {"README.md": for_publisher(fill((templates / "README.template.md").read_text(encoding="utf-8"), marks), project),
            "ATTRIBUTION.md": for_publisher(fill((templates / "ATTRIBUTION.template.md").read_text(encoding="utf-8"), marks), project),
            MANIFEST: json.dumps(manifest, indent=1, ensure_ascii=False) + "\n"}


def _by_kind(sources: Counter, kinds: dict[str, str]) -> Counter:
    found: Counter = Counter()
    for value, rows in sources.items():
        found[kinds[value]] += rows
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, required=True, help="Folder being published; the documents are written there")
    parser.add_argument("--repo", help="Hub dataset that holds the parts not being published")
    parser.add_argument("--published", type=Path, help="Local copy of those parts, instead of --repo")
    parser.add_argument("--new", choices=["main", "out_of_scope", "all", "none"], required=True)
    parser.add_argument("--run", help="GitHub run the new part comes from")
    parser.add_argument("--config-dir", type=Path, default=REPO_ROOT / "config",
                        help="With --new main: config/ as it was when the selection ran")
    parser.add_argument("--out-of-scope-config", type=Path)
    args = parser.parse_args()
    if args.new != "none" and not args.run:
        raise SystemExit("--run is required with --new " + args.new)
    folder = args.root.parent / (args.root.name + "-complete")
    if folder.exists():
        raise SystemExit(f"{folder} exists")
    try:
        new = list(PARTS) if args.new == "all" else [args.new] if args.new != "none" else []
        others = [pattern for part, patterns in PARTS.items() if part not in new for pattern in patterns] + [MANIFEST]
        if args.new == "all":
            folder.mkdir()
        elif args.published:
            shutil.copytree(args.published, folder, ignore=shutil.ignore_patterns(".cache"))
        else:
            from huggingface_hub import snapshot_download
            snapshot_download(args.repo, repo_type="dataset", allow_patterns=others, local_dir=folder)
        published = folder / MANIFEST
        if not published.is_file():
            published = REPO_ROOT / "huggingface/release-2026-12-14.json"
        releases = {part: entry for part, entry in json.loads(published.read_text(encoding="utf-8")).items() if part in PARTS}
        for part in new:
            for pattern in PARTS[part]:
                name = pattern.partition("/")[0]
                shutil.rmtree(folder / name, ignore_errors=True)
                if (args.root / name).is_dir():
                    shutil.copytree(args.root / name, folder / name)
            config = None
            if part == "main":
                config = config_of(json.loads((folder / "data/selection-manifest.json").read_text(encoding="utf-8")), args.config_dir)
            releases[part] = {"date": f"{datetime.now(timezone.utc):%Y-%m-%d}", "run": args.run,
                                  "settings": settings_of(part, config, args.out_of_scope_config)}
        for name, text in build(folder, releases, REPO_ROOT / "huggingface", REPO_ROOT / "config/sources.toml").items():
            (args.root / name).parent.mkdir(parents=True, exist_ok=True)
            (args.root / name).write_text(text, encoding="utf-8")
            print(f"wrote {args.root / name}")
    finally:
        shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    main()
