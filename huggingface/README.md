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

Each publication is a separate Hub commit; the manifest records the source scoring run and selection run. Earlier versions remain available through the repository's commit history.

## Sources, rights and attribution

This is a mixed-source compilation. **No blanket licence is asserted for the combined corpus.** Source-specific terms, notices and record-level provenance remain applicable. See [ATTRIBUTION.md](ATTRIBUTION.md) and [CITATION.cff](CITATION.cff).

The project owner has directed that this deposit be publicly accessible. Public availability is not a blanket licence or a representation that every underlying work has been independently rights-cleared. Source-specific terms, notices and restrictions continue to apply. No blanket licence is granted for the combined corpus; consult the release manifests and [ATTRIBUTION.md](ATTRIBUTION.md) before any reuse or redistribution.

## Project

Implementation, policy and source registers: [SylvainSouche/langid-32](https://github.com/SylvainSouche/langid-32).
