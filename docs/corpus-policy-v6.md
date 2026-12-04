# Corpus v6 acquisition and selection policy

Status: approved project policy, updated 2026-12-04. The automated pipeline performs full-pool JQL scoring and global bottom-25% pruning, then a separate approved selection workflow produces the private 30,000-per-language output. This does not publish a public dataset; manual privacy review remains mandatory before external release.

The first-pass acquisition target is a separate control: up to 20,000 eligible unique records per original source × language after source-local normalization, quality and privacy screening. This is an intake cap, not the final 30,000-per-language selection and not a guarantee that 20,000 remain after global deduplication and cross-language collision removal.

## Target and retention

- Build a **30,000-record usable pool per language** (34 languages; maximum target pool 1,020,000).
- Preserve the first **20,000 records per language as the core pool** for the first model comparison.
- Keep any accepted records above 20,000, up to 30,000, as **reserve material**. Do not discard it or silently mix it into the first 20k core set.
- If a language has fewer than 30,000 usable records after all available sources are exhausted, retain the shortfall explicitly; do not pad with low-quality or mislabeled records.

## Source-family allocation

The final selection does not enforce the legacy 30% preferred / 50% hard source-share caps. It uses two distinct random pools after global JQL pruning:

- Pool 1 allocates 15,000 records per language equally across available source families, then equally across categories/variants within each family. Capacity shortfalls are redistributed equally.
- Pool 2 allocates another 15,000 records per language in proportion to the actual candidate counts remaining after Pool 1, using largest-remainder rounding.

The family key is the normalized source column; the variant key is source-variant. Do not treat categories/variants as independent source families. The second pool must use the post-first-pool residual population, not the original candidate counts.

## Mandatory exclusions

Remove a record entirely (do not redact or repair it) if it:
- matches the project's PII/identifier exclusion rules (including email addresses, URLs, IP addresses, phone-like identifiers and long numeric identifiers under the agreed conservative patterns); or
- has normalized text that occurs under more than one language label anywhere in the combined candidate.

For cross-language collisions, remove **every occurrence of the colliding normalized string from every language**. Do not keep the first language, majority label, or earliest source. Within-language exact duplicates are also reduced to one record, retaining deterministic provenance for the kept copy.

These exclusions are applied globally across all staged sources before **final source-share selection**. The earlier first-pass acquisition cap is applied independently inside each source adapter after its own quality/privacy filtering. Report excluded counts by original source and language, without exposing the matched personal text in reports.

## Selection order

1. Acquire and stage eligible sources with immutable release identifiers and file hashes. During this first pass, each original source × language may contribute up to 20,000 eligible unique rows after source-local quality/privacy screening.
2. Apply shared NFC and whitespace normalization and common length/script sanity checks at the candidate boundary.
3. Remove PII/identifier matches, within-language exact duplicates and every occurrence of cross-language collision strings across the complete combined candidate pool.
4. Preserve stable document/group IDs and source provenance. Actual split assignment remains a later stage after selection.
5. Score every post-filter candidate row with Gemma, Mistral and Llama JQL heads; independently quantile-normalize each judge over the complete combined assessment corpus; calculate the agreed consensus; remove the global bottom 25%.
6. Run the separate approved selection action on the JQL-pruned pool. For Pool 1, allocate 15,000 per language equally across source families and then equally across categories/variants within each family, redistributing capacity shortfalls equally.
7. For Pool 2, allocate 15,000 per language proportionally to actual remaining candidate counts after Pool 1, using largest-remainder rounding. Sample both pools uniformly at random without replacement; do not rank or filter by JQL score or any other quality distinction.
8. Write one Parquet file per language and a metadata manifest with pool/family/variant counts and hashes. Encrypt the corpus artifact and remove plaintext workspaces. Manual privacy review remains required before external release.

Steps 6–8 are implemented in the separate two-pool selection workflow and are configured centrally for test, debug and release profiles. The selection workflow is not a public release step.

## Source priority and acquisition status

The current source list and all acquisition decisions are maintained in the [canonical source register](source-register.md). That register distinguishes sources actually staged from desk-researched alternatives, failed downloads and routes explicitly not pursued. This policy does not authorise acquisition from every source mentioned in historical audit or discovery documents.

Current technical candidates include the text-only Common Voice pilot, Tatoeba CC0, DGT-TM 2021, Målfrid 2026, IGC2024 Filtered-1, GreynirCorpus, TeMU-BSC, BSC Legal Catalan-Spanish, Catalan-DPO-V2, Korean Wikipedia, UN Arabic-English Filtered, FineWeb and FineWeb2. Each has a separate rights and attribution status; staged does not mean cleared. See the source register for exact counts, run links, conditions and decisions.

JRC-Acquis, Europarl v7, HPLT 3.0 and OPUS were investigated but are not in the current staged candidate artifacts. Leipzig bulk-archive discovery did not identify target archive links, but the separate REST API has now been probed successfully: it exposes 104 catalogue entries and corpora for 20/34 target labels, with per-sentence source IDs, URLs and dates. It remains on rights hold; the API's CC BY 4.0 label does not clear underlying news/web/Wikipedia works, and no Leipzig sentence text has been acquired. See the [Leipzig REST API audit](leipzig-rest-api-audit-2026-11-18.md). The Korea.kr/Korean legal-portal route and Korean Law Open Data API were not pursued; they are not current acquisition priorities. Do not revive these routes implicitly.

The Common Voice pilot uses only the HF-hosted [CC0-1.0 dataset fsicoli/common_voice_22_0](https://huggingface.co/datasets/fsicoli/common_voice_22_0). The workflow fetches transcript TSVs only, pins the resolved HF revision and preserves row-level sentence IDs and locale-file hashes; it does not fetch audio or speaker/demographic metadata. Croatian (hr) is not present in this source and remains a source gap pending an independent alternative. The project voluntarily does not use the Mozilla Data Collective repository or any data hosted there because we consider its contractual practices abusive.

FineWeb2 is not a default backfill source for a public release: all FineWeb/FineWeb2 excerpts remain on legal hold pending defensible excerpt-level rights analysis. FineWeb original is English-only and subject to the same underlying-page rights issue.

## Reproducibility and release status

- Pin dataset release, retrieval date, source URL, licence/terms, file SHA-256 and adapter version.
- Keep raw downloads and private provenance sidecars out of Git.
- Retain source-specific licence and attribution conditions; a source's compilation licence does not settle rights in underlying text.
- A technically validated candidate is not automatically rights-cleared or suitable for redistribution.
