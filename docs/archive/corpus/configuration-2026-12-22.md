> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# langid-32 operational configuration

The only numeric policy source is [`config/langid32.toml`](../../../config/langid32.toml).
Scripts load it through `langid32.common.settings`; workflows must not duplicate
acquisition, corpus-size, source-balance, split, or JQL policy values.

## Override precedence

1. Exact source/language override in `[source_language_overrides]`, e.g.
   `"leipzig_news.hr" = 15000`.
2. Source-specific default in `[acquisition.source_rules]`.
3. Global first-pass acquisition target.

Sizes of near languages, in and out of the 34: [`config/near-languages.toml`](near-languages-2026-12-17.md).

Final target overrides use `[candidate.language_target_overrides]`; otherwise
all languages inherit the exact final target.

## Acquisition

The first pass streams up to **20,000 eligible unique records per individual
source and language**. Leipzig News and Wikipedia are separate sources. DGT,
Common Voice, FineWeb2, Tatoeba CC0, Gaois and each waiting source follow the
same default unless an explicit override is recorded. This is an acquisition
target, not a family-wide cap and not the final candidate quota. Sources with
fewer eligible records retain all available records and report the shortfall.

DGT's per-TMX-document-language sampling ceiling is separately recorded in its
source rule; it does not replace the per-language source target.

### Page-level exclusions

Web sources with page URLs (Leipzig News, FineWeb-2) can drop whole pages before the
quota is filled (`src/langid32/page_filters.py`). Each run reports how many records each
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

Current rules (decided 2026-12-06): reader comments, forums, blogs and user pages are
excluded from Leipzig News for every language. Because `hr` means standard Croatian, not the
Bosnian/Croatian/Serbian continuum, Croatian also drops non-Croatian outlets (Dnevni avaz,
SETimes editions other than Croatian) and FineWeb-2 pages on `.rs` domains.
Croatian-language outlets in Bosnia and Herzegovina (Dnevni list, Radio Tomislavgrad) stay.

### Progress in job logs

GitHub Actions has no central log; each job's log, live on the run page, is where a running
job can be watched. Long downloads print one line every `progress_interval_seconds`
(120) with bytes, size, recent rate and time left, and a `STALL` line as soon as no bytes
arrive for `stall_warning_seconds` (60), repeated every interval while stalled, then the
stall's length once data flows again (`src/langid32/progress.py`). Each download attempt,
connection time, failure and retry is logged; the first stall of a download and its first
failed attempt are also raised as warnings on the run summary. This covers direct
downloads (CLARIN, IGC and the other archives), Hugging Face files fetched by the
waiting-source stage, and the language-check models and pre-pass. Only names, sizes,
rates and durations are printed, never sentence text.

### Close-language agreement check

The candidate stage drops a Bokmål or Nynorsk sentence when three detectors all name the
other of the two (`src/langid32/language_check.py`): Bokmål text in a Nynorsk source, or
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

On the release published 2026-12-07 the rule matched 461 nn sentences read as Bokmål
(mostly Målfrid and Leipzig Wikipedia) and 304 nb sentences read as Nynorsk (mostly
Leipzig News), out of about 25,000 each. A sample review found nearly all of them
correctly flagged. The same rule applied to Danish and Swedish would mostly have removed
correct sentences (Danish read as Bokmål, Swedish read as Danish or Bokmål), so those two
languages are not checked.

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

Note that the key `exclude = true` on a source rule means something else: the whole
source is excluded by source policy.

## Candidate and final corpus

- Candidate intake floor: **35,000 candidates per language**. Underfilled
  languages trigger additional acquisition; do not lower the final selection
  target.
- After full-pool JQL scoring and global bottom-quartile pruning, a separate
  approved selection action produces **30,000 sentences per language**:
  15,000 in an equal source-family/variant pool, then 15,000 allocated
  proportionally to the actual candidates remaining after the first pool.
- The first pool is allocated equally across source families and equally across
  categories/variants within each family. Capacity shortfalls are redistributed
  equally. The second pool uses post-first-pool remaining counts and
  largest-remainder rounding.
- Both pools use uniform random sampling without replacement. JQL scores and
  quality rankings do not influence selection. The configured seed makes the
  result reproducible.
- The profile-specific pool targets are centralized in TOML: test 10 + 10,
  debug 1,000 + 1,000, release 15,000 + 15,000. The same selection script and
  workflow are used for all profiles.
- Legacy 30% preferred / 50% hard source-share balancing is disabled; it is
  not an additional constraint on these two pools.
- The selection action writes one Parquet file per language and an encrypted
  corpus artifact. Only a metadata-only manifest is uploaded separately.
  Manual privacy review remains mandatory before external publication.

See the [two-pool JQL language selection contract](jql-language-selection.md)
for allocation, failure and artifact details.

## JQL

The three JQL-Edu heads are Gemma, Mistral and Llama. The configured diagnostic quantile is recorded but inactive; JQL cannot filter or rank production records. Normalize each judge's
scores independently over the full assessment corpus using quantile mapping to
a standard normal distribution. Consensus is:

`mean(z_gemma, z_mistral, z_llama) - 0.5 * population_std(z_gemma, z_mistral, z_llama)`.

JQL is **non-filtering QA/diagnostic annotation**. Every sentence is retained
regardless of score. The historical 25th-percentile global quality floor is
recorded as an inactive diagnostic reference (`apply_quality_floor = false`);
it must not be used to select, exclude, rank, down-rank or replace production
sentences.

## Text and privacy checks

The shared global text bounds are 12–500 characters and 1,500 UTF-8 bytes.
Email, URL and IPv4 matches are excluded. Phone-like and long numeric sequences
are retained with flags rather than automatically removed. Source-specific
parsers may have stricter structural/quality rules; such rules must be added to
this TOML before being used in production.

## Change control

A numeric workflow-policy change requires editing this file and its tests.
A code default or workflow argument must not silently override it. Generated
manifests should record the effective configuration and its hash.

## Sentences valid in several languages

`[training.shared_labels]`, off by default, labels Croatian, Bosnian and Serbian training sentences with every language
they fit. See [its page](../../shared-labels.md).
