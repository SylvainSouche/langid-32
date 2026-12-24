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

**Multilingual language-identification corpus covering 34 language labels.**

This dataset repository is the public deposit for versioned project outputs. A release contains one Parquet file per language and a machine-readable selection manifest.

## Choices and limits

langid-32 is a personal project. This dataset is an output of its process, balanced between sources
and traceable to them. It is not a corpus checked by hand.
Sentences can change from one release to the next: see
[what changes](https://github.com/SylvainSouche/langid-32/blob/main/docs/reproducibility.md).

**Choices**
- The 34 languages are a closed set. Sentences in other languages are included, under the label
  `other`, so that a model learns to reject them.
- Each language draws on several sources and kinds of text (web, news, encyclopedia, read speech,
  law, parliament), so that no single one defines it. The mix differs between languages: see
  [the tables](#what-is-in-the-data).
- For the 34 languages, existing language identifiers only remove sentences. They never give a
  sentence its label, which comes from the source. For `other`, a sentence is kept only if GlotLID
  confirms the language of its web page.

**Limits**
- No crowdsourcing and no large-scale human annotation. Labels are those of the sources, after
  automatic filtering, and some are wrong.
- The identifiers used as filters may have learned from the same public texts, and may share blind
  spots. The number of wrong labels they miss has not been measured yet. Close pairs, such as Czech
  and Slovak, are left out of the mixed-language check.
- Quality scores come from language models, which may share systematic errors too.
- Licences are those the publishers state. They are not checked again sentence by sentence.

**How the models are judged.** The targets are fixed in advance and are not changed to suit a
result: detection in single-language text, mixed text, rejection of other languages, and false
positives for each language. They are in the
[evaluation policy](https://github.com/SylvainSouche/langid-32/blob/main/docs/evaluation-policy.md).

## What is in the data

{{kind_table}}

Shares in each language, by kind of text. The files behind these tables are in
`data/release-manifest.json`, with the counts for each source.

{{language_table}}

{{shortfall}}

## Selection

Each language gets {{per_language}} sentences, drawn in two pools of {{first_pool}} and {{second_pool}}:
- the first sampled with equal allocation across source families and their categories/variants;
- the second sampled proportionally to the candidates remaining after the first pool.

Both pools are sampled uniformly at random without replacement. Selection does not rank or filter
records by JQL score. The workflow fails rather than silently padding a language that cannot meet
its target.

The {{per_language}} are then published as two sets:
- **Main set**, {{main_per_language}} per language before privacy treatment: {{main_first}} + {{main_second}} allocated by the
  same two-pool rules, as if only they had been drawn. Main rows are a uniform random sample of
  each source group's selection.
- **Extra set**, the other {{extra_per_language}} per language. It shares no sentence with the main set and can
  be used at will: as a second test set, or for training or fine-tuning.

{{near_languages}}
Privacy treatment then removes whole rows from both sets ({{privacy_removed}} in this release), so a
language has {{main_mean}} main and {{extra_mean}} extra sentences on average. The column `release_set` (`main` or `extra`) marks each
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

`zh` is Mandarin, in simplified or traditional characters. Written Cantonese and Wu are `other`.
Text in standard written Chinese is `zh` wherever its author comes from.

## Sentences valid in several languages

"Dobar dan" is correct in Croatian, Bosnian and Serbian. **In the files, each sentence has one label**, that of its source:
Croatian is `hr`, while Bosnian and Serbian are in the `other` set. For these three languages, the project also provides a way to
find every language a sentence fits. It is applied when a model is trained or tested, and changes nothing in the files.

- **The word list.** [`hr-bs-sr.json`](https://github.com/SylvainSouche/langid-32/tree/main/config/word-lists) holds the word
  forms that are not used in all of Croatian, Bosnian, Serbian in Latin script and Montenegrin, each with the languages it
  fits. A word is listed because usage shows it, in parliament debates and on national websites. The list is under
  CC BY-SA 4.0; its sources are given beside it.
- **Reading a sentence.** Each listed word rules languages out: *tisuća* leaves Croatian only, *uslov* leaves Bosnian and
  Serbian. A sentence without any listed word fits all three.
- **In training**, as an [option](https://github.com/SylvainSouche/langid-32/blob/main/docs/shared-labels.md), off by default: a
  sentence gets every language it fits, so one valid in Croatian and Serbian is both `hr` and `other`. A sentence whose words rule out its own label is left out.
- **In the test**, sentences are never relabelled or removed. When a sentence fits both sides, naming `hr` and `other` together is
  accepted, and the language of its label is still required.
- **Limits.** The list reads words, not grammar: sentences that differ only by their construction count as valid in all
  three. It does not cover Bokmål and Nynorsk.

## Cleaning

Since the release of 14 December 2026, every candidate sentence goes through the checks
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
{{segment_check}}{{whole_sentence_check}}- **Privacy.** Added to the rules in [privacy post-treatment](https://github.com/SylvainSouche/langid-32/blob/main/docs/privacy-post-treatment.md):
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
- `data/post-treatment-manifest.json` — rows removed by the privacy treatment;
- `data/release-manifest.json` — counts by source, kind of text and language, and file hashes.

Out-of-scope sentences (label `other`) are in `out_of_scope/`:
- `out_of_scope/<code>.parquet` — one file per language, for example `bos_Latn.parquet`;
- `out_of_scope/out-of-scope-manifest.json` — targets, row counts, held-out languages, masks, shortfalls, hashes and source revisions.

Each publication is a separate Hub commit; the manifest records the source scoring run and selection run. Earlier versions remain available through the repository's commit history.

## Out-of-scope set

Sentences in {{oos_languages}} languages outside the 34, so that a model learns to answer `other` rather than force a wrong in-scope label. {{oos_rows}} sentences (set of {{oos_date}}).

- **Source.** {{oos_source_names}}. Documents are split into sentences of {{oos_min_chars}}–{{oos_max_chars}} characters, at most {{oos_per_document}} per document, then screened for privacy, de-duplicated and kept only if GlotLID v4 identifies the sentence itself as the page's language (probability at least {{oos_probability}}). This drops English and other in-scope sentences embedded in those pages.
- **Neighbours and distant languages.**
  - **Neighbours ({{oos_neighbours}} languages, {{oos_neighbour_rows}} sentences)** are close to an in-scope language and usually get {{oos_neighbour_target}} sentences each. The hardest get more: {{oos_higher_targets}}.
  - **Distant languages ({{oos_distant}}, {{oos_distant_rows}} sentences)** get {{oos_distant_target}} each.
  - The `near` field of the manifest names the in-scope languages each one is most often confused with.
- **Held-out languages.** {{oos_held_out_count}} distant languages never reach training or validation: {{oos_held_out}} (column `held_out`). They measure whether `other` generalises to unseen languages. Every neighbour is trained: a neighbour that would count as a false positive for an in-scope language has to be seen in training.
- **Masks.** Where writing cannot reliably tell two varieties apart, the in-scope label is left untrained and unscored rather than taught a wrong "no". The column `mask` lists it: {{oos_masks}}.
- **Cantonese and Wu.** Both are `other`, not masked against `zh`. To keep standard written Chinese filed under these languages out, a sentence is kept only if it contains characters of written Cantonese (嘅咗喺冇佢啲嘢噉嚟乜哋嗰咩嘞噃) or of written Wu (侬覅搿咾嘸) that standard Chinese does not use.
- **Shortfalls.** Some languages have fewer sentences in FineWeb-2 than their target. The manifest lists each one under `short_of_target`: {{oos_short_count}} here. {{oos_empty}}
- **Splits.** Files carry no split column. The project's pipeline assigns training, validation and test by a seeded hash of `group_id` (the source document), 80 / 10 / 10, so sentences from one document never straddle splits.
- **Columns.**
  - `sentence`, `id`;
  - `lang` (always `other`) and `oos_language` (the language code);
  - `group_id`, `source`;
  - `held_out`, `mask`;
  - `glotlid_probability`.

## Sources, rights and attribution

A source is included when the licence its publisher states is compatible with distribution under
CC BY-SA. The project curates: it takes publishers at their word and does not check each text again in
their place. Every source is credited in [ATTRIBUTION.md](ATTRIBUTION.md), with its terms and the notice
to reproduce, whatever its licence. Each source keeps its own terms; follow them when reusing its text.

To have a text removed, write to [abuse@souche.fr](mailto:abuse@souche.fr): see
[notice and takedown](https://github.com/SylvainSouche/langid-32/blob/main/docs/notice-and-takedown.md).

## References

This dataset is a selection from existing corpora, made with existing tools; it introduces no new collection or method. The works below are those its content comes from or that decided what it contains. Source licence notices are in [ATTRIBUTION.md](ATTRIBUTION.md).

**Sources**
{{source_references}}

**Tools that shaped the selection**
- **JQL** (the quality scores in every file, used to prune the candidate pool): M. Ali et al. *Judging Quality Across Languages: A Multilingual Approach to Pretraining Data Filtering with Language Models*. 2025. [arXiv:2505.22232](https://arxiv.org/abs/2505.22232)
- **GlotLID** (sentence-level screening of the out-of-scope set, `glotlid_probability`; Bokmål/Nynorsk check): A. H. Kargaran, A. Imani, F. Yvon, H. Schuetze. *GlotLID: Language Identification for Low-Resource Languages*. Findings of EMNLP 2023. [2023.findings-emnlp.410](https://aclanthology.org/2023.findings-emnlp.410/)
- **OpenLID-v3** (Bokmål/Nynorsk check): M. Fedorova et al. *OpenLID-v3: Improving the Precision of Closely Related Language Identification – An Experience Report*. VarDial 2026. [2026.vardial-1.23](https://aclanthology.org/2026.vardial-1.23/)
- **SLIDE** (Bokmål/Nynorsk check): M. Fedorova et al. *Multi-label Scandinavian Language Identification (SLIDE)*. 2025. [arXiv:2502.06692](https://arxiv.org/abs/2502.06692)

## Project

Implementation, policy and source registers: [SylvainSouche/langid-32](https://github.com/SylvainSouche/langid-32).
