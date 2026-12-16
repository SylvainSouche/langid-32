# papluca-xlmr

[All models](../README.md)

XLM-RoBERTa-base, 20 languages (MIT)

Weights: [papluca/xlm-roberta-base-language-detection](https://huggingface.co/papluca/xlm-roberta-base-language-detection/tree/9865598389ca9d95637462f743f683b51d75b87b)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 43,303 | 93.6 | 99.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 43,303 | 94.2 | 98.9 | 10.1 | 1.4 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 92.7 | 0.030 | 93.4 | 0.082 |
| Dutch (nl) | 96.2 | 0.060 | 96.4 | 0.072 |
| English (en) | 89.1 | 0.048 | 90.0 | 0.075 |
| French (fr) | 92.2 | 0.010 | 93.1 | 0.015 |
| German (de) | 94.8 | 0.017 | 95.7 | 0.047 |
| Greek (el) | 94.7 | 0.010 | 95.8 | 0.017 |
| Italian (it) | 94.3 | 0.252 | 93.9 | 0.105 |
| Polish (pl) | 96.4 | 0.017 | 97.0 | 0.032 |
| Portuguese (pt) | 92.7 | 0.259 | 92.1 | 0.130 |
| Spanish (es) | 91.0 | 0.022 | 92.2 | 0.060 |
| Russian (ru) | 91.7 | 0.040 | 92.2 | 0.083 |
| Japanese (ja) | 95.4 | 0.010 | 96.3 | 0.030 |
| Chinese (zh) | 93.4 | 0.000 | 95.3 | 0.005 |
| Arabic (ar) | 93.5 | 0.130 | 93.3 | 0.187 |
| Turkish (tr) | 96.6 | 0.032 | 96.7 | 0.135 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 64.4 |
| thresholds tuned by us | 39,800 | 189 | 53.2 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 0.0 | 0.0 |
| als_Latn | 17.5 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arg_Latn | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| azj_Latn | 0.0 | 0.0 |
| bak_Cyrl | 0.0 | 0.0 |
| bel_Cyrl | 0.0 | 0.0 |
| bod_Tibt | 32.5 | 0.0 |
| bos_Latn | 35.5 | 0.0 |
| chv_Cyrl | 3.0 | 0.0 |
| crh_Latn | 0.0 | 0.0 |
| cym_Latn | 0.0 | 0.0 |
| eus_Latn | 0.0 | 0.5 |
| fur_Latn | 0.0 | 9.5 |
| glg_Latn | 0.0 | 3.0 |
| hye_Armn | 2.0 | 0.0 |
| ind_Latn | 9.0 | 0.0 |
| kaa_Latn | 0.0 | 0.0 |
| kaz_Cyrl | 0.0 | 0.0 |
| khk_Cyrl | 100.0 | 0.0 |
| kir_Cyrl | 0.0 | 0.0 |
| kjh_Cyrl | 0.5 | 0.0 |
| kmr_Latn | 1.0 | 0.0 |
| lmo_Latn_east2276 | 0.0 | 5.5 |
| ltz_Latn | 1.0 | 0.0 |
| mhr_Cyrl | 0.5 | 0.0 |
| mkd_Cyrl | 0.0 | 0.0 |
| myv_Cyrl | 0.0 | 0.0 |
| oci_Latn | 0.0 | 4.0 |
| srp_Cyrl | 94.0 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| tat_Cyrl | 0.0 | 0.0 |
| tgk_Cyrl | 10.0 | 0.0 |
| tyv_Cyrl | 1.0 | 0.0 |
| ukr_Cyrl | 1.0 | 0.0 |
| uzn_Latn | 0.0 | 0.0 |
| vec_Latn | 0.0 | 4.0 |
| yue_Hant | 0.5 | 0.0 |
| zsm_Latn | 6.5 | 0.0 |
| ast_Latn | 0.5 | 1.0 |
| frp_Latn_savo1253 | 0.5 | 4.5 |
| gla_Latn | 4.0 | 0.5 |
| kat_Geor | 18.0 | 0.5 |
| lij_Latn | 0.5 | 13.5 |
| ltg_Latn | 17.0 | 0.5 |
| scn_Latn | 0.5 | 3.0 |
| tuk_Latn | 1.5 | 0.5 |
| heb_Hebr | 4.0 | 1.0 |
| lim_Latn | 1.0 | 1.0 |
| oci_Latn_aran1260 | 1.0 | 7.5 |
| fil_Latn | 97.5 | 1.5 |
| lmo_Latn | 1.5 | 9.0 |
| srd_Latn | 1.5 | 21.5 |
| ace_Arab | 3.5 | 2.0 |
| tig_Ethi | 14.0 | 2.5 |
| uig_Arab | 69.5 | 2.5 |
| pes_Arab | 99.5 | 3.0 |
| som_Latn | 23.5 | 3.0 |
| dzo_Tibt | 99.5 | 3.5 |
| epo_Latn | 79.5 | 3.5 |
| min_Arab | 4.5 | 3.5 |
| lld_Latn | 4.0 | 16.0 |
| lld_Latn_gard1241 | 4.5 | 12.5 |
| bjn_Arab | 5.5 | 5.0 |
| tir_Ethi | 32.0 | 6.0 |
| bjn_Latn | 30.5 | 6.5 |
| tam_Taml | 100.0 | 7.0 |
| kea_Latn | 7.5 | 19.0 |
| ceb_Latn | 98.0 | 8.5 |
| prs_Arab | 99.5 | 8.5 |
| sun_Latn | 49.5 | 9.5 |
| kan_Knda | 100.0 | 10.0 |
| npi_Deva | 88.5 | 14.0 |
| fao_Latn | 98.0 | 16.5 |
| knc_Arab | 21.0 | 16.5 |
| min_Latn | 45.0 | 16.5 |
| amh_Ethi | 40.0 | 17.5 |
| smo_Latn | 18.5 | 37.0 |
| pap_Latn | 19.5 | 26.0 |
| gaz_Latn | 96.5 | 22.5 |
| ban_Latn | 80.0 | 25.0 |
| mfe_Latn | 57.5 | 26.0 |
| hau_Latn | 99.5 | 29.0 |
| knc_Latn | 41.5 | 30.0 |
| mri_Latn | 52.5 | 30.5 |
| jav_Latn | 93.5 | 32.0 |
| sin_Sinh | 99.5 | 35.0 |
| taq_Latn | 73.0 | 37.0 |
| quy_Latn | 66.5 | 38.5 |
| plt_Latn | 81.5 | 41.5 |
| hat_Latn | 59.0 | 43.5 |
| gug_Latn | 45.0 | 55.5 |
| mya_Mymr | 99.0 | 54.0 |
| tpi_Latn | 59.0 | 69.5 |
| dik_Latn | 95.5 | 65.5 |
| ace_Latn | 86.5 | 66.5 |
| war_Latn | 95.5 | 71.0 |
| ayr_Latn | 89.0 | 71.5 |
| dyu_Latn | 84.5 | 74.5 |
| wol_Latn | 88.0 | 74.5 |
| arb_Latn | 90.0 | 75.5 |
| bug_Latn | 85.0 | 75.5 |
| kab_Latn | 93.5 | 80.5 |
| yor_Latn | 81.5 | 82.0 |
| ewe_Latn | 96.0 | 82.5 |
| azb_Arab | 87.0 | 83.0 |
| tel_Telu | 100.0 | 83.0 |
| nso_Latn | 84.5 | 86.5 |
| ilo_Latn | 90.0 | 86.0 |
| sna_Latn | 93.0 | 88.0 |
| kin_Latn | 94.5 | 89.0 |
| sag_Latn | 94.5 | 89.0 |
| pag_Latn | 93.5 | 92.0 |
| tsn_Latn | 92.0 | 94.0 |
| lua_Latn | 94.5 | 92.5 |
| luo_Latn | 92.5 | 94.0 |
| mos_Latn | 96.0 | 92.5 |
| lao_Laoo | 100.0 | 93.0 |
| lus_Latn | 94.0 | 93.0 |
| tso_Latn_MZ | 97.0 | 93.0 |
| fuv_Latn | 94.0 | 94.5 |
| run_Latn | 96.5 | 94.0 |
| sot_Latn | 95.0 | 94.0 |
| umb_Latn | 96.5 | 94.0 |
| bam_Latn | 97.5 | 94.5 |
| lug_Latn | 98.0 | 95.0 |
| twi_Latn_asan1239 | 97.5 | 95.5 |
| twi_Latn_akua1239 | 98.5 | 96.0 |
| ckb_Arab | 100.0 | 97.0 |
| fij_Latn | 98.0 | 97.0 |
| ibo_Latn | 99.5 | 97.0 |
| kam_Latn | 98.5 | 97.0 |
| khm_Khmr | 97.5 | 97.0 |
| tso_Latn | 99.0 | 97.5 |
| bem_Latn | 99.0 | 98.0 |
| cjk_Latn | 98.0 | 99.5 |
| fon_Latn | 99.0 | 98.0 |
| kik_Latn | 99.5 | 98.0 |
| lin_Latn | 98.0 | 99.0 |
| nya_Latn | 98.0 | 98.0 |
| ktu_Latn | 99.0 | 98.5 |
| mal_Mlym | 100.0 | 98.5 |
| nya_Latn_MZ | 98.5 | 98.5 |
| ssw_Latn | 99.5 | 98.5 |
| kas_Arab | 99.0 | 99.0 |
| vmw_Latn | 99.0 | 99.0 |
| seh_Latn_MZ | 99.5 | 100.0 |
| tum_Latn | 100.0 | 99.5 |
| zul_Latn | 100.0 | 99.5 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ccp_Cakm | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kbp_Latn | 100.0 | 100.0 |
| khk_Mong | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mni_Mtei | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| nqo_Nkoo | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 16,192 | 99.3 | 99.1 | – | – | – | – |
| thresholds tuned by us | 16,192 | 99.3 | 98.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.007 | 100.0 | 0.007 |
| Dutch (nl) | 100.0 | 0.000 | 100.0 | 0.000 |
| English (en) | 99.9 | 0.000 | 100.0 | 0.000 |
| French (fr) | 99.9 | 0.000 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 99.7 | 0.046 | 100.0 | 0.007 |
| Spanish (es) | 99.9 | 0.000 | 99.9 | 0.000 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 99.5 | 0.072 |
| Chinese (zh) | 96.4 | 0.000 | 99.8 | 0.000 |
| Arabic (ar) | 93.7 | 0.896 | 90.9 | 1.337 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.007 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,477 | 2 | 45.1 |
| thresholds tuned by us | 2,477 | 2 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 47.8 | 0.0 |
| SRB | 42.4 | 0.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 95.7 |
| thresholds tuned by us | 2,444 | 1 | 49.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 95.7 | 49.1 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 7,995 | 90.8 | 95.6 | – | – | – | – |
| thresholds tuned by us | 7,995 | 87.6 | 95.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 91.3 | 0.152 | 82.6 | 0.444 |
| Dutch (nl) | 97.1 | 0.374 | 96.7 | 0.427 |
| English (en) | 92.3 | 0.334 | 91.6 | 0.640 |
| French (fr) | 95.4 | 0.053 | 96.1 | 0.067 |
| German (de) | 96.3 | 0.067 | 95.6 | 0.240 |
| Greek (el) | 83.3 | 0.000 | 58.8 | 0.063 |
| Italian (it) | 94.3 | 0.587 | 96.0 | 0.214 |
| Polish (pl) | 40.0 | 0.037 | 25.0 | 0.075 |
| Portuguese (pt) | 91.7 | 0.921 | 93.9 | 0.454 |
| Spanish (es) | 90.5 | 0.053 | 92.0 | 0.093 |
| Russian (ru) | 97.1 | 0.147 | 95.9 | 0.414 |
| Japanese (ja) | 97.7 | 0.013 | 96.6 | 0.200 |
| Chinese (zh) | 98.0 | 0.043 | 99.0 | 0.100 |
| Arabic (ar) | 99.0 | 0.245 | 98.8 | 0.376 |
| Turkish (tr) | 98.4 | 0.133 | 95.1 | 0.614 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 57.4 |
| thresholds tuned by us | 25,407 | 79 | 44.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| aze | 0.0 | 0.0 |
| azj | 0.0 | 0.0 |
| bak | 0.0 | 0.0 |
| ext | 14.3 | 0.0 |
| fro | 0.0 | 2.6 |
| grc | 0.0 | 0.0 |
| ltg | 21.1 | 0.0 |
| pcm | 0.0 | 0.0 |
| tuk | 0.0 | 0.0 |
| ukr | 0.0 | 0.0 |
| wuu | 0.2 | 0.0 |
| tat | 2.0 | 0.4 |
| crh | 1.0 | 1.0 |
| fry | 1.8 | 1.6 |
| oci | 1.8 | 6.6 |
| lij | 2.0 | 12.9 |
| yue | 5.9 | 2.1 |
| arg | 2.4 | 4.8 |
| ind | 23.0 | 2.4 |
| vec | 2.4 | 6.8 |
| msa | 9.2 | 2.6 |
| zsm | 8.5 | 2.9 |
| uzb | 6.8 | 3.0 |
| afr | 8.0 | 4.5 |
| heb | 22.0 | 7.4 |
| amh | 42.8 | 7.6 |
| gcf | 8.3 | 16.7 |
| bre | 11.6 | 8.4 |
| tgl | 94.4 | 11.8 |
| rcf | 12.5 | 18.0 |
| fas | 99.0 | 13.2 |
| fil | 94.8 | 13.8 |
| gla | 24.4 | 14.6 |
| gcr | 17.1 | 23.4 |
| jav | 84.8 | 19.0 |
| orm | 90.0 | 21.4 |
| lat | 40.8 | 24.5 |
| guw | 50.0 | 25.0 |
| kan | 99.8 | 29.6 |
| tam | 97.5 | 29.6 |
| acf | 41.6 | 29.8 |
| hau | 88.4 | 35.6 |
| gaz | 90.9 | 36.4 |
| mlg | 84.2 | 44.4 |
| bcl | 94.1 | 45.2 |
| bik | 91.4 | 55.4 |
| hbo | 57.6 | 61.4 |
| kab | 82.8 | 59.5 |
| nyn | 60.0 | 60.0 |
| fuv | 91.7 | 63.9 |
| gug | 67.0 | 75.2 |
| nso | 70.7 | 70.7 |
| zul | 100.0 | 75.0 |
| ibo | 82.7 | 76.2 |
| yor | 83.0 | 80.2 |
| sna | 87.8 | 82.4 |
| tel | 100.0 | 86.8 |
| lug | 91.2 | 87.0 |
| kik | 93.5 | 91.9 |
| sot | 94.2 | 92.6 |
| lin | 92.7 | 94.5 |
| xho | 97.4 | 96.4 |
| urd | 98.0 | 97.1 |
| asm | 99.1 | 97.2 |
| swa | 97.8 | 98.0 |
| swh | 97.8 | 98.6 |
| mal | 99.4 | 98.0 |
| ory | 98.8 | 98.2 |
| tha | 99.6 | 98.8 |
| vie | 99.4 | 98.8 |
| pan | 99.2 | 99.2 |
| guj | 99.8 | 99.4 |
| san | 99.4 | 99.4 |
| ben | 99.6 | 99.6 |
| mar | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
