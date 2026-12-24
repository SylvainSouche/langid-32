# Configuration

All settings are in `config/`. A number that decides something is written there once, and scripts and workflows read it
through `langid32.common.settings`.

| File | What it sets |
|---|---|
| `langid32-40k.toml`, `langid32.toml` | The profiles `release-40k` and `release`: collection, checks, scoring, selection, training, evaluation |
| `langid32-debug.toml`, `langid32-test.toml` | The same, for small builds |
| [`near-languages.toml`](near-languages.md) | Sizes of the languages that are easily confused |
| `sources.toml` | Name, licence and notice of every [source](source-register.md) |
| `out-of-scope.toml` | The languages of the label `other` |
| [`text-lengths.toml`](text-lengths.md) | Lengths of the training texts |
| `models.toml` | The [models](models/design.md) `langid32 train` can make |
| `targets-per-language.json` | [Targets](models/objectives.md) of each language |
| `word-lists/` | The [word list](../config/word-lists/README.md) for Croatian, Bosnian and Serbian |
| `benchmark/` | Models and tests of the [benchmark](../evaluation/README.md) |

## Collection

`[acquisition]` gives the number of sentences to take per source and language: 20,000 in `release`, 30,000 in
`release-40k`. Where several settings apply, the most precise one wins:
1. a source and a language, in `[source_language_overrides]`, for example `"leipzig_news.hr" = 15000`;
2. a source, in `[acquisition.source_rules]`;
3. the general target.

`exclude = true` on a source leaves it out entirely.

### Page-level exclusions

Web sources with page URLs (Leipzig News, FineWeb-2) can drop whole pages before the
quota is filled (`src/langid32/corpus/page_filters.py`). Each run reports how many records each
rule removed (`url_excluded_sentences` in the Leipzig manifest, a run note for FineWeb-2).

```toml
[acquisition.source_rules.leipzig_news]
exclude_url_patterns = ["forum", "komentar", ...]   # every language; regular expressions

[acquisition.source_rules.leipzig_news.exclude_pages.hr]
hosts = ["dnevniavaz.ba"]                           # exact host, www. ignored
url_patterns = ['setimes\\.com/.*/xhtml/(?!hr/)']

[acquisition.source_rules.fineweb2.exclude_pages.hr]
host_suffixes = [".rs"]                             # end of the host name only
```

Reader comments, forums, blogs and user pages are
excluded from Leipzig News for every language. Because `hr` means standard Croatian, not the
Bosnian/Croatian/Serbian continuum, Croatian also drops non-Croatian outlets (Dnevni avaz,
SETimes editions other than Croatian) and FineWeb-2 pages on `.rs` domains.
Croatian-language outlets in Bosnia and Herzegovina (Dnevni list, Radio Tomislavgrad) stay.

### Progress in job logs

GitHub Actions has no central log; each job's log, live on the run page, is where a running
job can be watched. Long downloads print one line every `progress_interval_seconds`
(120) with bytes, size, recent rate and time left, and a `STALL` line as soon as no bytes
arrive for `stall_warning_seconds` (60), repeated every interval while stalled, then the
stall's length once data flows again (`src/langid32/common/progress.py`). Each download attempt,
connection time, failure and retry is logged; the first stall of a download and its first
failed attempt are also raised as warnings on the run summary. This covers direct
downloads (CLARIN, IGC and the other archives), Hugging Face files fetched by the
waiting-source stage, and the language-check models and pre-pass. Only names, sizes,
rates and durations are printed, never sentence text.

## Language checks

Language identifiers only remove sentences. They never label one.

### Close-language agreement check

The candidate stage drops a Bokmål or Nynorsk sentence when three detectors all name the
other of the two (`src/langid32/corpus/language_check.py`): Bokmål text in a Nynorsk source, or
the reverse. It runs after the privacy screen and before source quotas, so a dropped
sentence does not use up its source's quota. The candidate build report counts each case
as `language_check_<label>_as_<detected>`.

```toml
[acquisition.language_check]
enabled = true
languages = ["nb", "nn"]
detectors = ["glotlid-v4", "openlid-v3", "slide-fast"]
```

| Detector | Model | Licence |
|---|---|---|
| `glotlid-v4` | GlotLID v4 (cis-lmu), fastText, top-1 label | Apache-2.0 |
| `openlid-v3` | OpenLID-v3 (HPLT), fastText, top-1 label | GPL-3.0 |
| `slide-fast` | SLIDE-fast (ltg, University of Oslo), MLP over GlotLID v3 sentence vectors; no answer below 0.5 | Apache-2.0 |

The models (about 3.7 GB) are downloaded from Hugging Face at pinned revisions, checked
by SHA-256 and cached between runs. The detectors run in a pre-pass over the candidate
inputs that keeps only the hashes of sentences to drop; the models are unloaded before the
build, so they never share memory with the merge and deduplication. The detectors only decide which sentences to drop; no
model output is published. The check is off in the debug and test profiles.

Danish and Swedish are not checked: there the rule
would mostly remove correct sentences.

### Mixed-language check

A sentence of ten words or more is cut at its breaks and halfway. It is dropped when GlotLID v4 and OpenLID-v3 both read
one of the parts as the same other language, each at 0.9 or more. Close pairs, Chinese and Japanese are left out
(`[acquisition.segment_check]`).

### Whole-sentence check

A sentence cut from a document takes the document's language, so a quoted title or an
untranslated name is filed under the wrong one. The candidate stage drops a sentence when
four detectors all name the same other project language, each at 0.5 or more. It reads every
sentence whole, whatever its length; the mixed-language check only compares parts of a row and
skips most rows under ten words. The report counts each case as
`whole_sentence_check_<label>_as_<detected>`. Close pairs (Norwegian and Danish, Czech and
Slovak...) are left out.

```toml
[acquisition.whole_sentence_check]
enabled = true
detectors = ["glotlid-v3", "openlid-v3", "nllb-lid218", "lid176"]
min_probability = 0.5
```

It adds two models (about 1.3 GB) to the pre-pass: NLLB LID (Meta, CC BY-NC 4.0) and lid.176
(Meta, CC BY-SA 3.0). As for the other checks, no model output is published.

It cannot find plain French filed under an out-of-scope regional language: detectors that know
the regional language confirm the wrong label.

## Scoring and selection

- `[jql]`: the three scoring models, the share of candidates removed (`prune_bottom_quantile`, the lowest quarter) and
  how the work is shared between machines. `apply_quality_floor` has no effect.
- `[candidate.selection]`: the sizes of the two pools and the seed of the draw.

The rules are in [how the dataset is built](pipeline-contract.md#3-score).

## Text and privacy

`[acquisition.text]` and `[candidate.text]`: 12 to 500 characters and at most 1,500 bytes. Email and web addresses, IP
addresses, phone numbers and long numbers are dropped. A stricter rule for one source goes in that source's section.
Selected sentences then go through the [privacy treatment](privacy-post-treatment.md).

## Training

`[training]` holds the settings of each model; `config/models.toml` can replace them for one model.
`[training.shared_labels]`, off by default, gives Croatian, Bosnian and Serbian sentences every language they fit: see
[its page](shared-labels.md).

## Changing a setting

Change the file, and the test that checks it. Neither a script nor a workflow may replace the value silently. Each build
records the settings it was made with.
