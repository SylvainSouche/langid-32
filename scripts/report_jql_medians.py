#!/usr/bin/env python3
"""Report post-JQL retained counts and rating distributions by language/source."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import pandas as pd

SCORE_COLUMNS = [
    "gemma_raw", "mistral_raw", "llama_raw",
    "gemma_z", "mistral_z", "llama_z",
    "jql_mean", "jql_disagreement", "jql_consensus",
]

SOURCE_DESCRIPTIONS = {
    "common_voice_v22": "Validated Common Voice 22.0 transcripts: short, crowd-contributed spoken-language sentences; text-only HF CC0 conversion.",
    "fineweb2": "FineWeb2 v2.1.1 web-crawl text for the language-specific subset; broad contemporary web prose with crawl/source provenance.",
    "fineweb": "FineWeb v1.4.0 English web-crawl text, retaining dataset revision and source/crawl provenance.",
    "dgt_tm_2021": "European Commission JRC DGT-TM 2021 translation-memory segments from EU institutional material; multilingual and translation-oriented.",
    "dgt-tm-2021": "European Commission JRC DGT-TM 2021 translation-memory segments from EU institutional material; multilingual and translation-oriented.",
    "tatoeba-cc0": "Tatoeba dedicated CC0 sentence export: community-contributed example sentences, often translation-linked.",
    "macocu_mt_2": "MaCoCu Maltese 2.0 web-crawled corpus, with paragraph-level language/quality flags and document provenance.",
    "macocu_sl_2": "MaCoCu Slovenian 2.0 web-crawled corpus, with paragraph-level language/quality flags and document provenance.",
    "parlamint_is": "ParlaMint Icelandic parliamentary proceedings: structured debate/speech transcripts with session provenance.",
    "parlamint_sl": "ParlaMint Slovenian parliamentary proceedings: structured debate/speech transcripts with session provenance.",
    "parlamint_tr": "ParlaMint Turkish parliamentary proceedings: structured debate/speech transcripts with session provenance.",
    "temu_cc0": "Catalan CC0 text collection (Temu): a mixture of public-sector, conversational, literary, intent/template and Wikidata sentence sources; filename identifies the component.",
    "bsc_legal": "Barcelona Supercomputing Center legal parallel-text collection; component files include Catalan/Spanish administrative and legal documents.",
    "un_arabic_english_filtered": "Filtered UN Arabic-English parallel-corpus derivative, retaining the dataset editor's attribution and provenance requirements.",
    "leipzig_news": "Leipzig Corpora Collection news sentences collected from online news sources, with archive/source provenance.",
    "leipzig_wikipedia": "Leipzig Corpora Collection Wikipedia sentences: encyclopedic prose with article/archive provenance.",
    "tatoeba_cc0": "Tatoeba's dedicated CC0 sentence export: community-contributed example sentences, often translation-linked.",
    "greynir_copper": "GreynirCorpus Icelandic Copper partition: parsed sentences from Icelandic news/government articles, preserving article URLs and corpus IDs.",
    "greynir_silver": "GreynirCorpus Icelandic Silver partition: parsed sentences from Icelandic news/government articles, preserving article URLs and corpus IDs.",
    "igc": "Icelandic Gigaword Corpus Filtered-1: filtered Icelandic text with TEI archive/path and original-source provenance.",
    "maalfrid2026": "Målfrid 2026 Norwegian Bokmål/Nynorsk text corpus, preserving document, domain and paragraph provenance.",
    "macocu": "MaCoCu 2.0 web-crawled corpora for Croatian, Maltese and Slovenian, with paragraph-level quality and provenance metadata.",
    "parlamint": "ParlaMint parliamentary proceedings: structured parliamentary speech transcripts with speaker/session provenance.",
    "un_arabic_english_filtered": "Filtered UN Arabic-English parallel-corpus derivative, retaining the dataset editor's attribution and provenance requirements.",
    "korean_wikipedia_20231101": "Korean Wikipedia article text from the pinned 2023-11-01 snapshot.",
    "gaois_irish_legislation": "Gaois Irish legislation translation-memory export: legal/administrative Irish segments from a 2018 release.",
    "bsc_legal": "Catalan/Spanish legal text collection with document-level provenance.",
    "waiting": "Language-specific waiting-source corpus adapter; consult the source identifier and source register for the precise upstream collection.",
}

def describe_source(source: str) -> str:
    key = str(source).strip().lower()
    if key in SOURCE_DESCRIPTIONS:
        return SOURCE_DESCRIPTIONS[key]
    prefix = key.split(":", 1)[0]
    if prefix in SOURCE_DESCRIPTIONS:
        base = SOURCE_DESCRIPTIONS[prefix]
        if prefix == "temu_cc0" and ":" in key:
            return base + " Component: " + key.split(":", 1)[1] + "."
        if prefix == "bsc_legal" and ":" in key:
            component = key.split(":", 1)[1]
            details = {
                "apdcat_ca-es.docs.jsonl": "APDCat administrative/public-sector documents in Catalan and Spanish.",
                "dogc_ca-es.tsv": "Official Gazette of Catalonia (DOGC) Catalan/Spanish legal texts.",
                "legal_ca-es_dataset_clean.tsv": "Cleaned Catalan-Spanish legal parallel-text dataset.",
            }
            return details.get(component, base)
        return base
    for token, description in SOURCE_DESCRIPTIONS.items():
        if key.startswith(token):
            return description
    return "Source-specific corpus adapter; see docs/source-register.md for the registered upstream source and licence/attribution notes."

def summarize(path: Path, population: str) -> pd.DataFrame:
    wanted = {"lang", "source-variant", *SCORE_COLUMNS, "jql_training_domain_status"}
    frame = pd.read_csv(path, usecols=lambda col: col in wanted)
    required = {"lang", "source-variant", *SCORE_COLUMNS}
    missing = required - set(frame.columns)
    if missing:
        raise SystemExit(f"{path}: missing required columns: {sorted(missing)}")
    if frame[["lang", "source-variant"]].isna().any().any():
        raise SystemExit(f"{path}: null language or source identifier")
    for col in SCORE_COLUMNS:
        frame[col] = pd.to_numeric(frame[col], errors="raise")
    rows = []
    for (language, source), group in frame.groupby(["lang", "source-variant"], dropna=False):
        record = {
            "population": population,
            "language": str(language),
            "source": str(source),
            "sentences": int(len(group)),
            "source_description": describe_source(str(source)),
        }
        if "jql_training_domain_status" in group:
            record["training_domain_status"] = ",".join(sorted(set(group["jql_training_domain_status"].astype(str))))
        else:
            record["training_domain_status"] = "not_recorded"
        for col in SCORE_COLUMNS:
            values = group[col]
            record[f"{col}_mean"] = float(values.mean())
            record[f"{col}_std_population"] = float(values.std(ddof=0))
            record[f"{col}_median"] = float(values.median())
            record[f"{col}_p10"] = float(values.quantile(0.10))
            record[f"{col}_p90"] = float(values.quantile(0.90))
        rows.append(record)
    return pd.DataFrame(rows)

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--full", type=Path, required=True)
    ap.add_argument("--retained", type=Path, required=True)
    ap.add_argument("--output-csv", type=Path, required=True)
    ap.add_argument("--output-json", type=Path, required=True)
    ap.add_argument("--output-md", type=Path, required=True)
    args = ap.parse_args()

    before = summarize(args.full, "before_global_pruning").sort_values(["language", "source"])
    retained_details = summarize(
        args.retained, "retained_after_global_bottom_quartile_pruning"
    )
    keys = ["language", "source"]
    before_counts = before[
        keys + ["sentences", "source_description", "training_domain_status"]
    ].rename(columns={"sentences": "before_sentences"})
    retained_counts = retained_details[
        keys + ["sentences"]
    ].rename(columns={"sentences": "retained_sentences"})
    # Start from every pre-pruning group so a source that loses all rows is still
    # visible with retained_sentences=0 and no fabricated rating statistics.
    after = before_counts.merge(retained_counts, on=keys, how="left", validate="one_to_one")
    after = after.merge(
        retained_details.drop(columns=[
            "population", "sentences", "source_description", "training_domain_status"
        ]),
        on=keys, how="left", validate="one_to_one"
    )
    after["retained_sentences"] = after["retained_sentences"].fillna(0).astype(int)
    after["pruned_sentences"] = after["before_sentences"] - after["retained_sentences"]
    after["retained_share"] = after["retained_sentences"] / after["before_sentences"]
    after = after.sort_values(keys).reset_index(drop=True)

    args.output_csv.parent.mkdir(parents=True, exist_ok=True)
    after.to_csv(args.output_csv, index=False)
    totals = {
        "before_global_pruning": int(before["sentences"].sum()),
        "pruned_globally": int(before["sentences"].sum() - after["retained_sentences"].sum()),
        "retained_after_global_bottom_quartile_pruning": int(after["retained_sentences"].sum()),
        "language_source_groups": int(len(after)),
        "languages": int(after["language"].nunique()),
        "original_sources": int(after["source"].nunique()),
    }
    def json_records(frame: pd.DataFrame) -> list[dict]:
        safe = frame.astype(object).where(pd.notna(frame), None)
        return safe.to_dict(orient="records")

    payload = {
        "source_scoring_run": "47211417154",
        "description": "Per-language × original-source retained sentence counts and descriptive JQL rating distributions.",
        "totals": totals,
        "rating_statistics": "For each raw judge score, globally normalized judge z-score, JQL mean, per-sentence judge disagreement and consensus: group mean, population standard deviation (ddof=0), median, p10 and p90.",
        "normalization": "Each judge is independently rank/quantile-normalized to a standard normal over the complete multilingual assessment pool before pruning. Z-score statistics shown here are summarized within each language × source group.",
        "consensus_definition": "mean(gemma_z,mistral_z,llama_z) - 0.5 × population_std(gemma_z,mistral_z,llama_z) per sentence.",
        "pruning": "The global bottom 25% of consensus scores was removed across all languages; this was not a per-language or per-source quota.",
        "final_selection": "Not performed. The final per-language corpus target and source mix remain pending user approval.",
        "groups": json_records(after),
        "full_assessment_group_statistics": json_records(before),
    }
    args.output_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = [
        "# JQL release report — language by original source", "",
        f"- Full scored pool: **{totals['before_global_pruning']:,}** sentences",
        f"- Globally pruned: **{totals['pruned_globally']:,}** sentences",
        f"- Remaining after pruning: **{totals['retained_after_global_bottom_quartile_pruning']:,}** sentences",
        f"- Languages: **{totals['languages']}**; original sources: **{totals['original_sources']}**; language/source groups: **{totals['language_source_groups']}**",
        "- Remaining count is after one global bottom-quartile cut; it is not the final training-set selection.",
        "- Scores below are mean ± population standard deviation within each language/source group. Primary rating is JQL consensus; judge z-scores were standardized globally per judge before pruning.", "",
        "| Language | Original source | Remaining | Before | Pruned | Consensus mean ± SD | Gemma z mean ± SD | Mistral z mean ± SD | Llama z mean ± SD | Training domain |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in after.to_dict(orient="records"):
        fmt = lambda col: ("—" if pd.isna(row[col + "_mean"]) else f"{row[col + '_mean']:.4f} ± {row[col + '_std_population']:.4f}")
        md.append(
            f"| {row['language']} | **{row['source']}** — {row['source_description']} "
            f"| {int(row['retained_sentences']):,} | {int(row['before_sentences']):,} "
            f"| {int(row['pruned_sentences']):,} | {fmt('jql_consensus')} "
            f"| {fmt('gemma_z')} | {fmt('mistral_z')} | {fmt('llama_z')} "
            f"| {row['training_domain_status']} |"
        )
    md.extend([
        "", "## Interpretation", "",
        "- *_raw: model regression output (nominal 0–5); raw scales can differ by judge.",
        "- *_z: each judge's raw scores mapped by average rank to standard-normal quantiles across the entire multilingual pool.",
        "- jql_mean: mean of the three per-sentence judge z-scores.",
        "- jql_disagreement: population standard deviation among the three judge z-scores for that sentence.",
        "- jql_consensus: jql_mean - 0.5 × jql_disagreement; higher is better under the current ranking rule.",
        "- The CSV/JSON include mean, population SD, median, p10 and p90 for every raw/standardized judge score and consensus metric, per language/source group.",
        "- This is a technical quality report, not a rights clearance. See docs/source-register.md for current licence/attribution status.",
        "- No final 30k-per-language selection or source balancing has been applied.",
    ])
    args.output_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"totals": totals, "csv": str(args.output_csv), "json": str(args.output_json), "markdown": str(args.output_md)}))

if __name__ == "__main__":
    main()
