> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../../../README.md).

# Common Voice 22.0 (HF conversion)

**Text unit:** Validated prompted sentences  
**Primary source:** https://huggingface.co/datasets/fsicoli/common_voice_22_0

## Creator and origin

Mozilla Foundation and Common Voice contributors; fsicoli Hugging Face conversion.

## Access methods

Hugging Face Hub/direct HTTPS; transcript/<locale>/validated_sentences.tsv; downloader pins revision and hashes files; TSV only, no audio.

## File types and structure

UTF-8 TSV fields: `sentence_id`, `sentence`, `variant`, `sentence_domain`, `source`, `is_used`, `clips_count`; project adds `source_locale`. The [official Common Voice Scripted Speech schema](https://github.com/common-voice/cv-dataset/blob/main/datasets/scripted-speech/README.md) distinguishes `validated_sentences.tsv` from clip TSVs: the former contains sentence-level fields only, while clip TSVs carry `client_id`, audio `path`, and optional age/gender/accent. The downloader fetches only `validated_sentences.tsv`, so those contributor/audio fields are not retrieved.

## Distribution conditions and rights

HF card declares CC0-1.0 for this conversion. Do not conflate with other releases or Mozilla Data Collective agreements. No audio, speaker IDs or demographics.

## Content and language coverage

Crowd-contributed read prompts/transcripts. The downloader knows a wider locale map, but the current approved acquisition is restricted by config to fi, el, mt, sl and is. Croatian is not in the Common Voice 22 target set; zh-CN/zh-TW are outside this run.

## Verified upstream availability (independent of project acquisition)

The pinned Hugging Face conversion includes `release_stats.py`, with provider-reported per-locale `validatedSentences` counts. The following have been transcribed and mapped to project language labels so far:

| Language | Locale | Validated sentences |
|---|---|---:|
| bg | bg | 39,572 |
| hr | — | — |
| cs | cs | 451,100 |
| da | da | 20,779 |
| nl | nl | 259,729 |
| en | en | 1,680,014 |
| et | et | 10,910 |
| fi | fi | 5,848 |
| fr | fr | 1,648,822 |
| de | de | 2,057,917 |
| el | el | 6,856 |
| hu | hu | 326,221 |
| ga | ga-IE | 1,675 |
| it | it | 924,883 |
| lv | lv | 34,333 |
| lt | lt | 129,304 |
| mt | mt | 5,273 |
| pl | pl | 229,899 |
| pt | pt | 43,526 |
| ro | ro | 13,753 |
| sk | sk | 17,876 |
| sl | sl | 4,206 |
| es | es | 1,081,921 |
| sv | sv-SE | 26,202 |
| nb | nb-NO | 4,372 |
| nn | nn-NO | 5,318 |
| ru | ru | 47,819 |
| ja | ja | 37,288 |
| zh | zh-CN + zh-TW | 78,686 |
| ko | ko | 7,322 |
| ar | ar | 59,434 |
| tr | tr | 410,398 |
| ca | ca | 1,302,361 |
| is | is | 4,993 |

The `zh` value is the raw sum of the `zh-CN` and `zh-TW` locale counts; cross-locale duplicates have not yet been removed. These are sentence counts, not audio-clip counts or project-selected records. The complete per-locale table is not yet transcribed; all other target-language cells remain unmeasured, not zero. Source file at pinned revision: https://huggingface.co/datasets/fsicoli/common_voice_22_0/blob/0ca7c0e9cf2c25897c13aa73c54003d8d6d1cf28/release_stats.py

## Historical staged snapshot from an earlier run (not reused)

The following records describe an earlier 9,000/language-cap acquisition. They are retained only as historical audit context. The current pipeline trigger has `artifact_reuse=false`; these rows and their artifacts are not inputs to the next fresh run.

## Current approved run contract

- Exact source: `fsicoli/common_voice_22_0`, fetched directly from Hugging Face.
- Current target languages: `fi`, `el`, `mt`, `sl`, `is`.
- Target: up to 20,000 eligible unique sentences per exact source/language; the quota is a ceiling, not a promise. The provider's published validated-sentence counts for these locales are all below 20,000.
- Fetch only `transcript/<locale>/validated_sentences.tsv` at a commit resolved from the repository's current `main`; record resolved commit, ETag, byte count and SHA-256.
- No audio, clips, speaker IDs, demographic metadata, Mozilla Data Collective, or per-locale terms-acceptance gate.
- Apply validated/use status when present, language-specific script ratio, text-quality and privacy filters, within-language deduplication, and cross-language collision removal before the quota is counted.
- The curation checkpoint policy digest includes the downloader, target script, curator, privacy module and config; a fresh workflow workspace prevents reuse of previous run checkpoints.

| Language | Current staged records |
|---|---:|
| bg | 9,000 |
| cs | 9,000 |
| da | 9,000 |
| nl | 9,000 |
| en | 9,000 |
| et | 9,000 |
| fi | 5,798 |
| fr | 9,000 |
| de | 9,000 |
| el | 6,625 |
| hu | 9,000 |
| ga | 1,450 |
| it | 9,000 |
| lv | 9,000 |
| lt | 9,000 |
| mt | 5,222 |
| pl | 9,000 |
| pt | 9,000 |
| ro | 9,000 |
| sk | 9,000 |
| sl | 4,061 |
| es | 9,000 |
| sv | 9,000 |
| nb | 3,768 |
| nn | 5,179 |
| ru | 9,000 |
| ja | 9,000 |
| zh | 9,000 |
| ko | 6,258 |
| ar | 9,000 |
| tr | 9,000 |
| ca | 9,000 |
| is | 4,991 |

**Current staged total:** 259,352 records.

> These counts describe our staged sample, not upstream capacity. They may reflect our own caps, partial downloads, filtering or selected snapshots. Counts across sources are not necessarily unique. Granularity varies by source.

## Remaining checks

- Reconcile provider `validatedSentences` counts with actual sentence TSVs at the same immutable revision.
- Keep provider counts, downloaded rows, project-filtered candidates and globally deduplicated sentences separate.
- Reconfirm the CC0 declaration applies to this text-only conversion and retain its revision/hash.
