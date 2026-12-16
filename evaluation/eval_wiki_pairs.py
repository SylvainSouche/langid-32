#!/usr/bin/env python3
"""Paired Wikipedia test: one article and the articles it links to, in two wikis (e.g. hr and bs).

The source article's internal links are followed in reading order; an article is kept when the
paired wiki has a counterpart (language link) and both texts have at least --min-characters.
Texts and revision IDs are cached in --cache-dir, so later runs score the same text offline.
Sentences found in the training corpus are removed. Each sentence, and each whole article, is
scored by our checkpoints and by third-party tools; the report gives, per wiki, the share of
texts each model labels hr, bs, sr, another language or nothing.

Our models: a label is a score at or above the model's own threshold (several are possible);
"top" is the highest-scoring class. Third-party tools: their own top label, unmapped, so their
bs/sr/sh answers stay visible (sh is lid.176's Serbo-Croatian).
Wikipedia text is CC BY-SA 4.0; it is used here only as test data and never published.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from difflib import SequenceMatcher
from collections import Counter
from pathlib import Path

import numpy as np

from eval_wikipedia import api
from langid32.evaluation.identifiers import load_identifier
from langid32.common.baselines import BASELINES
from langid32.evaluation.out_of_corpus import corpus_hashes, normalize, paragraphs, sentences, text_hash
from langid32.common.settings import load_config

LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
DATE = re.compile(r"^\d|^(siječ|velj|ožuj|trav|svib|lip|srp|kolov|ruj|listop|stud|prosin)", re.I)
SKIP = re.compile(r"^(Datoteka|Slika|File|Image|Kategorija|Category|Predložak|Template|Wikipedia|"
                  r"Portal|Pomoć|Help|[a-z]{2,3}|[a-z]{2,3}-[a-z]+):", re.I)


def linked_titles(wiki: str, article: str) -> list[str]:
    data = api(wiki, action="parse", page=article, prop="wikitext", redirects=1)
    seen, out = set(), [data["parse"]["title"]]
    for match in LINK.finditer(data["parse"]["wikitext"]):
        title = match.group(1).strip().replace("_", " ")
        if not title or SKIP.match(title):
            continue
        title = title[0].upper() + title[1:]
        if title not in seen and title != out[0]:
            seen.add(title)
            out.append(title)
    return out


def counterparts(wiki: str, pair: str, titles: list[str]) -> dict[str, str]:
    found = {}
    for start in range(0, len(titles), 50):
        data = api(wiki, action="query", titles="|".join(titles[start:start + 50]), prop="langlinks",
                   lllang=pair, redirects=1)
        redirects = {r["to"]: r["from"] for r in data["query"].get("redirects", [])}
        normal = {n["to"]: n["from"] for n in data["query"].get("normalized", [])}
        for page in data["query"]["pages"]:
            links = page.get("langlinks", [])
            if links:
                title = redirects.get(page["title"], page["title"])
                found[normal.get(title, title)] = links[0]["title"]
        time.sleep(1)
    return found


def extract(wiki: str, title: str) -> dict:
    data = api(wiki, action="query", titles=title, prop="extracts|revisions", explaintext=1,
               exsectionformat="wiki", rvprop="ids|timestamp", redirects=1)
    page = data["query"]["pages"][0]
    rev = page["revisions"][0]
    time.sleep(1)
    return {"wiki": wiki, "title": page["title"], "revision_id": rev["revid"],
            "revision_timestamp": rev["timestamp"],
            "url": f"https://{wiki}.wikipedia.org/w/index.php?oldid={rev['revid']}",
            "licence": "CC BY-SA 4.0", "text": page.get("extract", "")}


def build_corpus(args) -> dict:
    path = args.cache_dir / "corpus.json"
    if path.is_file() and not args.refresh:
        return json.loads(path.read_text(encoding="utf-8"))
    corpus = {"article": args.article, "wikis": [args.source_wiki, args.pair_wiki], "pairs": []}
    body = lambda r: " ".join(paragraphs(r["text"]))
    queue, visited, tried = [args.article], set(), set()
    # breadth-first: the article's links in reading order, then the links of the kept articles
    while queue and len(corpus["pairs"]) < args.count:
        page = queue.pop(0)
        if page in visited:
            continue
        visited.add(page)
        titles = [t for t in linked_titles(args.source_wiki, page) if not DATE.match(t) and t not in tried]
        pairs = counterparts(args.source_wiki, args.pair_wiki, titles)
        for title in titles:
            if title not in pairs or title in tried:
                continue
            tried.add(title)
            source, paired = extract(args.source_wiki, title), extract(args.pair_wiki, pairs[title])
            if min(len(body(source)), len(body(paired))) < args.min_characters:
                continue
            corpus["pairs"].append({args.source_wiki: source, args.pair_wiki: paired, "found_on": page})
            queue.append(source["title"])
            print(len(corpus["pairs"]), title, "|", pairs[title], "| via", page, flush=True)
            if len(corpus["pairs"]) >= args.count:
                break
    args.cache_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(corpus, ensure_ascii=False, indent=1), encoding="utf-8")
    return corpus


def similarity_class(sentence: str, counterpart: list[str], normal: set[str]) -> str:
    """How the sentence relates to the paired article in the other wiki."""
    text = normalize(sentence)
    if text in normal:
        return "identical in the other wiki"
    best = 0.0
    for candidate in counterpart:
        matcher = SequenceMatcher(None, text, normalize(candidate), autojunk=False)
        if matcher.real_quick_ratio() > best and matcher.quick_ratio() > best:
            best = max(best, matcher.ratio())
    return "near-identical (similarity >= 0.85)" if best >= 0.85 else "different"


def tally(labels: list[str]) -> dict[str, float]:
    counts = Counter(labels)
    return {k: v / len(labels) for k, v in counts.most_common()}


def our_labels(model, texts: list[str]) -> tuple[list[str], list[str], dict[str, float]]:
    """Top label, detected labels and, for models with clusters, each cluster's presence share.

    With clusters, a present cluster none of whose in-scope members is detected adds its name
    (e.g. hr|bos_Latn|srp_Latn) to the detected labels.
    """
    clusters = getattr(model, "clusters", None) or []
    if clusters:
        scores, presence = model.scores_and_presence(texts)
    else:
        scores, presence = model.scores(texts), np.zeros((len(texts), 0))
    limit = model.cluster_thresholds if clusters else 0.5
    classes = model.classes
    top = [classes[i] for i in scores.argmax(1)]
    detected = []
    for row, present in zip(scores >= model.thresholds, presence >= limit):
        names = [classes[i] for i in np.flatnonzero(row)]
        for k, cluster in enumerate(clusters):
            if present[k] and not any(row[i] for i in cluster["public"]):
                names.append(cluster["name"])
        detected.append("+".join(sorted(names)) if names else "none")
    shares = {c["name"]: float((presence[:, k] >= limit[k]).mean()) for k, c in enumerate(clusters)}
    return top, detected, shares


def tool_labels(model, texts: list[str]) -> list[str]:
    out = []
    for pairs in model._distributions(texts):
        label = pairs[0][0].removeprefix("__label__") if pairs else "none"
        out.append(label.split("_")[0])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--article", default="Zaporižja")
    parser.add_argument("--source-wiki", default="hr")
    parser.add_argument("--pair-wiki", default="bs")
    parser.add_argument("--count", type=int, default=25)
    parser.add_argument("--min-characters", type=int, default=1500)
    parser.add_argument("--checkpoints", nargs="*", default=[])
    parser.add_argument("--tools", nargs="*", default=[], help=f"from: {', '.join(BASELINES)}")
    parser.add_argument("--corpus-dir", type=Path, nargs="+", required=True)
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--save-units", type=Path, help="also write the scored texts here (local only: CC BY-SA text)")
    parser.add_argument("--config")
    args = parser.parse_args()

    config = load_config(args.config)
    classes = list(config["project"]["languages"])
    minimum = int(config["evaluation"]["out_of_corpus"]["minimum_sentence_characters"])
    corpus = build_corpus(args)
    unique = {}
    for pair in corpus["pairs"]:   # two links can redirect to one article
        unique.setdefault(pair[args.source_wiki]["revision_id"], pair)
    corpus["pairs"] = list(unique.values())
    known = set().union(*map(corpus_hashes, args.corpus_dir))
    per_pair = {wiki: [[s for para in paragraphs(p[wiki]["text"]) for s in sentences(para, minimum)]
                       for p in corpus["pairs"]] for wiki in corpus["wikis"]}
    texts = {}
    for wiki in corpus["wikis"]:
        other = next(w for w in corpus["wikis"] if w != wiki)
        docs = [" ".join(paragraphs(p[wiki]["text"])) for p in corpus["pairs"]]
        units = {"sentences": [], "sentences: identical in the other wiki": [],
                 "sentences: near-identical (similarity >= 0.85)": [], "sentences: different": []}
        removed = 0
        for index, sents in enumerate(per_pair[wiki]):
            counterpart = per_pair[other][index]
            normal = {normalize(c) for c in counterpart}
            for sentence in sents:
                if text_hash(sentence) in known:
                    removed += 1
                    continue
                units["sentences"].append(sentence)
                units[f"sentences: {similarity_class(sentence, counterpart, normal)}"].append(sentence)
        texts[wiki] = {**units, "articles": docs, "removed_as_in_corpus": removed}
    if args.save_units:
        args.save_units.write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")

    report = {"article": corpus["article"], "wikis": corpus["wikis"],
              "titles": [{w: p[w]["title"] for w in corpus["wikis"]} for p in corpus["pairs"]],
              "revisions": [{w: p[w]["url"] for w in corpus["wikis"]} for p in corpus["pairs"]],
              "counts": {w: {k: len(v) if isinstance(v, list) else v for k, v in t.items()}
                         for w, t in texts.items()},
              "models": {}}
    for spec in args.checkpoints:
        model = load_identifier(spec, classes, device="cpu")
        name = spec.split("runs/")[-1].removesuffix("/best.pt")
        entry = {}
        for wiki, t in texts.items():
            entry[wiki] = {}
            for unit in [u for u in t if u != "removed_as_in_corpus" and t[u]]:
                top, detected, shares = our_labels(model, t[unit])
                entry[wiki][unit] = {"top": tally(top), "detected": tally(detected),
                                     "hr_detected": sum("hr" in d.split("+") for d in detected) / len(detected)}
                if shares:
                    entry[wiki][unit]["cluster_present"] = shares
        report["models"][name] = entry
        print(name, {w: round(entry[w]["sentences"]["hr_detected"], 3) for w in entry}, flush=True)
    for name in args.tools:
        model = load_identifier(f"baseline:{name}", classes)
        entry = {}
        for wiki, t in texts.items():
            entry[wiki] = {unit: {"top": tally(tool_labels(model, t[unit]))}
                           for unit in t if unit != "removed_as_in_corpus" and t[unit]}
        report["models"][name] = entry
        print(name, {w: list(entry[w]["sentences"]["top"].items())[:3] for w in entry}, flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n",
                                                encoding="utf-8")


if __name__ == "__main__":
    main()
