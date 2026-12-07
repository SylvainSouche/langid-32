"""CLD3 (Google's Compact Language Detector v3) without building it on this machine.

The Python binding, gcld3, has no wheels for current Python versions and needs protobuf to
build. Where it cannot be installed, CLD3 is scored on another machine in three steps:

1. Record: run the usual scripts with LANGID32_CLD3_RECORD=<texts.jsonl>. Every text the
   scripts would send to CLD3 is appended there (one JSON string per line); scores come back
   empty and nothing is cached, so the run's numbers are meaningless and must be discarded.
2. Score: copy texts.jsonl and this file to the machine with gcld3 and run
       python cld3_remote.py texts.jsonl table.jsonl
   It writes {"k": sha256 of the text, "p": [[label, value], ...]} per text, and a final
   {"meta": ...} line with the machine, gcld3 version and single-thread throughput.
3. Look up: rerun the scripts with LANGID32_CLD3_TABLE=<table.jsonl>. The results are the
   same as running gcld3 locally; the speed in the reports is the lookup's, so the measured
   throughput is taken from the table's meta line instead.

This file must stay importable with the standard library only (plus gcld3 for scoring).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time

MIN_BYTES, MAX_BYTES, TOP_N = 0, 1000, 3


def text_key(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def detector():
    import gcld3
    return gcld3.NNetLanguageIdentifier(MIN_BYTES, MAX_BYTES)


def cld3_pairs(model, text: str) -> list[tuple[str, float]]:
    """(label, value) pairs ranked by value.

    CLD3 splits a text into spans of one language and returns up to TOP_N languages with the
    share of bytes they cover ("proportion") and the classifier's probability. A language's
    value is probability x proportion: one confident language gives about 1.0, a mix gives
    roughly its shares, and an unsure answer stays low, so per-language thresholds can be
    tuned as for the other tools.
    """
    try:
        results = model.FindTopNMostFreqLangs(text, TOP_N)
    except Exception:   # texts the binding cannot convert (lone surrogates)
        return []
    pairs: dict[str, float] = {}
    for result in results:
        if result.language == "und" or result.proportion <= 0:
            continue
        pairs[result.language] = pairs.get(result.language, 0.0) + float(result.probability) * float(result.proportion)
    return sorted(pairs.items(), key=lambda item: -item[1])


def main(argv: list[str]) -> None:
    if len(argv) != 3:
        sys.exit("usage: python cld3_remote.py texts.jsonl table.jsonl")
    with open(argv[1], encoding="utf-8") as stream:
        texts = [json.loads(line) for line in stream if line.strip()]
    model = detector()
    started = time.perf_counter()
    rows = [(text_key(text), cld3_pairs(model, text)) for text in texts]
    seconds = time.perf_counter() - started
    import platform
    try:
        from importlib.metadata import version
        gcld3_version = version("gcld3")
    except Exception:
        gcld3_version = "unknown"
    meta = {"texts": len(texts), "seconds": round(seconds, 2),
            "texts_per_second": round(len(texts) / seconds, 1) if seconds else None,
            "threads": 1, "gcld3": gcld3_version, "python": platform.python_version(),
            "platform": platform.platform(), "processor": platform.processor() or platform.machine(),
            "min_bytes": MIN_BYTES, "max_bytes": MAX_BYTES, "top_n": TOP_N}
    with open(argv[2], "w", encoding="utf-8") as out:
        for key, pairs in rows:
            out.write(json.dumps({"k": key, "p": pairs}) + "\n")
        out.write(json.dumps({"meta": meta}) + "\n")
    print(json.dumps(meta), flush=True)


if __name__ == "__main__":
    main(sys.argv)
