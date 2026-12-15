#!/usr/bin/env python3
"""Out-of-corpus test: the article "Wikipedia" in the 34 languages and out-of-scope ones.

Article titles come from the English article's language links. Each article's plain text
and revision ID are cached in --cache-dir, so later runs score exactly the same text
(pass --refresh to fetch current revisions); Wikipedia is contacted only for articles not
cached yet, so a complete cache runs offline. Sentences found in the training corpus are
removed before scoring. Wikipedia text is CC BY-SA 4.0; it is used here only as test data.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from langid32.evaluation.identifiers import load_identifier
from langid32.evaluation.out_of_corpus import (corpus_hashes, markdown_table, paragraphs, sentences,
                                    summarize, text_hash)
from langid32.common.settings import load_config

USER_AGENT = "lid-eval-script/0.1 (python-urllib)"


def api(domain: str, **params) -> dict:
    params.update(format="json", formatversion="2")
    url = f"https://{domain}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 7:
                raise
            retry_after = error.headers.get("Retry-After", "")
            time.sleep(int(retry_after) if retry_after.isdigit() else min(120, 5 * 2 ** attempt))
        except OSError:
            if attempt == 7:
                raise
            time.sleep(min(120, 5 * 2 ** attempt))


def article_titles(source_wiki: str, article: str) -> dict[str, str]:
    data = api(source_wiki, action="query", titles=article, prop="langlinks", lllimit="max", redirects=1)
    page = data["query"]["pages"][0]
    titles = {link["lang"]: link["title"] for link in page.get("langlinks", [])}
    titles[source_wiki] = page["title"]
    return titles


def fetch(language: str, domain: str, title: str, cache: Path, refresh: bool) -> dict:
    path = cache / f"{language}.json"
    if path.is_file() and not refresh:
        return json.loads(path.read_text(encoding="utf-8"))
    data = api(domain, action="query", titles=title, prop="extracts|revisions",
               explaintext=1, exsectionformat="wiki", rvprop="ids|timestamp", redirects=1)
    page = data["query"]["pages"][0]
    record = {"language": language, "wiki": domain, "title": page["title"],
              "revision_id": page["revisions"][0]["revid"],
              "revision_timestamp": page["revisions"][0]["timestamp"],
              "url": f"https://{domain}.wikipedia.org/w/index.php?oldid={page['revisions'][0]['revid']}",
              "licence": "CC BY-SA 4.0", "text": page.get("extract", "")}
    cache.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    time.sleep(3)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoints", nargs="+", required=True,
                        help="Checkpoint paths and/or baseline:<name>[:top1] (langid32.common.baselines)")
    parser.add_argument("--corpus-dir", type=Path, required=True,
                        help="Directory with the corpus Parquets (Hugging Face data/), for overlap removal")
    parser.add_argument("--cache-dir", type=Path, default=Path("eval-data/wikipedia"))
    parser.add_argument("--output", type=Path, required=True, help="Output path without extension")
    parser.add_argument("--config")
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config)
    settings = config["evaluation"]["out_of_corpus"]
    in_scope = list(config["project"]["languages"])
    out_scope = list(settings["out_of_scope_languages"])
    domains = dict(settings.get("wikipedia_domains", {}))
    minimum = int(settings["minimum_sentence_characters"])
    titles: dict[str, str] | None = None   # asked of Wikipedia only for an article not cached yet
    known = corpus_hashes(args.corpus_dir)
    models = {}
    for path in args.checkpoints:
        model = load_identifier(path, list(config["project"]["languages"]))
        models[model.route] = model

    report = {"article": settings["wikipedia_article"], "models": list(models), "languages": {}}
    for language in in_scope + out_scope:
        domain = domains.get(language, language)
        cached = (args.cache_dir / f"{language}.json").is_file() and not args.refresh
        if not cached and titles is None:
            titles = article_titles(settings["wikipedia_source_wiki"], settings["wikipedia_article"])
        title = None if cached else titles.get(language) or titles.get(domain)
        if not cached and title is None:
            report["languages"][language] = {"scope": "in" if language in in_scope else "out",
                                             "error": "no language link", "sentence_count": 0, "sentences": {}}
            continue
        record = fetch(language, domain, title, args.cache_dir, args.refresh)
        paras = paragraphs(record["text"])
        all_sentences = [s for p in paras for s in sentences(p, minimum)]
        kept = [s for s in all_sentences if text_hash(s) not in known]
        expected = language if language in in_scope else None
        item = {"scope": "in" if expected else "out", "title": record["title"],
                "revision_id": record["revision_id"], "url": record["url"],
                "sentence_count": len(kept), "removed_as_in_corpus": len(all_sentences) - len(kept),
                "paragraph_count": len(paras), "sentences": {}, "paragraphs": {}}
        for route, model in models.items():
            if kept:
                item["sentences"][route] = summarize(model.scores(kept), model.thresholds, model.classes, expected)
            if paras:
                item["paragraphs"][route] = summarize(model.scores(paras), model.thresholds, model.classes, expected)
        report["languages"][language] = item
        print(language, item["sentence_count"], {r: s.get("detection_rate", s.get("rejection_rate"))
                                                 for r, s in item["sentences"].items()}, flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.with_suffix(".json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                                encoding="utf-8")
    table = (f"# Out-of-corpus test — article \"{report['article']}\"\n\n"
             "In scope: detected / another language also detected / nothing detected. "
             "Out of scope: share rejected, then the in-scope languages detected instead.\n\n"
             + markdown_table(report))
    args.output.with_suffix(".md").write_text(table, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
