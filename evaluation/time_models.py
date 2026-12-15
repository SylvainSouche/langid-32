#!/usr/bin/env python3
"""CPU throughput of trained checkpoints, one thread, on a fixed text sample.

For each checkpoint: texts per second when scoring the sample in batches (the default 512,
as evaluate_model does) and one text at a time (interactive use, on the first --single texts),
plus the share of batch time spent building the input features (n-gram hashing for A1/A2,
byte encoding for B). Run it on several machines with the same sample and checkpoints.

    python evaluation/time_models.py sample.jsonl runs/a1/best.pt runs/a2/best.pt runs/b/best.pt

Needs only numpy, torch and src/langid32 (inference, features, models).
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def best_of(repeats, function):
    times = []
    for _ in range(repeats):
        started = time.perf_counter()
        function()
        times.append(time.perf_counter() - started)
    return min(times)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sample")
    parser.add_argument("checkpoints", nargs="+")
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--single", type=int, default=2000, help="Texts scored one at a time")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()

    import torch
    torch.set_num_threads(args.threads)
    from langid32.training.inference import LanguageIdentifier, encode

    with open(args.sample, encoding="utf-8") as stream:
        texts = [json.loads(line) for line in stream if line.strip()]
    result = {"machine": platform.platform(), "processor": platform.processor() or platform.machine(),
              "python": platform.python_version(), "torch": torch.__version__, "threads": torch.get_num_threads(),
              "texts": len(texts), "batch_size": args.batch_size, "models": {}}
    for path in args.checkpoints:
        model = LanguageIdentifier(path, device="cpu")
        model.scores(texts[:1000], args.batch_size)   # warm-up
        batch = best_of(args.repeats, lambda: model.scores(texts, args.batch_size))

        def features_only():
            for start in range(0, len(texts), args.batch_size):
                encode(texts[start:start + args.batch_size], model.route, model.hyper, model.device)
        features = best_of(args.repeats, features_only)
        few = texts[:args.single]
        single = best_of(1, lambda: [model.scores([text], 1) for text in few])
        entry = {"route": model.route, "epoch": model.epoch,
                 "texts_per_second_batched": round(len(texts) / batch, 1),
                 "feature_share_of_batch_time": round(features / batch, 3),
                 "texts_per_second_one_at_a_time": round(len(few) / single, 1),
                 "milliseconds_per_text_one_at_a_time": round(1000 * single / len(few), 3)}
        result["models"][Path(path).parent.name] = entry
        print(Path(path).parent.name, entry, flush=True)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
