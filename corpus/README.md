# Corpus creation

<!-- objective: copy of docs/objective.md -->
**Objective.** Produce language identification models with a reproducible, automatic process. The
[GitHub project](https://github.com/SylvainSouche/langid-32) provides the tools, the platform that
curates the text, and the definitions of the sources and of the pipeline. From these it produces both
the [datasets](https://huggingface.co/datasets/SylvainSouche/langid-32) and the
[models](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/README.md).

You can use it in three ways:
- **the GitHub project**, to produce your own datasets and models;
- **the datasets**, for any use you see fit;
- **the models**, to identify languages.
<!-- /objective -->

From public sources to the published dataset. `langid32 dataset build` starts it, on GitHub or on this
computer ([guide](../docs/routes.md)). On GitHub Actions the workflows run in this order:

1. `langid32-pipeline.yml`: acquisition, candidate pool and scoring input (`stages/`).
2. `score-jql-assessment.yml`: quality scores for every candidate.
3. `select-jql-language-corpus.yml`: selection per language, then privacy treatment.
4. `publish-jql-language-corpus-to-hf.yml`: upload to Hugging Face, only when asked: `langid32 dataset publish`.
5. `pii-scan.yml`: scan of the published files.

`out-of-scope-corpus.yml` builds the `other` set separately. The rules are in the
[pipeline contract](../docs/pipeline-contract.md), whose script paths predate this layout:
`scripts/` there means `corpus/` or `ci/`, and `stages/` means `corpus/stages/`.

| Script | Purpose |
|---|---|
| `acquire_gaois_irish_legislation.py` | Acquire a bounded, deduplicated Irish-side sample from Gaois legislation TMX. |
| `acquire_leipzig_balanced.py` | Stream up to 20,000 eligible unique entries per Leipzig source and language. |
| `acquire_out_of_scope.py` | Acquire and assemble the out-of-scope ("other") sentence set. |
| `acquire_waiting_sources.py` | Acquire bounded waiting-source samples with row-level provenance and rights status. |
| `build_multisource_candidate.py` | Assemble the current source artifacts and build the 34-label core/reserve candidate. |
| `check_sentence_boundaries.py` | Flag likely sentence chunks using Unicode-aware capitalization and punctuation. |
| `consensus_report.py` | Per language |
| `curate_common_voice_hf.py` | Build a small, text-only Common Voice candidate sample from private Common Voice TSVs. |
| `download_common_voice_hf.py` | Fetch only Common Voice 22 validated sentence TSVs from the Hugging Face text tree. |
| `export_provenance.py` | Export per-sentence provenance from the candidate checkpoint, keyed by published sentence id. |
| `lid_check.py` | Check every sentence of the published dataset with two independent identifiers. |
| `merge_jql_ratings.py` | Merge sharded JQL ratings, quantile-normalize judges, and add quality flags. |
| `pii_scan.py` | Find full names and phone numbers in the langid-32 parquet files. |
| `post_treat_jql_corpus.py` | Remove privacy-sensitive rows and optionally preserve them in a separate review dataset. |
| `sample_jql_assessment.py` | Stream every filtered acquisition-pool record into the full JQL Parquet. |
| `score_corpus_with_baselines.py` | Run off-the-shelf language identifiers over every corpus sentence and store the results. |
| `score_jql_batch.py` | Score one FIFO batch of deterministic JQL Parquet shards with one model load. |
| `score_jql_parquet.py` | Run the three balanced JQL-Edu regression heads on a langid-32 Parquet sample. |
| `score_specialised.py` | Score corpus sentences with specialised identifiers that only cover a few of our languages. |
| `select_jql_consensus.py` | Uniformly sample the approved balanced and proportional JQL pools. |
| `split_jql_parquet.py` | Stream a full JQL assessment Parquet into deterministic, balanced row shards. |
| `stage_tatoeba.py` | Stage Tatoeba CC0 sentences with translation-base grouping and provenance. |
