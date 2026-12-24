> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# langid-32 pipeline contract and execution protocol

**Status:** contract and implementation audit, refreshed 2026-11-26 against `main` commit `71fde5b0c2b02b34783d120fdfa3ada0c290f71f`. CI run [45798217209](https://github.com/SylvainSouche/langid-32/actions/runs/45798217209) passed all 110 tests, including the synthetic JQL integration test, actionlint, script compilation and Make dependency validation. This verifies the tested code paths only; it is **not** a successful real-data end-to-end pipeline run.

**Authority:** this is the single pipeline-level source of truth for stage order, acceptance criteria, execution constraints and the rule for triggering a run. Numeric acquisition/JQL settings remain centralized in `config/langid32.toml`; source-specific rights and inclusion decisions remain in `docs/source-register.md`. If those sources conflict with this contract, stop and reconcile them in a reviewed change. Never silently choose one.

## 1. Required outcome and stop point

Two runs need not give the same sentences: see [what changes from one run to the next](../models/reproducibility-2026-12-16.md).

**Language inventory (34 labels, established near project start):** the 24 official EU languages, including Maltese; Arabic, Catalan, Icelandic, Japanese, Korean, Russian and Turkish; Norwegian Bokmål (`nb`) and Nynorsk (`nn`) as separate labels; and Chinese (`zh`), combining the intended Simplified and Traditional source varieties. The repository name `langid-32` records the initial project name, not the current scope.

Build a private, reproducible, multi-source candidate pool for all 34 configured language labels. Acquire every active approved source afresh in the current run, normalize and screen records, apply source/language quotas, assess the entire resulting candidate pool with the three JQL judges, globally prune the bottom 25% by the agreed consensus score, and produce complete audit reports.

**The JQL-pruned pool is the input to a separate approved selection stage.** The selection workflow is separate from acquisition/scoring and writes one Parquet file per language using the two-pool policy in [jql-language-selection.md](jql-language-selection.md). This remains a private encrypted preparation artifact, not a public release. Manual privacy review and source-rights checks remain mandatory before external publication.

## 2. Stage contract

### Stage 0 — configuration and preflight

- Read operational values from `config/langid32.toml`; do not duplicate numeric policy in workflow YAML or scripts.
- Validate the configuration, registered source IDs, language labels, source/language quotas, rights statuses, required secrets and all stage input/output contracts before acquisition starts.
- Pin acquisition runtime dependencies in `config/langid32.toml`: `datasets==3.3.2`, `huggingface_hub==0.26.5` and `pyarrow==19.0.1`. The production waiting-source job consumes those exact config outputs; CI installs the same versions and smoke-tests JSON-serializable Hugging Face iterable-stream cursor save/restore before the first production run.
- Pin the workflow code to one commit for every job. A run must not mix a workflow from `main` with scripts/config from a moving recovery branch.
- Fail before downloading if any required script, config file, adapter, dependency, secret or source adapter is missing.
- Produce a machine-readable preflight manifest with commit SHA, config hash, source/revision plan, expected inputs, outputs and policy version.
- Public-repository artifact boundary: no new plaintext text-bearing artifact may be uploaded. The staged workflows may upload text-bearing working data only inside `scripts/checkpoint.py` archives encrypted with AES-256-GCM using the separate `LANGID32_CHECKPOINT_KEY` secret. The secret must be high-entropy random material of at least 32 characters and is never committed, printed or uploaded. Ciphertext remains publicly downloadable; confidentiality depends on the secret. Metadata-only manifests, IDs, counts, quality flags and ratings may be uploaded in plaintext only when they contain no sentence text or identifying contributor data.
- After encrypted upload, every staged acquisition, candidate, JQL preparation, scoring and merge job removes its decrypted source/candidate/assessment workspace with an `if: always()` cleanup step. The waiting-source HF cache is workspace-local and removed; scoring model weights may remain in the job cache because they are not corpus text. A hard runner cancellation/timeout may interrupt a cleanup step; GitHub-hosted runner disposal is then the final cleanup boundary. Every sentence-bearing source output is newly acquired in this run and uploaded only inside an AES-256-GCM encrypted checkpoint.

### Stage 1 — acquisition

- Current Common Voice and waiting-source acquisitions are fresh for each clean run. Do not restore, reuse or silently top up from artifacts/checkpoints produced by earlier failed or partial pipeline runs.
- Common Voice 22 acquisition covers every project language with a corresponding locale directory in the HF conversion (33 of the 34 project labels); Croatian (`hr`) is absent upstream and is recorded as unavailable. Do not impose a project-language allowlist on Common Voice or any other source. Use a 20,000 eligible-unique-sentence first-pass ceiling per source/language. Fetch only HF `transcript/<locale>/validated_sentences.tsv` at the run-resolved immutable commit; preserve sentence ID, source locale, sentence origin, variant/domain and TSV hash/size. No audio, clip paths, client IDs, demographic metadata, Mozilla Data Collective or per-locale terms gate. Raw TSVs and candidate text exist in the workflow only inside the authenticated encrypted checkpoint.
- Gaois Irish legislation uses the same centrally configured 20,000-record source/language target as every other source. Emit Irish-side text only; retain the six-file/TMX/translation-unit provenance and the derivative publisher’s CC BY 4.0 attribution. No separate underlying-legislation review gate is added.
- UN Arabic-English Filtered reads the revision-pinned `train` stream with the ordinary 20,000-record cap for Arabic (`text_ar`) only. Never emit or score `text_en`; the current HF schema has no source-document IDs/URLs, so preserve the pinned repository revision and `source_row_index` without mislabelling that index as a document ID. Carry the United Nations publisher acknowledgement and required citation reference. Preserve derivative CC BY 4.0 attribution and the United Nations acknowledgement/citation required by the source editor; the earlier 50,000-row staging artifact is historical and is not reused.
- Leipzig News and Wikipedia, Tatoeba CC0, and DGT-TM 2021 are acquired directly from their upstream publishers during every clean run. Their acquisition jobs retain source URLs, release/retrieval metadata, file hashes, source manifests and selected records in encrypted same-run checkpoints. No historical Actions artifact is an acquisition input. A debugging rerun may restore only a successful encrypted checkpoint from the same workflow run; a clean run always reacquires.
- Preserve original source identity, immutable upstream revision/release, retrieval date, source URL, file hashes, adapter version, licence/terms, attribution and row/document provenance.
- For FineWeb2 remote Parquet reads, record the upstream LFS SHA-256 for each shard and retry transient HTTP 408/429/5xx and connection/time-out failures at the current row-group boundary with bounded exponential backoff (8 attempts, 5-second base, 120-second cap). Roll back an incomplete row-group transaction before replay; never double-count rows or privacy rejections. Stop retrying when the shared acquisition deadline is reached.
- Keep each original source × language quota independent. Do not alias different sources into one family quota unless the source register and config explicitly approve that exact relationship.
- English (`en`) is not a FineWeb2 subset and is not supplied by Common Voice 22. FineWeb is an active English source and uses the same central 20,000-record source/language target.
- Apply normalization, source quality checks, privacy screening and within-source deduplication before the **first-pass acquisition intake cap**: up to 20,000 eligible unique records per original source × language, as defined centrally in `config/langid32.toml`. No source-specific cap or exception may be hardcoded elsewhere.
- There are no source-specific quota exceptions. Every source/language cell uses the central configuration target of 20,000; preserve each source editor’s declared licence and attribution.
- Source-local normalization, validation and deduplication happen during acquisition; replenish from additional eligible material from that source/language as needed to meet its first-pass intake target, subject to actual source exhaustion and the six-hour batch ceiling. The candidate merge then removes cross-source global duplicates and cross-language collisions. No post-global-dedup replenishment stage has been specified or approved. Expected overlap between independent sources is minimal; measure and report actual global-deduplication losses by language and source, without inventing a second replenishment phase.
- The legacy 30% preferred / 50% hard source-share limits are disabled for final selection. After JQL pruning, Pool 1 allocates equally across source families and variants; Pool 2 is proportional to actual post-Pool-1 remaining candidate counts. Neither pool is applied during acquisition or candidate construction.
- Preserve each dataset editor’s declared licence and exact attribution requirements in source records and reports. Do not add independent upstream-rights reviews, speculative holds or source exclusions. Confirmed publisher restrictions (for example research-only or non-commercial-only terms incompatible with the project target) remain blocked and are not recurring review tasks.

### Stage 2 — candidate construction and global exclusions

- Consume only successful encrypted acquisition checkpoints produced by the fresh acquisition jobs in the same workflow run. Missing source checkpoints or required source outputs are fatal.
- Validate the exact expected files and schemas before processing. Missing or duplicate inputs are fatal; do not skip a source silently.
- Normalize text consistently (NFC and whitespace), enforce configured character/byte/script/quality rules, and apply privacy screening again at the candidate boundary.
- Deduplicate exact normalized text within each language across all sources.
- If the same normalized text occurs under more than one language label, exclude **every occurrence in every language**. Never use first-language-wins.
- Preserve stable source/document/group identity for split integrity and provenance. Keep private provenance separate from text-only candidate outputs.
- Source-exclusion URL/domain matching resolves document URLs (`source_document_url`/`document_url`) and archive URLs (`source_archive_url`/`archive_url`) as well as legacy URL fields. This supports MaCoCu/Greynir document takedowns and Gaois archive/domain exclusions when those rules are entered in the registry, after candidate normalization. The active legacy `source-dataset` exclusion for `greynir` is exact-name only; current Copper/Silver records use distinct `greynir_copper`/`greynir_silver` source IDs and have a regression test proving the Gold hold does not suppress them.
- Report input, accepted, rejected, duplicate, cross-language collision, privacy rejection/quarantine and quota counts by original source and language. Reports must never include matched personal text or personal metadata values.

### Stage 3 — JQL assessment and pruning

- Assess **every row** in the post-filter candidate pool. Sampling is forbidden. The staged workflow must pass `--all`; configuration also requires `assessment_sample_per_language=0` and `max_rows=0`. The assessment manifest must prove exact one-to-one coverage of candidate IDs. No sampling or row cap is permitted; the archived 34k experiment is not a current input.
- Score independently with Gemma, Mistral and Llama JQL heads. Preserve all three raw scores and model/repository immutable revisions.
- Use the Snowflake Arctic Embed M v2.0 embedder pinned by the configured commit SHA and the balanced JQL-Edu heads from `JQL-AI/JQL-Edu-Heads`. Resolve the head repository's `main` selector to a commit SHA before downloading any checkpoint; use that immutable SHA for every download and require all shards to report the same resolved SHA.
- Match the published inference recipe: CLS pooling, L2-normalized embeddings, 768→1000→1 regression heads, bfloat16 inference. Pin Python 3.11, PyTorch 2.6.0, Transformers 4.44.2 and Hugging Face Hub 0.26.5. Record exact runtime versions and checkpoint SHA-256 values in every shard manifest; reject drift at merge.
- The heads were not trained on `ar`, `ja`, `ko`, `zh`, `nb` or `nn`. Score these rows as agreed, but preserve an explicit out-of-training-domain flag and report their counts separately; do not present them as in-training-language ratings.
- Independently quantile-normalize each judge's scores over the **entire assessment corpus**, all languages and sources combined. Use average ranks for ties and map ranks through the standard-normal inverse CDF.
- For each record calculate:
  `consensus = mean(gemma_z, mistral_z, llama_z) - 0.5 × population_std(gemma_z, mistral_z, llama_z)`.
- Remove the bottom 25% **globally**, not 25% per language or source. Use a deterministic tie-break (consensus ascending, then stable record ID) to remove exactly the configured global count.
- Preserve raw and normalized judge scores, mean, disagreement, consensus, IDs, language and original source in the private assessment output.
- Report before-scoring, successfully-scored, retained and pruned counts by language and original source; include missing/duplicate/error counts and prove complete judge coverage.
- Boundary/quality annotations are diagnostics only unless separately approved. JQL is not a privacy, rights, language-correctness or factuality test.
- Respect the six-hour ceiling by splitting work into small, resumable batches. The existing agreed execution shape is eight deterministic shards, at most four scoring workers, with each scoring batch capped at 3,600 seconds. Measure throughput with a small initial batch when needed, then calculate batch size/count; do not attempt one monolithic run.

### Stage 4 — review hand-off

- Produce the complete private candidate/assessment artefacts and machine-readable manifests/reports, including per-language × original-source counts before and after every exclusion/pruning stage.
- After JQL pruning, run the separate approved two-pool selection action. It writes one Parquet per language and an encrypted corpus artifact plus a metadata-only manifest.
- Do not publish, push sentence text to Hugging Face, or release provenance externally. Manual privacy review remains a hard stop before external release.

## 3. Privacy and rights constraints

- Screen sentence text and provenance metadata at acquisition and candidate boundaries. Remove personal contributor/author/contact/speaker/user identifiers from metadata; do not expose their values in logs or reports.
- Reject high-confidence identifiers and quarantine ambiguous personal-name/source privacy-flag cases. Keep only non-identifying source/document references needed for audit.
- The user has accepted the current deterministic multilingual privacy-screening implementation for private pipeline use. Do not reopen its implementation acceptance or block private candidate/JQL processing on replacing it.
- The screen is **not exhaustive multilingual NER or proof of anonymization**. The user will manually review the actual resulting pool; that review is a hard stop before any external release. Do not publish or redistribute before that review and explicit approval.
- Preserve publisher-declared licence and attribution metadata. FineWeb and FineWeb2 are included under their dataset editors’ declarations. Do not impose a separate share-alike compatibility review gate.
- Do not infer a passage licence from a hosting page, dataset wrapper or compilation licence. Do not relabel mixed-rights content CC0.
- Common Voice scope is HF-hosted Common Voice 22 text only, CC0 dataset-level terms: no audio, speaker IDs or demographic data. Do not use Mozilla Data Collective data/repository. Common Voice 22 uses every HF locale available for the 34 project labels; Croatian (`hr`) is absent upstream and recorded explicitly as unavailable. No source-language allowlists are permitted; derive availability from actual source content and record unavailable cells explicitly.
- Failed or partial acquisition artifacts are never reusable. Successful encrypted source checkpoints may be reused only for debugging/downstream reruns within their original workflow run; clean runs always reacquire.

## 4. Execution and time limits

Operational values currently recorded in `config/langid32.toml`:

| Control | Required value |
|---|---:|
| Configured language labels | 34 |
| First-pass target (release) | 20,000 per original source × language |
| Debug profile | 200 per original source × language; selection 1,000 + 1,000 per language; same scripts and workflow as other profiles |
| Release profile | 20,000 per original source × language; selection 15,000 + 15,000 per language, centrally configured |
| Acquisition concurrent source tasks | 4 maximum |
| Acquisition job timeout | 300 minutes |
| Shared acquisition workflow budget | 330 minutes |
| Safety reserve | 30 minutes |
| Acquisition file batch | 1 file |
| JQL assessment | all candidate rows; no sampling |
| JQL assessment Parquet batch | 2,000 rows |
| JQL shard Parquet batch | 8,192 rows |
| JQL shards | 8 |
| JQL concurrent scoring shards | 4 maximum |
| JQL model inference batch | 8 rows |
| JQL inference precision | bfloat16 |
| JQL runtime | Python 3.11; PyTorch 2.6.0; Transformers 4.44.2; Hugging Face Hub 0.26.5 |
| JQL out-of-training labels | ar, ja, ko, zh, nb, nn (flagged, still scored) |
| JQL scoring batch ceiling | 3,600 seconds |
| JQL job timeout / work budget / upload reserve | 360 / 350 / 10 minutes |
| Global JQL pruning | bottom 25% |
| Final selection | separate approved action: test 10 + 10, debug 1,000 + 1,000, release 15,000 + 15,000 |

The shared acquisition budget plus reserve must remain within six hours. The JQL six-hour ceiling is also binding; do not reinterpret it as permission for a single six-hour uninterruptible job. Use small batches and resumable outputs.

## JQL shard publication and retry fencing

Each scored shard is published under an immutable attempt path:
`_published/shard-NN/<claim-token>/`. Its manifest records the logical shard
index and the same unique claim token used by the queue lease. The queue's
completed record retains that accepted token. A stale worker cannot complete a
reclaimed shard, and its attempt-specific files cannot overwrite the newer
attempt's files.

Before merge, the workflow compares every downloaded manifest with the queue's
accepted token. Artifacts from stale attempts are excluded from merge input;
duplicate accepted outputs, missing accepted outputs, unresolved queue entries,
or failed shards block merge. The merge reader traverses the immutable
directory layout and validates per-shard provenance and coverage.

The queue completion record is written after local immutable publication and
before the GitHub artifact upload action. Therefore an artifact-upload failure
is not treated as successful final output: the merge gate fails because the
accepted shard artifact is missing. This protects correctness, although upload
failure does not currently roll the completed queue entry back for automatic
reassignment; that requires a post-upload queue-finalization phase.

## 5. Implementation audit baseline and current status

The test profile retains all 34 labels and source rules with source/language acquisition targets of 10 and selection targets of 10 + 10 per language. The debug profile uses source/language targets of 200 and selection targets of 1,000 + 1,000. Release uses 20,000 per original source/language and selection targets of 15,000 + 15,000. These profiles share the same selection script and workflow; only centrally configured TOML values differ. The selection workflow uses the selected profile through LANGID32_CONFIG and is documented in [jql-language-selection.md](jql-language-selection.md).

The original audit baseline was `main` commit `1e6f8319b6cfd102c650c3b516cc4583d0d42730` on 2026-11-26. That baseline was not operational. The findings below record the corrections subsequently made on `main`; they do **not** claim a successful real-data end-to-end run.

| Contract item | Current implementation on main | Status |
|---|---|---|
| Central configuration and fail-closed policy validation | `config/langid32.toml`, `src/langid32/settings.py`; locks 34 language labels, source-local first-pass targets, all-row JQL, consensus/pruning, runtime versions, out-of-training flags and all three two-pool selection targets | Implemented; tests added |
| Preflight evidence | `scripts/emit_runtime_config.py`, `scripts/validate_pipeline_trigger.py`; machine-readable manifest records commit/config/source-register/contract/trigger hashes, fresh-source plan, expected inputs/outputs and policy | Implemented; workflow uploads the evidence before acquisition |
| Fresh acquisition checkpoints | Source-specific adapters acquire upstream data afresh, record provenance and hashes, and persist successful outputs only as encrypted same-run checkpoints | Fresh Leipzig, Tatoeba and DGT adapters are now integrated; end-to-end acquisition and artifact validation remain to be run |
| Fresh acquisition | Common Voice, waiting-source and Gaois adapters; immutable upstream revisions are resolved and recorded in source manifests; bounded batches, encrypted resumable checkpoints and retry handling | Implemented; no new full acquisition run yet |
| Privacy | `src/langid32/privacy.py`, invoked at acquisition and candidate boundaries; provenance sanitization and multilingual pattern screening | Accepted implementation; manual review of the resulting pool remains required |
| Candidate construction | `scripts/build_multisource_candidate.py`, `src/langid32/merge.py`; original-source identity, first-pass intake caps, global within-language deduplication, all-occurrence cross-language collision removal, provenance and count reports | Implemented; tests added; real full-pool output not yet produced |
| Separate final selection | `scripts/select_jql_consensus.py`; equal source-family/variant first pool, proportional post-first-pool second pool, uniform sampling without replacement and one Parquet per language | Implemented; deterministic unit tests and test-profile Action passed |
| Full-pool JQL assessment | `scripts/sample_jql_assessment.py --all`; records candidate input hash, assessment Parquet hash, row count and out-of-training-domain language flags | Implemented; no sampling path in the staged workflow |
| Deterministic JQL sharding | `scripts/split_jql_parquet.py`; streaming Parquet batches, SQLite global ID uniqueness, balanced eight-shard plan, per-shard hashes and manifest | Implemented; unit and synthetic integration coverage added |
| Three-judge scoring | `scripts/score_jql_parquet.py`; three balanced heads, bfloat16, pinned runtime, source pipeline SHA/run ID, immutable model revisions and checkpoint hashes in each shard manifest | Implemented; actual model inference on the full pool not yet verified |
| Global normalization, consensus and pruning | `scripts/merge_jql_ratings.py`; validates exact split manifest, all candidate IDs, all three judge ratings, source run/commit, model/runtime provenance, global quantile normalization, consensus and exact global bottom-25% pruning | Implemented; synthetic end-to-end JQL integration test added |
| JQL workflow integration and resumption | `.github/workflows/score-jql-assessment.yml`; automatic `workflow_run` after staged pipeline success, exact source-run SHA checkout, optional resume from previous scoring-run artifacts with provenance checks | Implemented; workflow syntax and repository CI passed in run `45798217209`; real downstream scoring run not yet exercised |
| Manual review hand-off | Text-bearing candidate/JQL and selected outputs are encrypted before Actions artifact upload; metadata-only manifest is separate | Implemented; test-profile encrypted artifacts uploaded; manual review remains required |
| Full real-data end-to-end proof | Staged acquisition → candidate → full-pool JQL scoring → merge/prune → encrypted hand-off | **Not yet verified**; do not describe the pipeline as production-verified until a complete run succeeds |

### Source adapter coverage audit

The staged workflow must acquire every source marked active for the current pipeline in `docs/source-register.md`; a TOML `source_rules` entry alone is not evidence that a source is wired into the workflow.

| Source scope | Code path observed on main | Current status |
|---|---|---|
| Leipzig News/Wikipedia, Tatoeba CC0 and DGT-TM 2021 | `stages/01-acquisition/targets/leipzig.py`, `tatoeba.py`, `dgt.py` and the matching fresh-acquisition jobs | Fresh upstream adapters integrated; full production extraction and quota reports still require a real run |
| Common Voice 22 text-only (all HF-available project locales; Croatian absent) | `stages/01-acquisition/targets/common-voice.py`, `scripts/download_common_voice_hf.py`, `scripts/curate_common_voice_hf.py` | Active; fresh HF acquisition |
| FineWeb2 (all 33 available non-English project-language subsets) plus the other audited waiting sources | `scripts/acquire_waiting_sources.py` via the waiting-source job and its explicit 33-entry FineWeb2 matrix; supported subset-to-label mapping is centralized in the adapter | Active candidate inputs under publisher-declared terms; preserve required attribution and provenance |
| Gaois Irish legislation, Irish side only | `scripts/acquire_gaois_irish_legislation.py`, `stages/01-acquisition/targets/gaois.py` | Active; 20,000-record target from central configuration |
| IGC2024 Filtered-1 | `scripts/acquire_waiting_sources.py --source icelandic` downloads the Filtered-1 archive and scans it into candidate records under source ID `igc` | Active; fresh acquisition in the waiting-source matrix |
| Greynir Copper and Silver | `src/langid32/greynir.py`, `scripts/acquire_waiting_sources.py --source greynir`, `stages/01-acquisition/targets/greynir.py`, waiting-source matrix | Pinned Git-LFS adapter integrated on main. The pinned commit's tree contains all ten Copper and one Silver paths; all 11 Git-LFS pointer OIDs and byte sizes are recorded in code, the checkout SHA is checked, and hydrated files are verified against those OIDs/sizes. Fetches Copper files sequentially as needed and the Silver file; excludes Gold dev/test and extra heading/short partitions. Extracts terminal text, groups by original article URL, and preserves article URL, corpus/local IDs, exact source-file path/SHA-256, upstream revision and Miðeind attribution. Synthetic parser/metadata tests pass in [CI run 45825016266](https://github.com/SylvainSouche/langid-32/actions/runs/45825016266) (146 tests). Real LFS hydration was independently audited in [run 45824989900](https://github.com/SylvainSouche/langid-32/actions/runs/45824989900); the acquisition adapter's own parsing and quota/source-exhaustion checks remain first-full-run gates. |
| MaCoCu-hr 2.0, MaCoCu-mt 2.0, MaCoCu-sl 2.0 | `src/langid32/macocu.py`, `scripts/acquire_waiting_sources.py --source macocu`, `stages/01-acquisition/targets/macocu.py`, waiting-source matrix | Streaming XML-in-ZIP adapter integrated on main. Verifies catalogue MD5 and the audited full-archive SHA-256 for each locale; retains document URL/ID, paragraph ID, quality, raw `lm_score`, sensitive flag, language and heading metadata. Filters flagged sensitive paragraphs, explicit headings and missing/non-target language before the 20,000-record source/language quota. Audit confirms `id`, `quality`, `sensitive` and `lm_score` on every paragraph; `lang` and `heading` are optional. Missing language is treated as unknown and dropped; missing heading is treated as unflagged. No additional quality or fluency-score threshold is invented. Synthetic tests pass in CI run [45825016266](https://github.com/SylvainSouche/langid-32/actions/runs/45825016266), commit `b96ac791a3c9f0b97ea376679313af797f40189d` (146 tests). Real-archive extraction and quota/source-exhaustion behavior remain unverified. |
| ParlaMint 4.0 (IS/SI/TR) | `src/langid32/parlamint.py`, `scripts/acquire_waiting_sources.py --source parlamint`, `stages/01-acquisition/targets/parlamint.py`, waiting-source matrix | TEI adapter integrated on main; groups both segment-bearing utterances and fallback utterance records by session, preserves session ID/date, utterance/segment IDs and ParlaMint/CLARIN.SI attribution. The full archive audit lists 928 Icelandic, 1,572 Slovenian and 1,335 Turkish session files; every filename matches the date extraction pattern, including the optional numeric session suffix. Retains only the non-identifying role whitelist (`chair`, `regular`, `guest`) from TEI `ana`; excludes speaker `who` references and person metadata. Synthetic tests pass in CI run [45825016266](https://github.com/SylvainSouche/langid-32/actions/runs/45825016266), commit `b96ac791a3c9f0b97ea376679313af797f40189d` (146 tests). Real-archive integration and source exhaustion remain unverified. |

No composite v5 candidate artifact is consumed. FineWeb and FineWeb2 are fresh active source acquisitions.

All three approved source families now have extraction adapters, acquisition branches, target scripts and waiting-source matrix entries on main. The generic candidate builder discovers their `candidates.jsonl` outputs and retains the adapter provenance. CI verifies the code and synthetic fixtures, but none of the three new adapters has yet been run against its full production archive; actual source extraction, quota completion/exhaustion and stage-02 provenance reconciliation remain launch gates. The source-language groups are approved; this is an implementation/real-data verification gate, not an open scope question. Soranoha remains outside the approved scope and must not be added by inference.

### Resolved findings from run #178

1. The mixed branch checkout was removed: the staged jobs use the workflow run's single commit; the downstream JQL workflow resolves and checks out the exact source pipeline run SHA.
2. `scripts/emit_runtime_config.py` and the fresh-source preflight path are now present on `main`.
3. Run #178 (ID `45780510056`) remains a failed partial acquisition attempt: candidate and JQL were skipped, and Croatian FineWeb2 received HTTP 429. Its artifacts are not inputs to a clean run.
4. The downstream JQL workflow now performs sharding, three-head scoring, merge, normalization, consensus and global pruning; it no longer stops after building the assessment Parquet.
5. Manual JQL resume is bound to the original successful staged run ID and commit. Shard manifests reject ratings from a different run, commit, shard hash, model revision, checkpoint hash or runtime.
6. Stale 34k-sample documentation is marked historical; README, corpus policy and the two-pool selection contract describe the full-pool JQL stage followed by private per-language selection.
7. The recovery branch was not merged wholesale. It diverged from `main` by 450 commits ahead and 6 behind; required implementation was reconciled into `main` in reviewed changes.

### Remaining verification gates

- Pre-launch code gate: latest main-branch CI must pass workflow lint, script compilation, Make dependency validation and the complete test suite. This is a code/synthetic-fixture gate, not a claim that production archives have already been extracted.
- Fresh-acquisition gate: Leipzig, Tatoeba and DGT now have dedicated upstream download adapters; every successful source job persists an encrypted same-run checkpoint. The first full run must verify real archive extraction, quotas and provenance.
- Secret gate: GitHub Actions must provide `LANGID32_CHECKPOINT_KEY`; the connector cannot read secret presence/value. The config job checks it before acquisition, so a missing/invalid key stops the run before source downloads.
- First-full-run data gate: the first clean full run is the real-archive integration test; no separate partial acquisition is required. MaCoCu HR/MT/SL, ParlaMint IS/SI/TR and pinned Greynir Copper/Silver must verify their exact hashes, parse records, and report either quota reached or genuine source exhaustion for every source/language cell. Candidate construction is gated on successful completion of all fresh acquisition jobs. Greynir Gold dev/test and extra heading/short partitions remain excluded.
- Run acceptance: the full run must complete all in-scope acquisitions, candidate construction, every JQL shard, exact merge/pruning and encrypted artifact upload, with reconciled per-language × original-source counts. The user then manually reviews privacy and source-rights outputs. No final per-language selection or publication follows automatically.
- The user then manually reviews privacy and source-rights outputs. No final per-language selection or publication follows automatically.

## 6. Mandatory change-control protocol

Before **every** code, workflow, configuration or contract modification:

1. Read the current contract, config, source register and every affected caller/callee.
2. Record the current base commit and relevant file hashes.
3. Map the proposed change to the contract clauses it affects. Run the pre-change contract checks and record existing failures.
4. If the requested change alters a decision, stop treating it as an implementation detail: write the proposed new rule into this contract (and the relevant config/source register), explain the old and new behavior, then validate the change against the new contract. Do not silently change the contract.

After **every** modification:

1. Fetch the committed file(s) back from GitHub and verify their exact content and commit SHA.
2. Re-run the affected unit tests, static checks and contract checks. Check all downstream callers, workflow paths, artifact names and schemas—not just the edited file.
3. Re-check every contract clause affected by the change and explicitly state pass/fail/not-yet-verified with evidence.
4. Do not merge or trigger a full pipeline while any blocking contract check fails.
5. Never describe a stage as implemented, verified, integrated or complete based only on its existence, documentation, a successful compile, or a skipped downstream job. Integration is verified only by a successful end-to-end run with complete expected outputs and coverage.

Required preflight/integration assertions include: every job uses the same commit SHA; every referenced file exists at that SHA; all required fresh source acquisitions and manifests validate; successful checkpoints are same-run only; no failed/partial artifacts are restored; every source/language cell is independently quota-limited after privacy/quality filters; candidate IDs are unique and cross-language collisions are fully removed; privacy metadata is sanitized; JQL assessment IDs equal candidate IDs exactly; every ID has all three judge scores; normalized distributions use the full combined assessment pool; consensus matches the formula above; exactly floor(25% × N) rows are pruned globally with deterministic ties; counts reconcile by language and original source; no final per-language selection or publication occurs.

## 7. How to invoke the workflow without asking the user to click Run

`langid32 dataset build` writes this trigger and pushes it ([guide](../../routes.md)).

The staged workflow `.github/workflows/langid32-pipeline.yml` currently has **one trigger only**: a guarded `push` on `main`, restricted to changes to **`pipeline-trigger.json` only**. It has no `workflow_dispatch` trigger. Ordinary code, documentation and config commits do not launch acquisition.

**Assistant-controlled push route (preferred once every gate passes):**

1. Re-fetch and verify the current contract, config, source register, all affected code and the latest passing CI checks.
2. Select `config_path` as either `config/langid32.toml` (release) or `config/langid32-debug.toml` (200-record debug profile). Calculate `config_sha256` over that selected file, plus the exact SHA-256 values of `docs/source-register.md` and `docs/pipeline-contract.md`.
3. Update `pipeline-trigger.json` on `main` with:
   - `run_mode: "clean_full_pipeline"`
   - `config_path` set to one of the two allowlisted config files
   - a fresh 12–80 character nonce
   - those three exact hashes
   - `artifact_reuse: false`
   - `final_selection: "deferred"`
   - `privacy_review_required: true`
4. Commit that meaningful operational command to `main`. The resulting push to the single configured path triggers the staged workflow automatically.
5. The first config job resolves the allowlisted profile through `scripts/resolve_pipeline_config.py`, then runs `scripts/validate_pipeline_trigger.py`; it verifies the branch is `main`, the complete push-event commit list contains exactly one changed path (`pipeline-trigger.json`) and is not truncated, the selected config and other hashes match the current sources of truth, no prior failed/partial acquisition artifact reuse is requested, and the acquisition/JQL workflow does not perform final selection; that remains a separate downstream workflow using the same profile configuration. Every downstream job receives that same selected config path. It writes a validation record and uploads it with the preflight manifest.
6. Retrieve the new run ID and inspect every job, step, log and artifact. A successful push or trigger is not a successful pipeline.

The checked-in `pipeline-trigger.json` contains an old clean-run command whose source hashes are stale; it is **not a valid launch command** and must not be treated as armed. Do not replace it with a fresh command until all pre-launch gates in §5 pass. The first-full-run data gate and run-acceptance checks in §5 are verified by the triggered run itself; they are not pre-launch blockers. The trigger file is a command, not a no-op edit; never change it merely to test whether GitHub Actions starts.

**Downstream JQL scoring and resume:**

- On successful completion of the staged pipeline, `.github/workflows/score-jql-assessment.yml` starts automatically through its `workflow_run` trigger.
- It retrieves the source run metadata, verifies the workflow name, success conclusion and `main` branch, then checks out the exact source run commit SHA.
- If a scoring job exceeds its work budget, its completed ratings and manifest are uploaded. A manual resume dispatch supplies the original successful `source_run_id` and optional `resume_ratings_run_id`; it checks out the original source commit and restores only that previous scoring run's shard artifact. The scorer/merge reject mismatched source run IDs, source SHAs, shard hashes, model revisions, checkpoint hashes or runtime versions.
- The GitHub connector available in this session has repository read/write operations but no workflow-dispatch operation. The guarded `pipeline-trigger.json` commit is therefore the supported assistant-controlled launch route; do not claim a dispatch occurred when only a file was committed.

**Current gate:** no full run has been launched from the new contract-compliant implementation. The trigger remains disabled until CI and the remaining preflight/integration checks pass.
