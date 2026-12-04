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

**Pre-release multilingual language-identification corpus project covering 34 language labels.**

This dataset repository is the private deposit for versioned project outputs. A release contains one Parquet file per language and a machine-readable selection manifest.

## Selection

The release target is 30,000 sentences per language (up to 1,020,000 total):
- 15,000 sampled with equal allocation across source families and their categories/variants;
- 15,000 sampled proportionally to the actual candidate population remaining after the first pool.

Both pools are sampled uniformly at random without replacement. Selection does not rank or filter records by JQL score. The workflow fails rather than silently padding a language that cannot meet its configured target.

## Data layout

The latest selected corpus is stored in the standard Hugging Face `data/` directory:
- `data/<language>.parquet` — selected records for one language;
- `data/selection-manifest.json` — counts, allocations, provenance and hashes.

Each publication is a separate Hub commit; the manifest records the source scoring run and selection run. Earlier versions remain available through the repository's commit history.

## Sources, rights and attribution

This is a mixed-source compilation. **No blanket licence is asserted for the combined corpus.** Source-specific terms, notices and record-level provenance remain applicable. See [ATTRIBUTION.md](ATTRIBUTION.md) and [CITATION.cff](CITATION.cff).

A technically successful selection is not a rights clearance. The deposit is kept private; no public redistribution is authorised by this README. Any later public release requires a release-specific rights, attribution and privacy review.

## Project

Implementation, policy and source registers: [SylvainSouche/langid-32](https://github.com/SylvainSouche/langid-32).
