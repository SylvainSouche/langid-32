---
pretty_name: langid-32 multilingual language-identification corpus
task_categories:
  - text-classification
language:
  - ar
  - bg
  - ca
  - cs
  - da
  - de
  - el
  - en
  - es
  - et
  - fi
  - fr
  - ga
  - hr
  - hu
  - is
  - it
  - ja
  - ko
  - lt
  - lv
  - mt
  - nb
  - nl
  - nn
  - pl
  - pt
  - ro
  - ru
  - sk
  - sl
  - sv
  - tr
  - zh
tags:
  - language-identification
  - multilingual
  - text-classification
  - corpus
---

# langid-32

**Multilingual language-identification corpus covering 34 language labels.**

This dataset repository is the public deposit for versioned project outputs. A release contains one Parquet file per language and a machine-readable selection manifest.

## Selection

The release target is 30,000 sentences per language (up to 1,020,000 total):
- 15,000 sampled with equal allocation across source families and their categories/variants;
- 15,000 sampled proportionally to the actual candidate population remaining after the first pool.

Both pools are sampled uniformly at random without replacement. Selection does not rank or filter records by JQL score. The workflow fails rather than silently padding a language that cannot meet its configured target.

Since 2026-12-08, eight languages have a third pool of 15,000 extra sentences for training only: `nb`, `nn`, `da`, `sv`, `hr`, `sl`, `zh` and `bg`. They are drawn uniformly at random from candidates unused by the two pools (column `selection_pool` = `third_train_extra`). The project's training pipeline keeps them only when their document falls in the training split, so validation and test sentences are the same as before.

## Language definitions

`hr` is standard Croatian, not the Bosnian/Croatian/Serbian continuum. Acquisition drops
Croatian-labelled pages that are clearly not Croatian: Serbian (`.rs`) web pages in
FineWeb-2, and non-Croatian outlets plus reader comments and forums in Leipzig News.
`nb` and `nn` are Norwegian Bokmål and Nynorsk. Acquisition drops a
Bokmål- or Nynorsk-labelled sentence when GlotLID v4, OpenLID-v3 and SLIDE all read it as the
other written standard.

## Data layout

The latest selected corpus is stored in the standard Hugging Face `data/` directory:
- `data/<language>.parquet` — selected records for one language;
- `data/selection-manifest.json` — counts, allocations, provenance and hashes.

Out-of-scope sentences (label `other`) are in `out_of_scope/`:
- `out_of_scope/<code>.parquet` — one file per language, for example `bos_Latn.parquet`;
- `out_of_scope/out-of-scope-manifest.json` — targets, row counts, held-out languages, masks, shortfalls, hashes and source revisions.

Each publication is a separate Hub commit; the manifest records the source scoring run and selection run. Earlier versions remain available through the repository's commit history.

## Out-of-scope set

Sentences in 242 languages outside the 34, so that a model learns to answer `other` rather than force a wrong in-scope label. 505,061 sentences (revision of 2026-12-08).

- **Source.** FineWeb-2 (ODC-BY 1.0), at a pinned revision recorded in the manifest. Documents are split into sentences of 20–300 characters, at most three per document, then screened for privacy, de-duplicated and kept only if GlotLID v4 identifies the sentence itself as the page's language (probability at least 0.5). This drops English and other in-scope sentences embedded in those pages.
- **Neighbours and distant languages.**
  - **Neighbours (73 languages, 346,765 sentences)** are close to an in-scope language and get 4,000 sentences each. The hardest get more: Bosnian and Latin-script Serbian 15,000 each against `hr`, Cyrillic Serbian and Macedonian 10,000, Cantonese 10,000, 8,000 each for Asturian and Wu (against `es` and `zh`), Faroese, Kashubian, Upper Sorbian, Northern Sami, Võro, Azerbaijani, Crimean Tatar and Turkmen.
  - **Distant languages (169, 158,296 sentences)** get 1,000 each.
  - The `near` field of the manifest names the in-scope languages each one is most often confused with.
- **Held-out languages.** Ten distant languages never reach training or validation: `chv_Cyrl`, `ibo_Latn`, `lao_Laoo`, `mar_Deva`, `npi_Deva`, `plt_Latn`, `sun_Latn`, `tsn_Latn`, `war_Latn` and `xho_Latn` (column `held_out`). They measure whether `other` generalises to unseen languages. Every neighbour is trained: a neighbour that would count as a false positive for an in-scope language has to be seen in training.
- **Masks.** Where writing cannot reliably tell two varieties apart, the in-scope label is left untrained and unscored rather than taught a wrong "no". The column `mask` lists it: Scots, Romanised Hindi and Romanised Urdu are masked for `en`.
- **Cantonese and Wu.** Both are `other`, not masked against `zh`. To keep standard written Chinese filed under these languages out, a sentence is kept only if it contains characters of written Cantonese (嘅咗喺冇佢啲嘢噉嚟乜哋嗰咩嘞噃) or of written Wu (侬覅搿咾嘸) that standard Chinese does not use. Wu therefore has 1,683 sentences, not its target of 8,000.
- **Shortfalls.** Some languages have fewer sentences in FineWeb-2 than their target. The manifest lists each one under `short_of_target`, for example Votic 13 of 4,000 and Livonian 455 of 4,000. Awadhi, Southern Uzbek and Ayacucho Quechua have none.
- **Splits.** Files carry no split column. The project's pipeline assigns training, validation and test by a seeded hash of `group_id` (the source document), 80 / 10 / 10, so sentences from one document never straddle splits.
- **Columns.**
  - `sentence`, `id`;
  - `lang` (always `other`) and `oos_language` (the language code);
  - `group_id`, `source` (the FineWeb-2 provenance);
  - `held_out`, `mask`;
  - `glotlid_probability`.

## Sources, rights and attribution

This is a mixed-source compilation. **No blanket licence is asserted for the combined corpus.** Source-specific terms, notices and record-level provenance remain applicable. See [ATTRIBUTION.md](ATTRIBUTION.md) and [CITATION.cff](CITATION.cff).

The project owner has directed that this deposit be publicly accessible. Public availability is not a blanket licence or a representation that every underlying work has been independently rights-cleared. Source-specific terms, notices and restrictions continue to apply. No blanket licence is granted for the combined corpus; consult the release manifests and [ATTRIBUTION.md](ATTRIBUTION.md) before any reuse or redistribution.

## Project

Implementation, policy and source registers: [SylvainSouche/langid-32](https://github.com/SylvainSouche/langid-32).
