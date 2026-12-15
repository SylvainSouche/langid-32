#!/usr/bin/env python3
"""Raw single-thread throughput of language-identification tools on one fixed text sample.

Runs each installed tool on the same texts, calling it as langid32.common.baselines does, and prints
texts per second (best of --repeats runs) as JSON. Run it on two machines with the same sample:
the tools measured on both give the speed ratio between the machines, which converts a tool
measured on only one of them (CLD3, built on a Windows/Cygwin machine) to the other.

    python speed_probe.py sample.jsonl --lid176 lid.176.bin [--tools cld2 cld3 lid176 langid]
    python speed_probe.py --make-sample texts.jsonl sample.jsonl --size 20000

Standard library plus the tools themselves; no project imports, so it runs anywhere.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import random
import time

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(variable, "1")


def runner(tool: str, args):
    if tool == "cld2":
        import pycld2

        def run(texts):
            for text in texts:
                try:
                    pycld2.detect(text, bestEffort=True)
                except Exception:
                    pass
        return run
    if tool == "cld3":
        import gcld3
        model = gcld3.NNetLanguageIdentifier(0, 1000)

        def run(texts):
            for text in texts:
                try:
                    model.FindTopNMostFreqLangs(text, 3)
                except Exception:
                    pass
        return run
    if tool == "lid176":
        import fasttext
        fasttext.FastText.eprint = lambda *a, **k: None
        model = fasttext.load_model(args.lid176)

        def run(texts):
            for text in texts:
                model.f.predict(" ".join(text.split()), 20, 0.0, "replace")
        return run
    if tool == "langid":
        from langid.langid import LanguageIdentifier, model as langid_model
        identifier = LanguageIdentifier.from_modelstring(langid_model, norm_probs=True)

        def run(texts):
            for text in texts:
                identifier.rank(text)
        return run
    raise ValueError(tool)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sample", nargs="?")
    parser.add_argument("--make-sample", nargs=2, metavar=("TEXTS", "OUT"))
    parser.add_argument("--size", type=int, default=20000)
    parser.add_argument("--tools", nargs="+", default=["cld2", "cld3", "lid176", "langid"])
    parser.add_argument("--lid176", default="lid.176.bin")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    if args.make_sample:
        with open(args.make_sample[0], encoding="utf-8") as stream:
            texts = [json.loads(line) for line in stream if line.strip()]
        sample = random.Random(20261207).sample(texts, min(args.size, len(texts)))
        with open(args.make_sample[1], "w", encoding="utf-8") as out:
            out.writelines(json.dumps(text) + "\n" for text in sample)
        print(f"{len(sample)} texts written")
        return
    with open(args.sample, encoding="utf-8") as stream:
        texts = [json.loads(line) for line in stream if line.strip()]
    result = {"machine": platform.platform(), "processor": platform.processor() or platform.machine(),
              "python": platform.python_version(), "texts": len(texts), "tools": {}}
    for tool in args.tools:
        try:
            run = runner(tool, args)
        except Exception as error:   # tool not installed here
            result["tools"][tool] = {"error": f"{type(error).__name__}: {error}"}
            continue
        run(texts[:500])   # warm-up
        times = []
        for _ in range(args.repeats):
            started = time.perf_counter()
            run(texts)
            times.append(time.perf_counter() - started)
        result["tools"][tool] = {"texts_per_second": round(len(texts) / min(times), 1),
                                 "runs_seconds": [round(t, 3) for t in times]}
        print(tool, result["tools"][tool], flush=True)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
