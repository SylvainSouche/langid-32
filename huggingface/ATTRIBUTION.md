# Attribution and source notices

**Public-access deposit by project-owner direction. This file is not a licence for the combined corpus.**

Each release must be accompanied by its own manifest. The exact source inventory and immutable source revisions for a release are determined by that manifest, not by this general list. The repository is publicly accessible by project-owner direction. That publication decision does not itself establish permission for every underlying work or create a blanket redistribution licence. Source-specific terms and third-party rights remain applicable.

## Attribution rules

- Preserve each source's exact name, release/revision, publisher, source URL, retrieval date, file hashes, applicable licence/terms and prescribed notice.
- Preserve record-level document/row provenance whenever required by source terms or needed to reconstruct attribution.
- Dataset-paper citations do not replace licence-required notices.
- A compilation licence or dataset-card metadata does not automatically license underlying articles, pages or other works.
- If mandatory attribution or redistribution rights cannot be established for a record, hold it back or exclude it from any public release.

## Known source notices

The following sources have been investigated or used as technical candidate inputs. This is not a claim that every source appears in every release.

### Common Voice 22.0 — HF-hosted CC0 conversion

Source: [fsicoli/common_voice_22_0](https://huggingface.co/datasets/fsicoli/common_voice_22_0). The project uses the publisher's CC0-1.0 declaration for this HF conversion and fetches validated transcript TSVs only; no audio or speaker/demographic metadata is acquired. Preserve immutable HF revision, locale, sentence ID, retrieval date and TSV hash.

Recommended citation: Ardila et al. (2020), “Common Voice: A Massively-Multilingual Speech Corpus,” LREC 2020, [ACL Anthology](https://aclanthology.org/2020.lrec-1.520/).

### Tatoeba CC0 export

Source: [Tatoeba](https://tatoeba.org/). Only the separately published `sentences_CC0` export is treated as CC0; the general export is not interchangeable. Preserve sentence IDs and translation/group relations. Tatoeba is acknowledged as the source; CC0 itself does not impose attribution.

### DGT Translation Memory (DGT-TM), 2021 release

Source: [European Commission Joint Research Centre](https://joint-research-centre.ec.europa.eu/language-technology-resources/dgt-translation-memory_en); source documents are discoverable through [EUR-Lex](https://eur-lex.europa.eu/).

The Commission's reuse conditions require identification of the source website, latest-update date and the statement that **the European Commission retains ownership of the data**. Project notice:

> European Commission, Directorate-General for Translation, *DGT Translation Memory (DGT-TM), 2021 release*. Source documents: EUR-Lex (https://eur-lex.europa.eu/). Latest dataset release: 2021. The European Commission retains ownership of the data.

Preserve TMX member and NumDoc identifiers and available source-document provenance. The database reuse conditions are not treated as proof that every underlying work is independently cleared.

Recommended reference: Steinberger, Eisele, Klocek, Pilos & Schlüter (2012), “DGT-TM: A freely available Translation Memory in 22 languages,” LREC'12, [ACL Anthology](https://aclanthology.org/L12-1481/).

### Målfrid 2026

Source: [National Library of Norway](https://www.nb.no/sprakbanken/ressurskatalog/). The stated terms are NLOD 2.0, not CC0 or ODC-By. Required fallback attribution:

> Contains data under the Norwegian licence for Open Government data (NLOD) distributed by National Library of Norway.

Link to [NLOD 2.0](https://data.norge.no/nlod/en/2.0), identify the source URL and indicate changes. Preserve document identifiers, hashes, URL, date, domain and paragraph provenance. NLOD exclusions for personal data and third-party material remain applicable.

### FineWeb and FineWeb2

Sources: [FineWeb](https://huggingface.co/datasets/HuggingFaceFW/fineweb) and [FineWeb2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2). The dataset editors declare ODC-BY 1.0 for these dataset compilations. Preserve exact dataset revision, shard/row-group, crawl and source-URL provenance. Do not represent this declaration as an independent licence grant from every underlying website or author.

### IGC2024 Filtered-1

Source: [CLARIN-IS](https://repository.clarin.is/). The repository item declares CC BY 4.0 and requests citation of the 2018 Icelandic Gigaword Corpus paper and Daðason & Steingrímsson (2026), “Optimized for AI: Curating the Icelandic Gigaword Corpus for Stable LLM Training,” CMLC-12, pp. 49–56, DOI: 10.63317/3uatbht8mdrf. Preserve available document bibliographic metadata. The scope of underlying rights clearance and its application to redistribution must be confirmed for any release using this source.

## Project citation

See [CITATION.cff](CITATION.cff). A project citation acknowledges the compilation and methods; it does not replace source-specific notices or the release manifest.

## Rights and downstream-use limitations

Public availability does not waive source-specific conditions or establish blanket rights. Before downstream reuse or redistribution, and before treating any future revision as rights-cleared:
1. identify exact included sources and immutable revisions from the release manifest;
2. verify terms for the intended redistribution;
3. confirm all consolidated and record-level attribution can be supplied;
4. complete privacy and provenance checks; and
5. publish a release-specific attribution manifest and licence decision alongside the data.

Do not apply a blanket CC0, MIT or other permissive licence to this mixed-source compilation for convenience. This public deposit should not be represented as having completed a comprehensive underlying-work rights clearance.

Full source assessment: [project source-attribution register](https://github.com/SylvainSouche/langid-32/blob/main/docs/source-attribution-register.md).
