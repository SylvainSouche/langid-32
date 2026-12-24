# Source register

The sources the dataset is made from, and those that were examined and are not used.

What decides is the [licensing policy](huggingface-licensing.md): a source is used when the licence its publisher states is
compatible with distribution under CC BY-SA, and every source is credited. The address, the notice and the references of each source in use are in
[`config/sources.toml`](../config/sources.toml), from which `ATTRIBUTION.md` is written at each publication. The
[dataset card](https://huggingface.co/datasets/SylvainSouche/langid-32) gives the number of sentences of each release.

## Sources in use

| Source | Name in the data | Kind of text | Licence stated by the publisher |
|---|---|---|---|
| FineWeb-2 | `fineweb2` | web | ODC-BY 1.0 |
| Leipzig Corpora Collection | `leipzig_news`, `leipzig_wikipedia` | news, encyclopedia | CC BY 4.0 |
| Common Voice 22.0 | `common_voice_v22` | read aloud | CC0 1.0 |
| DGT-TM 2021 | `dgt-tm-2021` | law | Commission Decision 2011/833/EU |
| Målfrid 2026 | `maalfrid2026` | public sector | NLOD 2.0 |
| Tatoeba CC0 | `tatoeba-cc0` | example sentences | CC0 1.0 |
| ParlaMint 4.0 | `parlamint_is`, `parlamint_sl`, `parlamint_tr` | parliament | CC BY 4.0 |
| MaCoCu 2.0 | `macocu_mt_2`, `macocu_sl_2` | web | CC0 |
| TeMU-BSC Catalan CC0 sentences | `temu_cc0` | mixed | CC0 |
| GreynirCorpus 1.1 | `greynir_copper`, `greynir_silver` | news | CC BY 4.0 |
| Korean Wikipedia | `korean_wikipedia_20231101` | encyclopedia | CC BY-SA and GFDL |
| UN Arabic-English Filtered | `un_arabic_english_filtered` | public sector | CC BY 4.0 |
| Gaois Irish legislation | `gaois_irish_legislation` | law | CC BY 4.0 for the translation memories |
| Icelandic Gigaword Corpus 2024, Filtered-1 | `igc` | mixed | CC BY 4.0 |
| BSC Legal Catalan-Spanish corpus | `bsc_legal` | law | CC BY 4.0 |
| FineWeb | `fineweb` | web | ODC-BY 1.0 |

A test checks that this table and `config/sources.toml` name the same sources, under the same licences.

What is specific to some of them:

- **Common Voice 22** comes from the CC0 copy hosted on Hugging Face, text only: no audio and nothing about the
  speakers. It has no Croatian. The project uses no data from the Mozilla Data Collective, by choice.
- **Tatoeba:** only the separate export of CC0 sentences. The general export has other terms.
- **DGT-TM** is reused under the conditions of the European Commission, which ask to name the source and to say that
  the Commission keeps ownership.
- **UN Arabic-English:** the Arabic side only. **Gaois:** the Irish side only.
- **GreynirCorpus:** the copper and silver parts. The small gold part is made for testing parsers and is excluded.
- **ParlaMint:** Icelandic, Slovenian and Turkish. Names and references of speakers are not kept.
- **MaCoCu:** Maltese and Slovenian. Paragraphs its publisher marks as sensitive are dropped.
- **Leipzig news:** comments, forums, blogs and user pages are excluded. For Croatian, so are the outlets that do not
  write standard Croatian.

## Examined and not used

| Source | Why |
|---|---|
| Mozilla Data Collective | The project's choice: we consider its contractual practices abusive |
| Catalan-DPO-V2 | 60% of the text is English, under a Catalan label |
| DCEP, European Parliament | Research use only |
| CELT, Irish texts | Private use, teaching and research only |
| Norwegian Newspaper Corpus; Korean Open Historical Corpus | Non-commercial licence |
| Korpus Malti; eSTÓR Ireland | Non-commercial licence |
| Royal Irish Academy Historical Irish Corpus | No licence for the whole; the item examined is non-commercial and allows no changes |
| NIKL Written Corpus 2025 | On request only; its terms do not allow this use |
| Korean NSMC | Its publisher's statements about the licence contradict each other |
| ParaCrawl v6, English-Irish | No licence stated for the whole corpus |
| Tobar na Gaedhilge | Searchable only; the texts are not offered |
| Citizens Information, English-Irish | The site that hosted it is closed |
| Oireachtas debates | The records examined were all in English |
| UN Parallel Corpus, direct download | The address returns a web page; the filtered version above is used instead |
| Parliament of Montenegro | Its sites reserve their texts against AI training |
| HPLT 3.0; JRC-Acquis 3.0; Europarl v7; OPUS | Examined, not collected |
| National Corpus of Irish | CC BY-SA, but no download of the text was found |
| Soranoha, Japanese literature | Public domain; examined, not collected |
| Korea.kr and the Korean Law API | Not pursued |

## Adding a source

1. Check the licence its publisher states against the [policy](huggingface-licensing.md).
2. Write its collection code in `corpus/`, and its limits in the `[acquisition.source_rules]` of each profile.
3. Give its name, licence, notice and reference in `config/sources.toml`: without them, publication stops.
4. Add it to the table above.
