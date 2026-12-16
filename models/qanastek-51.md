# qanastek-51

[All models](../README.md)

XLM-RoBERTa-base trained on MASSIVE, 51 languages (CC BY 4.0)

Weights: [qanastek/51-languages-classifier](https://huggingface.co/qanastek/51-languages-classifier/tree/966ca1a15a30f218ad48561943f046d809d4ed26)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 75,267 | 88.3 | 99.2 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 75,267 | 89.0 | 99.2 | 6.6 | 0.5 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | 82.3 | 0.035 | 83.1 | 0.051 |
| Dutch (nl) | 88.9 | 0.020 | 89.6 | 0.035 |
| English (en) | 79.5 | 0.032 | 79.9 | 0.042 |
| Finnish (fi) | 87.7 | 0.006 | 88.5 | 0.010 |
| French (fr) | 86.0 | 0.022 | 86.9 | 0.041 |
| German (de) | 87.7 | 0.045 | 88.7 | 0.065 |
| Greek (el) | 91.9 | 0.014 | 92.7 | 0.024 |
| Hungarian (hu) | 90.7 | 0.004 | 91.4 | 0.007 |
| Italian (it) | 85.8 | 0.018 | 86.5 | 0.021 |
| Latvian (lv) | 95.0 | 0.010 | 95.4 | 0.017 |
| Polish (pl) | 89.4 | 0.011 | 90.5 | 0.017 |
| Portuguese (pt) | 85.0 | 0.036 | 85.7 | 0.045 |
| Romanian (ro) | 88.7 | 0.028 | 89.5 | 0.036 |
| Slovenian (sl) | 87.7 | 0.008 | 88.3 | 0.015 |
| Spanish (es) | 85.5 | 0.029 | 86.2 | 0.043 |
| Swedish (sv) | 84.9 | 0.013 | 85.5 | 0.018 |
| Bokmål (nb) | 82.1 | 0.118 | 82.0 | 0.097 |
| Russian (ru) | 87.1 | 0.000 | 88.1 | 0.004 |
| Japanese (ja) | 94.8 | 0.006 | 95.7 | 0.013 |
| Chinese (zh) | 93.3 | 0.007 | 93.8 | 0.027 |
| Korean (ko) | 91.8 | 0.001 | 92.8 | 0.001 |
| Arabic (ar) | 90.2 | 0.039 | 90.8 | 0.066 |
| Turkish (tr) | 87.8 | 0.003 | 88.9 | 0.003 |
| Icelandic (is) | 95.4 | 0.007 | 95.8 | 0.011 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 77.8 |
| thresholds tuned by us | 39,800 | 189 | 75.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arg_Latn | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| ast_Latn | 0.0 | 0.0 |
| bos_Latn | 0.0 | 0.0 |
| ccp_Cakm | 0.0 | 0.0 |
| frp_Latn_savo1253 | 0.0 | 0.0 |
| glg_Latn | 0.0 | 0.0 |
| ltg_Latn | 0.0 | 0.0 |
| mkd_Cyrl | 1.5 | 0.0 |
| mni_Mtei | 0.0 | 0.0 |
| nqo_Nkoo | 0.0 | 0.0 |
| oci_Latn | 0.0 | 0.0 |
| sat_Olck | 0.0 | 0.0 |
| srp_Cyrl | 0.0 | 0.0 |
| ukr_Cyrl | 0.0 | 0.0 |
| yue_Hant | 0.0 | 0.0 |
| zgh_Tfng | 0.0 | 0.0 |
| ace_Arab | 0.5 | 0.5 |
| bel_Cyrl | 1.0 | 0.5 |
| fao_Latn | 0.5 | 0.5 |
| lij_Latn | 1.5 | 0.5 |
| min_Arab | 0.5 | 0.5 |
| szl_Latn | 0.5 | 0.5 |
| bjn_Arab | 1.5 | 1.5 |
| oci_Latn_aran1260 | 1.5 | 1.5 |
| srd_Latn | 2.5 | 1.5 |
| vec_Latn | 4.5 | 1.5 |
| taq_Tfng | 18.5 | 2.5 |
| ltz_Latn | 4.5 | 3.0 |
| scn_Latn | 4.5 | 4.0 |
| knc_Arab | 6.0 | 4.5 |
| fur_Latn | 10.5 | 7.5 |
| lmo_Latn_east2276 | 12.0 | 7.5 |
| mri_Latn | 12.0 | 8.5 |
| myv_Cyrl | 14.0 | 9.0 |
| kea_Latn | 21.5 | 13.5 |
| lmo_Latn | 21.0 | 14.0 |
| eus_Latn | 76.0 | 19.0 |
| lld_Latn | 28.5 | 21.5 |
| pap_Latn | 37.5 | 27.5 |
| lld_Latn_gard1241 | 38.5 | 32.5 |
| smo_Latn | 42.0 | 32.5 |
| uig_Arab | 65.5 | 33.0 |
| lim_Latn | 42.5 | 39.0 |
| crh_Latn | 47.0 | 40.5 |
| gug_Latn | 54.0 | 47.0 |
| epo_Latn | 78.0 | 54.5 |
| kaz_Cyrl | 93.0 | 56.5 |
| chv_Cyrl | 78.0 | 60.5 |
| mfe_Latn | 63.0 | 62.0 |
| bod_Tibt | 91.5 | 71.5 |
| mhr_Cyrl | 86.0 | 74.0 |
| lao_Laoo | 94.5 | 74.5 |
| nso_Latn | 80.0 | 76.0 |
| hat_Latn | 86.0 | 77.0 |
| tuk_Latn | 84.0 | 79.0 |
| ewe_Latn | 91.0 | 82.5 |
| kab_Latn | 92.0 | 83.5 |
| dyu_Latn | 92.5 | 84.5 |
| kmr_Latn | 93.0 | 85.5 |
| taq_Latn | 93.5 | 86.5 |
| bug_Latn | 90.0 | 89.5 |
| fuv_Latn | 92.5 | 89.5 |
| sag_Latn | 92.5 | 89.5 |
| wol_Latn | 94.0 | 90.5 |
| ayr_Latn | 96.0 | 94.0 |
| kaa_Latn | 97.0 | 94.0 |
| dik_Latn | 97.5 | 94.5 |
| tsn_Latn | 97.0 | 95.0 |
| fon_Latn | 97.5 | 95.5 |
| luo_Latn | 98.0 | 95.5 |
| gaz_Latn | 97.0 | 96.0 |
| sot_Latn | 98.0 | 96.0 |
| yor_Latn | 97.5 | 96.0 |
| ckb_Arab | 100.0 | 96.5 |
| hau_Latn | 99.0 | 96.5 |
| pag_Latn | 98.5 | 96.5 |
| mos_Latn | 99.0 | 97.0 |
| som_Latn | 100.0 | 97.0 |
| ilo_Latn | 99.0 | 97.5 |
| dzo_Tibt | 99.0 | 98.0 |
| lus_Latn | 99.5 | 98.0 |
| tpi_Latn | 99.5 | 98.0 |
| twi_Latn_akua1239 | 98.5 | 98.0 |
| kir_Cyrl | 100.0 | 98.5 |
| ydd_Hebr | 100.0 | 98.5 |
| ace_Latn | 99.5 | 99.0 |
| bam_Latn | 100.0 | 99.0 |
| kjh_Cyrl | 99.5 | 99.0 |
| knc_Latn | 100.0 | 99.0 |
| lug_Latn | 100.0 | 99.0 |
| quy_Latn | 99.0 | 99.0 |
| sin_Sinh | 100.0 | 99.0 |
| tat_Cyrl | 99.5 | 99.0 |
| tgk_Cyrl | 99.0 | 99.0 |
| twi_Latn_asan1239 | 100.0 | 99.0 |
| azb_Arab | 99.5 | 99.5 |
| azj_Latn | 99.5 | 99.5 |
| cjk_Latn | 100.0 | 99.5 |
| fij_Latn | 99.5 | 99.5 |
| ibo_Latn | 100.0 | 99.5 |
| ktu_Latn | 99.5 | 99.5 |
| lua_Latn | 99.5 | 99.5 |
| sna_Latn | 99.5 | 99.5 |
| ssw_Latn | 99.5 | 99.5 |
| tso_Latn | 100.0 | 99.5 |
| tyv_Cyrl | 100.0 | 99.5 |
| war_Latn | 100.0 | 99.5 |
| afr_Latn | 100.0 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| arb_Latn | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bem_Latn | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| ind_Latn | 100.0 | 100.0 |
| jav_Latn | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kam_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kbp_Latn | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khk_Mong | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| kik_Latn | 100.0 | 100.0 |
| kin_Latn | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| min_Latn | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| nya_Latn_MZ | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| run_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| umb_Latn | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| vmw_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 26,312 | 99.9 | 99.9 | – | – | – | – |
| thresholds tuned by us | 26,312 | 99.9 | 99.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | 98.5 | 0.075 | 98.7 | 0.083 |
| Dutch (nl) | 100.0 | 0.000 | 100.0 | 0.000 |
| English (en) | 100.0 | 0.000 | 100.0 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 100.0 | 0.000 |
| French (fr) | 100.0 | 0.000 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.004 |
| Slovenian (sl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Spanish (es) | 100.0 | 0.000 | 100.0 | 0.004 |
| Swedish (sv) | 99.9 | 0.012 | 99.8 | 0.020 |
| Bokmål (nb) | 99.2 | 0.041 | 99.2 | 0.033 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Icelandic (is) | 100.0 | 0.004 | 99.9 | 0.008 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,477 | 2 | 0.0 |
| thresholds tuned by us | 2,477 | 2 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 0.0 | 0.0 |
| SRB | 0.0 | 0.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 9,994 | 95.7 | 94.2 | – | – | – | – |
| thresholds tuned by us | 9,994 | 95.7 | 94.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | 93.8 | 1.526 | 94.0 | 1.937 |
| Dutch (nl) | – | 0.050 | – | 0.080 |
| English (en) | – | 0.080 | – | 0.110 |
| Finnish (fi) | – | 0.120 | – | 0.170 |
| French (fr) | – | 0.210 | – | 0.290 |
| German (de) | – | 0.290 | – | 0.400 |
| Greek (el) | – | 0.000 | – | 0.010 |
| Hungarian (hu) | – | 0.060 | – | 0.060 |
| Italian (it) | – | 0.140 | – | 0.180 |
| Latvian (lv) | – | 0.020 | – | 0.090 |
| Polish (pl) | – | 0.030 | – | 0.050 |
| Portuguese (pt) | – | 0.050 | – | 0.100 |
| Romanian (ro) | – | 0.100 | – | 0.190 |
| Slovenian (sl) | – | 0.040 | – | 0.070 |
| Spanish (es) | – | 0.901 | – | 1.031 |
| Swedish (sv) | 95.9 | 0.320 | 95.8 | 0.507 |
| Bokmål (nb) | 94.7 | 1.510 | 94.6 | 1.296 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.020 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.120 | – | 0.150 |
| Turkish (tr) | – | 0.030 | – | 0.060 |
| Icelandic (is) | 98.4 | 0.214 | 98.2 | 0.335 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 0.9 |
| thresholds tuned by us | 2,444 | 1 | 0.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 0.9 | 0.7 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 9,228 | 93.7 | 97.3 | – | – | – | – |
| thresholds tuned by us | 9,228 | 92.9 | 97.1 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | – | 0.033 | – | 0.043 |
| Dutch (nl) | 98.0 | 0.126 | 96.9 | 0.275 |
| English (en) | 91.5 | 0.229 | 92.5 | 0.286 |
| Finnish (fi) | 99.2 | 0.023 | 98.9 | 0.069 |
| French (fr) | 97.2 | 0.137 | 96.6 | 0.252 |
| German (de) | 96.2 | 0.206 | 95.1 | 0.355 |
| Greek (el) | 76.9 | 0.011 | 66.7 | 0.033 |
| Hungarian (hu) | – | 0.065 | – | 0.065 |
| Italian (it) | 97.0 | 0.092 | 96.8 | 0.137 |
| Latvian (lv) | 99.3 | 0.048 | 99.2 | 0.083 |
| Polish (pl) | 50.0 | 0.022 | 50.0 | 0.022 |
| Portuguese (pt) | 97.6 | 0.115 | 97.1 | 0.172 |
| Romanian (ro) | – | 0.076 | – | 0.184 |
| Slovenian (sl) | – | 0.043 | – | 0.054 |
| Spanish (es) | 96.3 | 0.046 | 96.4 | 0.103 |
| Swedish (sv) | – | 0.033 | – | 0.065 |
| Bokmål (nb) | – | 0.033 | – | 0.022 |
| Russian (ru) | 99.7 | 0.000 | 99.5 | 0.023 |
| Japanese (ja) | 97.6 | 0.069 | 97.5 | 0.092 |
| Chinese (zh) | 99.4 | 0.097 | 98.9 | 0.231 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.0 | 0.299 | 98.6 | 0.531 |
| Turkish (tr) | 98.4 | 0.023 | 98.4 | 0.034 |
| Icelandic (is) | – | 0.022 | – | 0.022 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 76.0 |
| thresholds tuned by us | 25,407 | 79 | 73.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fro | 0.0 | 0.0 |
| grc | 0.0 | 0.0 |
| ltg | 0.0 | 0.0 |
| ukr | 0.0 | 0.0 |
| wuu | 0.0 | 0.0 |
| arg | 1.0 | 0.6 |
| lij | 4.8 | 0.7 |
| yue | 2.1 | 1.2 |
| vec | 3.6 | 2.0 |
| oci | 4.4 | 2.8 |
| lat | 10.2 | 4.1 |
| gcf | 20.8 | 8.3 |
| rcf | 15.0 | 9.2 |
| ext | 14.3 | 14.3 |
| gcr | 34.2 | 18.0 |
| acf | 40.4 | 27.6 |
| fry | 30.8 | 27.8 |
| pcm | 50.0 | 50.0 |
| crh | 63.2 | 56.5 |
| nyn | 80.0 | 60.0 |
| gug | 71.6 | 60.8 |
| nso | 68.7 | 65.7 |
| guw | 75.0 | 75.0 |
| bre | 80.8 | 76.6 |
| tuk | 86.4 | 77.3 |
| fuv | 83.3 | 77.8 |
| kab | 92.2 | 83.6 |
| sot | 90.4 | 85.4 |
| bak | 91.3 | 87.0 |
| hau | 91.8 | 87.4 |
| afr | 90.9 | 87.5 |
| ibo | 92.9 | 89.9 |
| yor | 91.8 | 90.2 |
| gla | 92.2 | 90.4 |
| gaz | 90.9 | 90.9 |
| mlg | 94.2 | 91.2 |
| sna | 93.4 | 91.2 |
| tat | 93.2 | 91.2 |
| orm | 94.2 | 92.2 |
| uzb | 94.8 | 92.8 |
| bik | 95.6 | 95.6 |
| jav | 96.6 | 95.8 |
| lug | 97.2 | 96.6 |
| kik | 96.8 | 96.8 |
| urd | 97.5 | 97.1 |
| bcl | 98.2 | 97.8 |
| swh | 98.0 | 97.8 |
| lin | 98.2 | 98.2 |
| heb | 98.8 | 98.2 |
| azj | 99.0 | 98.4 |
| ind | 99.0 | 98.4 |
| tgl | 98.8 | 98.4 |
| msa | 99.4 | 98.8 |
| ory | 99.4 | 98.8 |
| tha | 99.0 | 98.8 |
| vie | 99.0 | 98.8 |
| swa | 99.2 | 99.0 |
| asm | 99.1 | 99.1 |
| mal | 99.4 | 99.4 |
| pan | 99.6 | 99.4 |
| zsm | 99.7 | 99.4 |
| ben | 99.6 | 99.6 |
| fas | 99.6 | 99.6 |
| guj | 99.8 | 99.6 |
| kan | 99.6 | 99.6 |
| tel | 100.0 | 99.6 |
| hbo | 100.0 | 99.8 |
| mar | 99.8 | 99.8 |
| san | 99.8 | 99.8 |
| xho | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| amh | 100.0 | 100.0 |
| aze | 100.0 | 100.0 |
| fil | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
