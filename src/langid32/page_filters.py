"""Page-level exclusions for web sources, read from a source rule in the configuration.

    [acquisition.source_rules.<source>]
    exclude_url_patterns = ["forum", ...]          # every language (regular expressions)

    [acquisition.source_rules.<source>.exclude_pages.<lang>]
    hosts = ["dnevniavaz.ba"]                      # exact host, "www." ignored
    host_suffixes = [".rs"]                        # e.g. a country-code domain
    url_patterns = ['setimes\\.com/.*/xhtml/(?!hr/)']

page_excluder(rule, language) returns a function url -> reason (str) or None.
"""
from __future__ import annotations

import re
from typing import Callable
from urllib.parse import urlsplit


def host_of(url: str) -> str:
    host = urlsplit(url if "://" in url else "//" + url).hostname or ""
    return host.lower().removeprefix("www.")


def page_excluder(rule: dict, language: str) -> Callable[[str], str | None]:
    patterns = [("url_pattern", re.compile(p, re.I)) for p in rule.get("exclude_url_patterns", [])]
    per_language = rule.get("exclude_pages", {}).get(language, {})
    patterns += [("language_url_pattern", re.compile(p, re.I)) for p in per_language.get("url_patterns", [])]
    hosts = {h.lower().removeprefix("www.") for h in per_language.get("hosts", [])}
    suffixes = tuple(s.lower() for s in per_language.get("host_suffixes", []))

    def check(url: str | None) -> str | None:
        if not url:
            return None
        host = host_of(url)
        if host in hosts:
            return "host"
        if suffixes and host.endswith(suffixes):
            return "host_suffix"
        return next((name for name, rx in patterns if rx.search(url)), None)

    return check
