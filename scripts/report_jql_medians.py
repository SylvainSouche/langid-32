#!/usr/bin/env python3
"""Report median JQL scores by language and original source, before and after pruning."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd

SCORE_COLUMNS = ["gemma_raw", "mistral_raw", "llama_raw", "gemma_z", "mistral_z", "llama_z", "jql_mean", "jql_disagreement", "jql_consensus"]

def summarize(path: Path, population: str) -> pd.DataFrame:
    frame = pd.read_csv(path, usecols=lambda col: col in {"lang", "source-variant", *SCORE_COLUMNS, "jql_training_domain_status"})
    required = {"lang", "source-variant", *SCORE_COLUMNS}
    missing = required - set(frame.columns)
    if missing:
        raise SystemExit(f"{path}: missing required columns: {sorted(missing)}")
    if frame[["lang", "source-variant"]].isna().any().any():
        raise SystemExit(f"{path}: null language or source identifier")
    for col in SCORE_COLUMNS:
        frame[col] = pd.to_numeric(frame[col], errors="raise")
    grouped = frame.groupby(["lang", "source-variant"], dropna=False)
    result = grouped[SCORE_COLUMNS].median().reset_index()
    result.insert(0, "population", population)
    result.insert(3, "rows", grouped.size().to_numpy())
    if "jql_training_domain_status" in frame.columns:
        domain = grouped["jql_training_domain_status"].agg(lambda v: ",".join(sorted(set(v.astype(str))))).reset_index(name="training_domain_status")
        result = result.merge(domain, on=["lang", "source-variant"], how="left")
    else:
        result["training_domain_status"] = "not_recorded"
    return result

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--full", type=Path, required=True)
    ap.add_argument("--retained", type=Path, required=True)
    ap.add_argument("--output-csv", type=Path, required=True)
    ap.add_argument("--output-json", type=Path, required=True)
    ap.add_argument("--output-md", type=Path, required=True)
    args = ap.parse_args()
    before = summarize(args.full, "before_global_pruning")
    after = summarize(args.retained, "retained_after_global_bottom_quartile_pruning")
    combined = pd.concat([before, after], ignore_index=True).sort_values(["lang", "source-variant", "population"])
    args.output_csv.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(args.output_csv, index=False)
    totals = {
        "before_global_pruning": int(pd.read_csv(args.full, usecols=["id"]).shape[0]),
        "retained_after_global_pruning": int(pd.read_csv(args.retained, usecols=["id"]).shape[0]),
    }
    payload = {
        "description": "Per-language, per-original-source medians of raw judge scores, independently quantile-normalized judge scores, and JQL consensus.",
        "median_score": "Median across rows in each language × source-variant cell.",
        "consensus_definition": "mean(gemma_z,mistral_z,llama_z) - 0.5 × population_std(gemma_z,mistral_z,llama_z)",
        "normalization_scope": "All assessment rows across all languages, independently per judge, before pruning.",
        "pruning_scope": "Global bottom 25% of normalized consensus across all languages.",
        "totals": totals, "groups": combined.to_dict(orient="records"),
    }
    args.output_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = [
        "# JQL median evaluation by language and source", "",
        f"- Before global pruning: {totals['before_global_pruning']:,} rows",
        f"- Retained after global bottom-quartile pruning: {totals['retained_after_global_pruning']:,} rows",
        "- Scores are medians within each language × original-source cell.",
        "- jql_consensus is the primary ranking metric; judge raw and normalized medians are diagnostics.",
        "- Normalization was performed per judge over the complete multilingual assessment pool before global pruning.", "",
        "| Population | Language | Source | Rows | Median consensus | Median Gemma z | Median Mistral z | Median Llama z | Training domain |",
        "|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in combined.to_dict(orient="records"):
        md.append(f"| {row['population']} | {row['lang']} | {row['source-variant']} | {int(row['rows'])} | {row['jql_consensus']:.6f} | {row['gemma_z']:.6f} | {row['mistral_z']:.6f} | {row['llama_z']:.6f} | {row.get('training_domain_status', 'not_recorded')} |")
    args.output_md.write_text("\n".join(md) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
