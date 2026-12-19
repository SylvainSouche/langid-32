# Attribution and source notices

This file covers the release of {{main_date}} (`data/` and `extra/`, selection run {{main_run}}) and the
out-of-scope set of {{oos_date}} (`out_of_scope/`, run {{oos_run}}). It lists every source in them, with its
terms and the notice those terms ask for.

**How sources are chosen.** A source is included when the licence its publisher states is compatible
with distribution under CC BY-SA. The project curates: it takes publishers at their word and does not
check each text again in their place. Every source is credited here, including those whose licence
does not ask for it. Each source keeps its own terms, to be followed when its text is reused.

To have a text removed, write to [abuse@souche.fr](mailto:abuse@souche.fr): see
[notice and takedown](https://github.com/SylvainSouche/langid-32/blob/main/docs/notice-and-takedown.md).

## Sources in this release

Each row of the data names its source in the column `source`. Counts are published sentences, main
and extra sets together: {{main_rows_total}} in all.

{{source_table}}

{{out_of_scope_sources}}

## Changes made to every source

Texts were cut into sentences where the source was not already, normalised (Unicode NFC, spaces),
repaired when their encoding was damaged, filtered for quality, language and personal data,
deduplicated, and sampled. No sentence was translated or rewritten. The details are in the
[dataset card](README.md#cleaning).

## What the files do not give

- **The page or document of each sentence.** Rows carry the source, not the address or title of the
  document. The project keeps that record privately, to answer removal requests. For Leipzig, an
  early version of the project attached wrong page addresses to some sentences; they are marked as
  unreliable in that record.
- **The revision and retrieval date of each source.** They are not in the published manifests yet.
  Where a version is given below, it is the one the acquisition code requires.

## Notices by source

{{notices}}

## Other sources

Sources that were examined and not used are listed apart, in the
[source register](https://github.com/SylvainSouche/langid-32/blob/main/docs/source-register.md).

## Citing the project

See [CITATION.cff](CITATION.cff). Citing the project does not replace the notices above.
