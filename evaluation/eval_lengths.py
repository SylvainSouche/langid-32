#!/usr/bin/env python3
"""Does the answer depend on the length of the text? Scores length-test.parquet, band by band.

The test has the same number of rows per band in every language (config/text-lengths.toml) and is
made from rows of the test split only. For our languages it gives the share of texts answered with
exactly their language; for the others, the share answered with one of ours, by mistake. Averages
are over languages, so each counts the same. Both should stay flat from band to band, or improve.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from langid32.common.out_of_scope import OTHER
from langid32.common.out_of_scope import load_config as load_out_of_scope
from langid32.common.text_lengths import load_lengths
from langid32.evaluation.identifiers import load_identifier


def by_band(named: np.ndarray, labels: np.ndarray, codes: np.ndarray, bands: np.ndarray, classes: list[str],
            groups: dict[str, str], count: int) -> dict:
    """Rates per language and band, and their means per group of languages."""
    other = classes.index(OTHER)
    ours = np.delete(named & (labels != -1), other, 1).any(1)       # masked columns are not mistakes
    exact = (named == (labels == 1)).all(1)
    languages = {}
    for code in sorted(set(codes)):
        inside = code in classes
        rate = exact if inside else ours
        rows = [(codes == code) & (bands == b) for b in range(count)]
        languages[code] = {"group": "in_scope" if inside else groups[code],
                           "rows": [int(r.sum()) for r in rows],
                           "exact" if inside else "called_ours": [float(rate[r].mean()) if r.any() else None for r in rows]}
    means = {}
    for group in ("in_scope", "neighbour", "distant", "held_out"):
        key = "exact" if group == "in_scope" else "called_ours"
        table = [v[key] for v in languages.values() if v["group"] == group]
        if table:
            means[group] = [float(np.mean([r[b] for r in table if r[b] is not None])) for b in range(count)]
    return {"means": means, "languages": languages}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, required=True, help="Prepared data with length-test.parquet")
    parser.add_argument("--checkpoints", nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True, help="JSON file of figures")
    args = parser.parse_args()
    rows = pq.read_table(args.data / "length-test.parquet").to_pylist()
    classes = json.loads((args.data / "dataset-manifest.json").read_text(encoding="utf-8"))["language_order"]
    settings = load_out_of_scope()["languages"]
    groups = {code: "held_out" if e["held_out"] else e["group"] for code, e in settings.items()}
    edges = load_lengths()["bands"]["edges"]
    labels = np.array([r["labels"] for r in rows])
    codes, bands = np.array([r["code"] for r in rows]), np.array([r["band"] for r in rows])
    report = {"bands": edges, "rows": len(rows), "models": {}}
    print(f"{'':44}" + "".join(f"{a}-{b}".rjust(9) for a, b in zip(edges, edges[1:])))
    for checkpoint in args.checkpoints:
        model = load_identifier(checkpoint, classes)
        found = by_band(model.decide(model.scores([r["text"] for r in rows])), labels, codes, bands, classes, groups, len(edges) - 1)
        report["models"][checkpoint] = found
        for group, values in found["means"].items():
            title = f"{Path(checkpoint).parent.name} {group}: " + ("exact" if group == "in_scope" else "called ours")
            print(f"{title:44}" + "".join(f"{100 * v:8.1f}%" for v in values), flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
