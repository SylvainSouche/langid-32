"""Per-language histograms of the score a model gives a sentence's own language.

One figure per model: one panel per class (in-scope languages and `other`), showing how
the scores for that class are spread over the test sentences labelled with it, with the
lowest score at which a language can be named (0.5) as a red vertical line. Scores sit on a log count axis so the
tail below it stays visible next to the spike near 1.

Reads a parquet of single-language sentences with `text` and `language` columns: by default
the test sentences of failure_overlap.py; flores_sentences.py writes the FLORES+ ones.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyarrow.parquet as pq

from langid32.common.decision import CONFIDENCE
from langid32.training.inference import LanguageIdentifier

BAR = "#257de0"
THRESHOLD = "#d62728"
TEXT = "#191919"
MUTED = "#666666"


def plot_model(name: str, checkpoint: Path, table, output: Path, label: str = "test") -> dict:
    model = LanguageIdentifier(checkpoint)
    classes = model.classes
    scores = model.scores(list(table["text"]))
    labels = np.asarray(table["language"])
    present = [c for c in classes if (labels == c).any()]
    cols = 6
    rows = math.ceil(len(present) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 3.0, rows * 2.3), sharex=True)
    bins = np.linspace(0, 1, 51)
    summary = {}
    for ax, lang in zip(axes.flat, present):
        i = classes.index(lang)
        own = scores[labels == lang, i]
        thr = CONFIDENCE
        above = float((own >= thr).mean())
        summary[lang] = {"n": int(own.size), "minimum_score": thr, "detected": above,
                         "median_score": float(np.median(own))}
        ax.hist(own, bins=bins, color=BAR, edgecolor="white", linewidth=0.5)
        ax.axvline(thr, color=THRESHOLD, linewidth=1.5)
        ax.set_yscale("log")
        ax.set_title(f"{lang}  n={own.size}  ≥thr {above:.1%}", fontsize=9, color=TEXT, loc="left")
        ax.text(thr, 1.0, f" {thr:.2f}", transform=ax.get_xaxis_transform(), color=THRESHOLD,
                fontsize=7, va="top", ha="right" if thr > 0.75 else "left")
        ax.tick_params(labelsize=7, colors=MUTED)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.grid(axis="y", color="#e6e6e6", linewidth=0.5)
        ax.set_axisbelow(True)
    for ax in list(axes.flat)[len(present):]:
        ax.axis("off")
    fig.suptitle(f"{name}: score given to the sentence's own language ({label}, single-language sentences; "
                 f"log count; red = lowest score that can be named)", fontsize=12, color=TEXT, x=0.01, ha="left")
    fig.supxlabel("score for the labelled language", fontsize=9, color=MUTED)
    fig.supylabel("sentences (log scale)", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=110)
    plt.close(fig)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sentences", type=Path, default=Path("runs/r2/failures/per-sentence.parquet"))
    parser.add_argument("--model", action="append", required=True, metavar="NAME=CHECKPOINT")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--label", default="test", help="Name of the sentence set, for the titles")
    args = parser.parse_args()
    table = pq.read_table(args.sentences, columns=["text", "language"]).to_pydict()
    import json
    report = {}
    for spec in args.model:
        name, path = spec.split("=", 1)
        report[name] = plot_model(name, Path(path), table, args.output_dir / f"scores-{name}.png", args.label)
        print(f"wrote {args.output_dir / f'scores-{name}.png'}")
    (args.output_dir / "scores-summary.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
