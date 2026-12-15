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

Each language gets 40,000 sentences, drawn in two pools of 20,000:
- the first sampled with equal allocation across source families and their categories/variants;
- the second sampled proportionally to the candidates remaining after the first pool.

Both pools are sampled uniformly at random without replacement. Selection does not rank or filter
records by JQL score. The workflow fails rather than silently padding a language that cannot meet
its target.

The 40,000 are then published as two sets:
- **Main set**, 30,000 per language before privacy treatment: 15,000 + 15,000 allocated by the
  same two-pool rules, as if only they had been drawn. Main rows are a uniform random sample of
  each source group's selection.
- **Extra set**, the other 10,000 per language. It shares no sentence with the main set and can
  be used at will: as a second test set, or for training or fine-tuning.

Privacy treatment then removes whole rows from both sets (about 14%), so a language has about
26,000 main and 8,600 extra sentences. The column `release_set` (`main` or `extra`) marks each
row; `selection_pool` gives its pool (`first_balanced`, `second_proportional` or `extra`).

Releases before 2026-12-14 had a single set of 30,000 per language, plus 15,000 training-only
sentences for eight languages (`selection_pool` = `third_train_extra`). They remain available
through the repository's commit history.

## Language definitions

`hr` is standard Croatian, not the Bosnian/Croatian/Serbian continuum. Acquisition drops
Croatian-labelled pages that are clearly not Croatian: Serbian (`.rs`) web pages in
FineWeb-2, and non-Croatian outlets plus reader comments and forums in Leipzig News.
`nb` and `nn` are Norwegian Bokmål and Nynorsk. Acquisition drops a
Bokmål- or Nynorsk-labelled sentence when GlotLID v4, OpenLID-v3 and SLIDE all read it as the
other written standard.

## Cleaning

Since the release that follows 2026-12-14, every candidate sentence goes through the checks
below before selection. Each check removes the whole row; none edits a sentence, except the
encoding repair. The manifest counts the rows each check removed, by language and by source.

- **Encoding.** Some sources hold UTF-8 text that was decoded a second time as Windows-1252 or
  Latin-1, so that `astronómia` reads `astronÃ³mia` and a quotation mark reads `â€œ`. When a
  sentence shows that pattern and reversing it gives clean text, the sentence is kept in its
  repaired form. When the damage cannot be reversed, the row is dropped: the Unicode
  replacement character, or `½`, `¼` or `¾` between two letters (a French `œ` lost in an older
  encoding, as in `s½ur`).
- **One-word rows.** In every language except Chinese and Japanese, a row with no space is a
  term, a heading or a code, not a sentence, and is dropped.
- **Minimum lengths for Chinese, Japanese and Korean.** Minimum lengths are set in characters
  for alphabetic scripts, where a word is about five or six characters. For minimums only, a
  Chinese or Japanese character counts as three characters and a Korean syllable as two, so
  short but complete sentences in these languages are no longer dropped. Maximum lengths still
  count real characters.
- **Mixed-language rows.** A sentence of at least ten words is cut at its sentence breaks,
  dashes and halfway point. If GlotLID v4 and OpenLID-v3 both read one of the parts as the
  same other language, each with probability at least 0.9, the row is dropped: it starts in
  one language and goes on in another. Pairs that the two tools cannot tell apart reliably
  are not checked against each other: nb, nn, da and sv; cs and sk; hr and sl; es, ca and pt;
  bg and ru. Chinese and Japanese are not checked.
- **Privacy.** Added to the rules in [privacy post-treatment](https://github.com/SylvainSouche/langid-32/blob/main/docs/privacy-post-treatment.md):
  - email addresses written with spaces around `@` (`name @ domain.net`) or spelled out
    (`[at]`, `arobase`, `chez`, `ät`, `kropka`, `pikk` and the matching words for "dot");
  - self-introductions followed by a name (`Je m'appelle …`, `My name is …`, `我叫…`,
    `私の名前は…` and their equivalents in the 34 languages);
  - `@` followed by a handle, with or without a space.

## Data layout

The latest selected corpus is stored in the standard Hugging Face `data/` directory, the extra
set beside it:
- `data/<language>.parquet` — main-set records for one language;
- `extra/<language>.parquet` — extra-set records for one language;
- `data/selection-manifest.json` — counts, allocations (whole selection and main set), provenance
  and hashes;
- `data/post-treatment-manifest.json` — rows removed by the privacy treatment.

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

## References

This dataset is a selection from existing corpora, made with existing tools; it introduces no new collection or method. The works below are those its content comes from or that decided what it contains. Source licence notices are in [ATTRIBUTION.md](ATTRIBUTION.md).

**Sources**
- **Leipzig Corpora Collection** (Wikipedia and news sentences): D. Goldhahn, T. Eckart, U. Quasthoff. *Building Large Monolingual Dictionaries at the Leipzig Corpora Collection: From 100 to 200 Languages*. LREC 2012. [L12-1154](https://aclanthology.org/L12-1154/)
- **FineWeb-2** (web sentences and the whole out-of-scope set): G. Penedo et al. *FineWeb2: One Pipeline to Scale Them All -- Adapting Pre-Training Data Processing to Every Language*. 2025. [arXiv:2506.20920](https://arxiv.org/abs/2506.20920)
- **Common Voice** (transcribed sentences): R. Ardila et al. *Common Voice: A Massively-Multilingual Speech Corpus*. LREC 2020. [2020.lrec-1.520](https://aclanthology.org/2020.lrec-1.520/)
- **DGT-TM** (EU legal translation memory): R. Steinberger et al. *DGT-TM: A freely available Translation Memory in 22 languages*. LREC 2012. [L12-1481](https://aclanthology.org/L12-1481/)
- **MaCoCu** (Slovene and Maltese web text): M. Bañón et al. *MaCoCu: Massive collection and curation of monolingual and bilingual data: focus on under-resourced languages*. EAMT 2022. [2022.eamt-1.41](https://aclanthology.org/2022.eamt-1.41/)
- **ParlaMint** (Slovene, Turkish and Icelandic parliamentary debates): T. Erjavec et al. *The ParlaMint corpora of parliamentary proceedings*. Language Resources and Evaluation 57(1): 415–448, 2023. [doi:10.1007/s10579-021-09574-0](https://doi.org/10.1007/s10579-021-09574-0)
- **Icelandic Gigaword Corpus** (IGC): S. Steingrímsson, S. Helgadóttir, E. Rögnvaldsson, S. Barkarson, J. Guðnason. *Risamálheild: A Very Large Icelandic Text Corpus*. LREC 2018. [L18-1690](https://aclanthology.org/L18-1690/); and Daðason & Steingrímsson, *Optimized for AI: Curating the Icelandic Gigaword Corpus for Stable LLM Training*, CMLC-12, 2026, [doi:10.63317/3uatbht8mdrf](https://doi.org/10.63317/3uatbht8mdrf)
- **United Nations Parallel Corpus** (Arabic): M. Ziemski, M. Junczys-Dowmunt, B. Pouliquen. *The United Nations Parallel Corpus v1.0*. LREC 2016. [L16-1561](https://aclanthology.org/L16-1561/)
- **Målfrid** (Norwegian public-sector text, National Library of Norway) and **Tatoeba** (CC0 sentences) have no reference paper: [Språkbanken](https://www.nb.no/sprakbanken/ressurskatalog/), [tatoeba.org](https://tatoeba.org/).

**Tools that shaped the selection**
- **JQL** (the quality scores in every file, used to prune the candidate pool): M. Ali et al. *Judging Quality Across Languages: A Multilingual Approach to Pretraining Data Filtering with Language Models*. 2025. [arXiv:2505.22232](https://arxiv.org/abs/2505.22232)
- **GlotLID** (sentence-level screening of the out-of-scope set, `glotlid_probability`; Bokmål/Nynorsk check): A. H. Kargaran, A. Imani, F. Yvon, H. Schuetze. *GlotLID: Language Identification for Low-Resource Languages*. Findings of EMNLP 2023. [2023.findings-emnlp.410](https://aclanthology.org/2023.findings-emnlp.410/)
- **OpenLID-v3** (Bokmål/Nynorsk check): M. Fedorova et al. *OpenLID-v3: Improving the Precision of Closely Related Language Identification – An Experience Report*. VarDial 2026. [2026.vardial-1.23](https://aclanthology.org/2026.vardial-1.23/)
- **SLIDE** (Bokmål/Nynorsk check): M. Fedorova et al. *Multi-label Scandinavian Language Identification (SLIDE)*. 2025. [arXiv:2502.06692](https://arxiv.org/abs/2502.06692)

## Project

Implementation, policy and source registers: [SylvainSouche/langid-32](https://github.com/SylvainSouche/langid-32).
