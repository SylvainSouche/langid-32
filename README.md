# langid-32

A reproducible multilingual language-identification corpus and benchmark project. The historical repository name reflects the original 32-language scope; the current target inventory contains **34 language labels**.

The project compares two compact character-based classifiers with a byte-level Transformer. Corpus construction, source rights, provenance and evaluation are treated as separate, auditable stages.

## Current objective

Build a balanced, reproducible text corpus for 34 language labels:

- The 24 official EU languages, including Maltese.
- Arabic, Catalan, Icelandic, Japanese, Korean, Russian and Turkish.
- Norwegian Bokmål (`nb`) and Nynorsk (`nn`) as separate labels.
- Chinese (`zh`), combining the intended Simplified and Traditional source varieties.

Maintain a candidate intake floor of **35,000 candidates per language**. After full-pool JQL scoring and global bottom-25% pruning, the approved separate selection action targets **30,000 sentences per language**: 15,000 allocated equally across source families and variants, followed by 15,000 allocated proportionally to actual post-first-pool remaining candidates. Both pools are sampled uniformly at random without replacement.

Final selection uses the two-pool source-family allocation described below; the legacy 30% preferred / 50% hard per-source cap is disabled.

The binding stage order, acquisition/privacy/JQL rules, execution limits, acceptance checks and workflow invocation procedure are in the [pipeline contract](docs/pipeline-contract.md). The separate [two-pool JQL language selection contract](docs/jql-language-selection.md) documents the approved 30,000-per-language selection, its profile targets and encrypted outputs.

## Voluntary source-selection decision

The project voluntarily does not use the Mozilla Data Collective repository or any data hosted there. We consider its contractual practices abusive. This is a project sourcing decision, not a legal finding about any other dataset.

## Historical staging and source-audit snapshot — 18–23 November 2026

**Preparation only — not release-ready.**

The current corpus — about 26,000 privacy-treated sentences per language after selection and privacy removal — is public on Hugging Face at [SylvainSouche/langid-32](https://huggingface.co/datasets/SylvainSouche/langid-32). The measurements below are historical staging/audit evidence from before that release.

Historical technical staging snapshot included:

| Staging set | Rows | Meaning |
|---|---:|---|
| Waiting-source acquisition | 613,860 | New source candidates across Catalan, Icelandic, Bokmål, Nynorsk, Korean and Arabic; includes 100,000 FineWeb2 backfill candidates |
| [HF-hosted Common Voice 22 CC0 text pilot](https://huggingface.co/datasets/fsicoli/common_voice_22_0) | 259,352 | Historical text-only pilot across 33 labels; Croatian has no source yet |
| Tatoeba CC0 refresh | 80,155 | Fresh staged export; concentrated in a subset of languages |
| DGT-TM 2021 refresh | 120,000 | 5,000 staged translation units per 24 EU languages |
| Legacy v5 candidate | 640,000 | Historical 32-label technical candidate; source balance and rights gates fail |

These are **separate staging artifacts and must not be summed**. They have not all been globally deduplicated against one another. They are not final usable-record counts.

The table above is the **18 November candidate-staging snapshot**. These separate artifacts were not globally deduplicated together and must not be treated as the current pipeline's candidate pool. The upstream source audits below were run after that snapshot; their measured source volume is not automatically integrated into the current staged workflow.

### Upstream source audits completed or underway on 23 November

- **Catalan:** full TeMU-BSC inventory now measures 605,468 distinct normalized strings across 17 README-identified CC0/CC0-waived constituents, after excluding aggregate copies and permission-only/unresolved files. The BSC legal corpus audit separately measured 5,220,918 DOGC sentence pairs plus smaller paragraph/document collections. The APDCAT data-sharing agreement remains the one specific BSC document to inspect for downstream scope.
- **Icelandic:** IGC2024 Filtered-1 full scan: 1,848,767 documents and 795.7M local whitespace tokens under CC BY 4.0. Greynir copper/silver/extra were also fully counted; keep gold test/dev material separate.
- **Norwegian:** Målfrid 2026 full scan: 1,550,489 distinct document IDs across Bokmål and Nynorsk, with 2.06B local whitespace tokens combined. NLOD 2.0 attribution and document-level third-party/personal-data exclusions remain.
- **Croatian:** MaCoCu-hr 2.0 full structural audit: 8,106,239 documents and 62,797,162 paragraphs; CLARIN.SI declares CC0. Paragraph quality, fluency and sensitive-information flags must be retained.
- **Slovenian:** MaCoCu-sl 2.0 audit is retrying after a CLARIN connection timeout. ParlaMint 4.0 is being audited for Icelandic, Slovenian and Turkish.
- **Maltese:** MaCoCu-mt 2.0 is a newly identified CC0 source (537,336 catalogue texts; 347.9M catalogue words); its full XML audit is running. Korpus Malti is a separate, much larger corpus but carries CC BY-NC-SA 4.0 and includes literary material by permission, so it is not substituted for the CC0 source.
- **Irish:** Gaois legislation TMX audit: 984,006 Irish segments, 478,948 distinct normalized segments across six files, CC BY 4.0 for the DCU derivative translation memories. This is a legal/administrative register, not general contemporary Irish.
- **Japanese:** Soranoha v0.2 full plaintext audit: 17,308 works, 232.7M characters and 5.42M punctuation/line-break sentence segments. Works are stated to be public domain in Japan; bibliographic metadata needs CC BY 4.0 attribution.
- **Korean:** cleaned 2026-07-01 Wikipedia release: 593,006 articles and 17.77M heuristic sentence segments. Its CC BY-SA 4.0/GFDL terms remain a compatibility decision, not a CC BY/CC0 source.
- **Arabic:** the official UN download route currently redirects to the landing page rather than returning the archive. A full audit of all 19.28M train rows plus dev/test in the CC BY 4.0 HF derivative is now running; its schema still lacks source document IDs/URLs and row-level provenance.

These are **upstream audit measures**, not final usable-record counts. They must still pass the active acquisition adapter, normalization, accepted privacy screen, language/content and candidate-boundary deduplication gates before they can enter the current JQL assessment. The approved two-pool selection runs only after JQL pruning; manual privacy review remains mandatory before any external release.

The waiting-source artifact is historical and not reused by the clean pipeline. Current source decisions follow dataset-editor declarations; sources explicitly limited to research-only/non-commercial use incompatible with the project target are blocked and retired. In particular:

- Catalan: BSC/TeMU require source-declared attribution and provenance; FineWeb2 is an active source under its publisher’s ODC-BY 1.0 declaration.
- Icelandic: IGC2024 and Greynir are CC BY 4.0 sources; FineWeb2 is an active source under its publisher’s ODC-BY 1.0 declaration.
- Bokmål and Nynorsk: Målfrid 2026 is a substantial NLOD 2.0 source, but each current 50k candidate batch comes from that one source.
- Korean: follow the publisher-declared CC BY-SA/GFDL terms for Wikipedia and CC BY-SA 3.0 for the selected Parallel Bible; preserve attribution and change notices.
- Arabic: follow the derivative publisher’s CC BY 4.0 declaration and include the UN acknowledgement/citation required by the source editor.

See the [canonical source register](docs/source-register.md) for every source investigated or acquired, its measured status, rights position and retired routes. The [dated corpus status report](docs/corpus-status-2026-11-17.md) and [candidate audits](docs/candidate-audit-v5.md) preserve historical measurements; they are not current acquisition plans. The [v6 corpus policy](docs/corpus-policy-v6.md) defines selection rules.

## Current staged data preparation rules

The binding stage order and acceptance criteria are in the [pipeline contract](docs/pipeline-contract.md). In summary:

1. Acquire current sources afresh and validate the four approved pinned historical snapshots before fresh acquisition begins.
2. Normalize text/language, apply source quality checks and the accepted privacy screen, then enforce up to 20,000 eligible unique records per original source × language, using the central configuration.
3. Build the complete candidate pool, preserve original-source provenance, remove within-language duplicates and remove every occurrence of cross-language text collisions.
4. Assess **every** post-filter candidate row with the three JQL heads; no 1,000-per-language sampling.
5. Independently quantile-normalize each judge over the full combined assessment corpus, calculate the agreed consensus and prune the global bottom 25%.
6. Produce full per-language × original-source counts and encrypted review artifacts. Preserve document/group IDs for later split integrity.
7. Stop for manual privacy review before any external release.

The approved final selection targets 30,000 records per language using the two-pool rule documented in [docs/jql-language-selection.md](docs/jql-language-selection.md). The legacy 30% preferred / 50% hard per-source balancing rule is disabled. The accepted privacy implementation is heuristic; its output is held for manual review before any external release.
The staged acquisition workflow does not yet cover every audited/registered source: Greynir Copper/Silver, MaCoCu, ParlaMint and Soranoha still require production extraction verification. IGC2024 Filtered-1 is acquired through the Icelandic waiting-source adapter. Their status is recorded in the [source adapter coverage audit](docs/pipeline-contract.md#source-adapter-coverage-audit); do not assume they are present in the current candidate pool.

Raw downloads and private provenance sidecars are not committed to Git. GitHub Actions artifacts are temporary preparation outputs, not public releases.

## Rights and licensing

The project follows each dataset editor’s declared licence and attribution requirements; it does not conduct independent upstream-rights adjudication or invent additional review gates.

- Source text rights and compilation/database rights are tracked separately.
- Preserve source provenance and apply the attribution requirements explicitly stated by the dataset editor.
- CC BY material may be included if its conditions can be met; the release must carry the appropriate attribution. A mixed release is not relabelled CC0.
- Sources explicitly declared research-only or non-commercial-only by their publishers and incompatible with the project target are marked blocked and retired, not left in an open-ended review queue.
- If every included source is genuinely CC0/public domain and all other rights checks pass, the release may be CC0. Otherwise the release licence and attribution package must reflect the included sources and their obligations.

### Web-extracted text

For FineWeb and FineWeb2, follow the dataset editors’ ODC-BY 1.0 declarations and preserve publisher attribution, dataset revision and source/crawl provenance. No additional upstream-page legal-review gate is imposed.

- Preserve each source’s declared licence and required attribution; do not relabel mixed-source content CC0.
- FineWeb and FineWeb2 are included under their publishers’ ODC-BY 1.0 declarations. Keep revision, shard/row-group, crawl and source URL provenance.
- The project does not independently adjudicate underlying-page rights or impose additional upstream legal-review gates.

Rights holders and affected persons can submit copyright, database-rights, privacy, source-terms and removal notices to **[abuse@souche.fr](mailto:abuse@souche.fr)**. The mailbox is configured in the project maintainer's email client and has successfully received and acknowledged a test message. Operational case handling, source-level traceability and removal controls still need to be validated before release. See [Terms of Use](docs/terms-of-use.md), [Notice and Takedown](docs/notice-and-takedown.md), [web-text release controls](docs/web-text-release-controls.md), and the [source attribution and citation register](docs/source-attribution-register.md), and the [canonical source register](docs/source-register.md).

## Reproducible development

Install and test the Python package:

```sh
python -m pip install -e ".[dev]"
python -m pytest -q
```

Commands: `langid32-merge` merges source-normalized JSONL records, `langid32-prepare-training` builds the training splits from the published Parquets, and `langid32-train` trains one route. See [training-pipeline.md](docs/training-pipeline.md).

## Model routes

- **A1:** hashed character n-gram features with a sparse linear classifier.
- **A2:** hashed character n-gram EmbeddingBag with a compact linear head.
- **B:** byte-level Transformer trained from scratch.

All three predict 34 independent language-presence scores, so a mixed-language text can
score high for several languages. Training, stopping rules, acceptance targets and the
out-of-corpus tests (Wikipedia, FLORES+) are defined in the
[evaluation policy](docs/evaluation-policy.md); commands are in the
[training pipeline](docs/training-pipeline.md).

The [model documentation](docs/models/README.md) states the objectives with their numeric
targets and allowed leeway, compares the models with existing identifiers (lid.176,
GlotLID, OpenLID, NLLB, langid.py, Lingua, CLD2) on accuracy and on what they need to run,
describes each route's design and lineage, and lists the next steps to make them lighter.

## Contact

For project questions and rights notices: [abuse@souche.fr](mailto:abuse@souche.fr).

## Pipeline on GitHub Actions

The corpus is built and published by a chain of workflows; each starts automatically when
the previous one succeeds on `main`, and each can also be started by hand with a run ID:

1. `langid-32 staged corpus pipeline` — started by a guarded change to `pipeline-trigger.json`:
   fresh acquisition (up to 20,000 eligible records per source × language), normalization,
   privacy screen, candidate pool and full JQL assessment input. Page-level exclusions
   (forums and comments, and for `hr` non-Croatian outlets and `.rs` pages) are applied
   here; see [configuration](docs/configuration.md#page-level-exclusions).
2. `Parallel JQL full-pool scoring and global pruning` — three JQL heads on every candidate,
   global normalization, bottom-25% pruning.
3. `Select two-pool JQL language corpus` — 30,000 sentences per language, then privacy
   post-treatment (pattern rules plus `config/privacy-manual-exclusions.json`).
4. `Publish language corpus to Hugging Face` — uploads the Parquets, manifests and dataset card.
5. `PII scan published language corpus` — scans the published files.

`Out-of-scope corpus to Hugging Face` (started by hand) builds the `other` set from
FineWeb-2 for ~100 languages outside the 34 and publishes it under `out_of_scope/` in the
same dataset; it never touches `data/`. See [training-pipeline.md](docs/training-pipeline.md).

`Export sentence provenance` (started by hand with a pipeline run ID) decrypts that run's
candidate checkpoint, extracts each sentence's URL or document id keyed by the published
sentence id, and re-encrypts the table with the export key for download.

`Prepare dataset and train three language-ID routes` trains and evaluates the models from
a chosen revision of the Hugging Face dataset. The tag `corpus-pipeline-final` preserves the
repository as it was before the one-off audit and probe workflows were removed.
