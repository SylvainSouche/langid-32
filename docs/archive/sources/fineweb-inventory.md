> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

> **Technical source note.** This document describes the bounded English FineWeb extraction and historical candidate-v5 integration. FineWeb is used under the ODC-BY 1.0 licence its publisher states (see the [licensing policy](../../huggingface-licensing.md)). Current status: [source register](source-register-2026-12-16.md).

# English FineWeb source inventory

Extraction date: 2026-11-16. Source: [HuggingFaceFW/fineweb](https://huggingface.co/datasets/HuggingFaceFW/fineweb), the English Common Crawl corpus. The dataset card describes more than 18.5 trillion tokens of cleaned English web data, built from Common Crawl snapshots, with ODC-By 1.0 as the dataset/compilation licence. That licence does not resolve rights in each underlying crawled page. See the [official dataset card](https://huggingface.co/datasets/HuggingFaceFW/fineweb).

## Bounded extraction

The extractor reads selected Parquet row groups remotely through DuckDB HTTP range requests. It does not download whole shards and does not commit corpus text to Git.

- GitHub Actions run: [43948050604](https://github.com/SylvainSouche/langid-32/actions/runs/43948050604)
- Artifact: `fineweb-en-20000-v1.4.0`, 14-day retention; artifact ID `14264699818`
- FineWeb source revision: `9bb295ddab0e05d785b879661af7260fed5140fc` (v1.4.0)
- 24 selected Parquet shards, from 24 distinct Common Crawl dumps
- 4 selected row groups per shard
- 95,979 source documents read
- 61,715 distinct hostnames in the scanned documents
- 1,098,372 sentence candidates after sentence-level filters and document cap
- 20,000 selected English sentences: 16,000 train / 2,000 validation / 2,000 test

The selection is deterministic for the pinned source revision and seed, but it is a bounded sample, not a statistically representative census of FineWeb. Per-shard object identifiers are retained in the provenance sidecar. The pinned rerun produced byte-identical public train/validation/test JSONL files to the earlier `main`-branch extraction; only the provenance sidecar differs because it records the pinned commit instead of the branch name.

## Selected-sample audit

| Metric | Result |
|---|---:|
| Unique normalized sentences | 20,000 |
| Distinct selected hostnames | 15,705 |
| Distinct Common Crawl dumps | 24 |
| Largest hostname contribution | 21 sentences (0.105%) |
| Median sentence length | 108 characters |
| 95th percentile sentence length | 253 characters |
| Maximum sentence length | 399 characters |
| Minimum selected FineWeb language score | 0.90005 |
| Median selected language score | 0.95428 |
| Email / URL / IPv4 matches remaining | 0 / 0 / 0 |
| Phone-like review flags | 19 |
| 9+ digit-sequence review flags | 5 |

The hostname distribution is notably diffuse: the largest host contributes only 21 of the 20,000 selected records. The 24 selected shards span 24 crawl dumps, rather than one crawl snapshot. This does not establish genre balance or sentence-level ground truth.

Filters include NFC/whitespace normalization, 25–400 character bounds, FineWeb language score >= 0.90, English-language label, minimum alphabetic content and five-word minimum, sentence-ending check, exact sentence deduplication, a 20-sentence-per-document cap, and exclusion of email, URL and IPv4 matches. Phone-like and long numeric sequences are retained for review rather than automatically discarded.

## Integration in candidate v5

The FineWeb source was staged into the common source-neutral schema and merged with FineWeb2, DGT-TM 2021 and Tatoeba CC0. The resulting 32-language candidate is documented in [candidate-audit-v5.md](../corpus/candidate-audit-v5.md).

FineWeb contributes 5,968 records to the final 640,000-record v5 candidate (all English), as recorded in the final v5 audit. The final English class is 29.84% FineWeb, 62.43% Tatoeba CC0 and 7.73% DGT-TM 2021. This replaces the preliminary figures in the original extraction note. The merge uses the available source pools without fixed source quotas; the English candidate pools were 20,000 FineWeb, 41,230 Tatoeba and 5,000 DGT-TM records. This is a material improvement over the v4 English class, which contained no web-crawl source, but English remains more Tatoeba-heavy than most other classes.

## Rights and privacy

- FineWeb publisher declares ODC-BY 1.0. Follow that declaration and preserve publisher attribution and source/crawl provenance.
- The sample excludes email, URL and IPv4 regex matches, but this is not complete PII clearance.
- Phone-like and long-number matches are review flags, not proof of personal data.
- Apply the project’s normal privacy and language-quality filters. No additional upstream-rights review is required by project policy.
