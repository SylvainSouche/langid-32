#!/usr/bin/env python3
"""Average the weights of several epoch checkpoints of one run (stochastic weight averaging, after
the fact) and score the result on validation, read by the fixed decision rule.

Each --window is first-last (epochs, inclusive) or a single epoch; "1" alone scores that epoch as
it is, so best.pt's epoch gives the baseline under the same rule. The best window by validation
macro-F1 is saved with --output.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from langid32.common.decision import decide
from langid32.common.metrics import macro_f1
from langid32.training.inference import build_model, derived_other, output_count, pick_device, predict_scores
from langid32.common.prepared import load_prepared


def averaged(run: Path, first: int, last: int) -> dict:
    states = [torch.load(run / f"epoch-{e:02d}.pt", map_location="cpu", weights_only=False)
              for e in range(first, last + 1)]
    base = states[-1]
    mean = {k: sum(s["model_state"][k].double() for s in states) / len(states) for k in base["model_state"]}
    base = dict(base)
    base["model_state"] = {k: v.to(states[-1]["model_state"][k].dtype) for k, v in mean.items()}
    base["averaged_epochs"] = [first, last]
    return base


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--windows", nargs="+", required=True, help="e.g. 22 20-24 18-27")
    parser.add_argument("--output", type=Path, help="save the best window's checkpoint here")
    parser.add_argument("--device")
    args = parser.parse_args()

    _, classes, splits = load_prepared(args.data)
    valid = splits["validation"]
    device = pick_device(args.device)
    results, best = {}, None
    for window in args.windows:
        first, _, last = window.partition("-")
        checkpoint = averaged(args.run, int(first), int(last or first))
        hyper = checkpoint["hyper"]
        model = build_model(checkpoint["route"], hyper, output_count(hyper, len(classes)))
        model.load_state_dict(checkpoint["model_state"])
        model.to(device)
        named = decide(predict_scores(model, valid.texts, checkpoint["route"], hyper, device), derived_other(hyper))
        score = macro_f1(named, valid.labels)
        hr = classes.index("hr")
        has = valid.labels[:, hr] == 1
        results[window] = {"validation_macro_f1": score,
                           "hr_validation_recall": float(named[has, hr].mean())}
        print(json.dumps({window: results[window]}), flush=True)
        if best is None or score > best[0]:
            checkpoint["validation_macro_f1"] = score
            best = (score, window, checkpoint)
    print(json.dumps({"best_window": best[1], "validation_macro_f1": best[0]}))
    if args.output:
        torch.save(best[2], args.output)


if __name__ == "__main__":
    main()
