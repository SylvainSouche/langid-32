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
| fixed rule | 75,267 | 88.2 | 99.2 | 0.0 | 0.0 | 0.0 | 0.0 |
| best label | 75,267 | 88.3 | 99.2 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | 82.2 | 0.034 | 82.3 | 0.035 |
| Dutch (nl) | 88.9 | 0.015 | 88.9 | 0.020 |
| English (en) | 79.4 | 0.031 | 79.5 | 0.032 |
| Finnish (fi) | 87.6 | 0.004 | 87.7 | 0.006 |
| French (fr) | 85.7 | 0.022 | 86.0 | 0.022 |
| German (de) | 87.6 | 0.041 | 87.7 | 0.045 |
| Greek (el) | 91.8 | 0.010 | 91.9 | 0.014 |
| Hungarian (hu) | 90.5 | 0.004 | 90.7 | 0.004 |
| Italian (it) | 85.7 | 0.018 | 85.8 | 0.018 |
| Latvian (lv) | 94.9 | 0.008 | 95.0 | 0.010 |
| Polish (pl) | 89.3 | 0.011 | 89.4 | 0.011 |
| Portuguese (pt) | 85.0 | 0.034 | 85.0 | 0.036 |
| Romanian (ro) | 88.7 | 0.021 | 88.7 | 0.028 |
| Slovenian (sl) | 87.5 | 0.008 | 87.7 | 0.008 |
| Spanish (es) | 85.4 | 0.027 | 85.5 | 0.029 |
| Swedish (sv) | 84.8 | 0.007 | 84.9 | 0.013 |
| Bokmål (nb) | 82.0 | 0.112 | 82.1 | 0.118 |
| Russian (ru) | 86.9 | 0.000 | 87.1 | 0.000 |
| Japanese (ja) | 94.7 | 0.006 | 94.8 | 0.006 |
| Chinese (zh) | 93.2 | 0.006 | 93.3 | 0.007 |
| Korean (ko) | 91.5 | 0.001 | 91.8 | 0.001 |
| Arabic (ar) | 90.1 | 0.035 | 90.2 | 0.039 |
| Turkish (tr) | 87.7 | 0.001 | 87.8 | 0.003 |
| Icelandic (is) | 95.3 | 0.007 | 95.4 | 0.007 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 78.6 |
| best label | 39,800 | 189 | 77.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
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
| frp_Latn_savo1253 | 0.5 | 0.0 |
| glg_Latn | 1.0 | 0.0 |
| ltg_Latn | 0.0 | 0.0 |
| mni_Mtei | 0.5 | 0.0 |
| nqo_Nkoo | 0.0 | 0.0 |
| oci_Latn | 2.5 | 0.0 |
| sat_Olck | 0.0 | 0.0 |
| srp_Cyrl | 0.0 | 0.0 |
| ukr_Cyrl | 1.5 | 0.0 |
| yue_Hant | 0.0 | 0.0 |
| zgh_Tfng | 0.0 | 0.0 |
| ace_Arab | 0.5 | 0.5 |
| fao_Latn | 0.5 | 0.5 |
| min_Arab | 0.5 | 0.5 |
| szl_Latn | 0.5 | 0.5 |
| bel_Cyrl | 1.0 | 1.0 |
| bjn_Arab | 1.5 | 1.5 |
| lij_Latn | 2.0 | 1.5 |
| mkd_Cyrl | 18.5 | 1.5 |
| oci_Latn_aran1260 | 3.0 | 1.5 |
| srd_Latn | 7.0 | 2.5 |
| ltz_Latn | 5.0 | 4.5 |
| scn_Latn | 5.0 | 4.5 |
| vec_Latn | 6.0 | 4.5 |
| knc_Arab | 7.0 | 6.0 |
| fur_Latn | 12.5 | 10.5 |
| lmo_Latn_east2276 | 13.0 | 12.0 |
| mri_Latn | 13.0 | 12.0 |
| myv_Cyrl | 14.0 | 14.0 |
| taq_Tfng | 36.5 | 18.5 |
| lmo_Latn | 22.5 | 21.0 |
| kea_Latn | 27.0 | 21.5 |
| lld_Latn | 35.5 | 28.5 |
| pap_Latn | 41.0 | 37.5 |
| lld_Latn_gard1241 | 42.5 | 38.5 |
| smo_Latn | 45.0 | 42.0 |
| lim_Latn | 43.0 | 42.5 |
| crh_Latn | 49.5 | 47.0 |
| gug_Latn | 58.5 | 54.0 |
| mfe_Latn | 68.0 | 63.0 |
| uig_Arab | 76.0 | 65.5 |
| eus_Latn | 90.0 | 76.0 |
| chv_Cyrl | 81.0 | 78.0 |
| epo_Latn | 81.0 | 78.0 |
| nso_Latn | 81.5 | 80.0 |
| tuk_Latn | 84.5 | 84.0 |
| hat_Latn | 86.5 | 86.0 |
| mhr_Cyrl | 87.0 | 86.0 |
| bug_Latn | 91.0 | 90.0 |
| ewe_Latn | 93.0 | 91.0 |
| bod_Tibt | 93.5 | 91.5 |
| kab_Latn | 94.5 | 92.0 |
| dyu_Latn | 93.5 | 92.5 |
| fuv_Latn | 95.0 | 92.5 |
| sag_Latn | 93.0 | 92.5 |
| kaz_Cyrl | 96.0 | 93.0 |
| kmr_Latn | 96.0 | 93.0 |
| taq_Latn | 95.0 | 93.5 |
| wol_Latn | 96.0 | 94.0 |
| lao_Laoo | 99.0 | 94.5 |
| ayr_Latn | 97.0 | 96.0 |
| gaz_Latn | 97.0 | 97.0 |
| kaa_Latn | 97.0 | 97.0 |
| tsn_Latn | 98.5 | 97.0 |
| dik_Latn | 97.5 | 97.5 |
| fon_Latn | 98.5 | 97.5 |
| yor_Latn | 97.5 | 97.5 |
| luo_Latn | 98.0 | 98.0 |
| sot_Latn | 98.0 | 98.0 |
| pag_Latn | 98.5 | 98.5 |
| twi_Latn_akua1239 | 99.0 | 98.5 |
| dzo_Tibt | 99.5 | 99.0 |
| hau_Latn | 99.5 | 99.0 |
| ilo_Latn | 99.5 | 99.0 |
| mos_Latn | 99.5 | 99.0 |
| quy_Latn | 99.0 | 99.0 |
| tgk_Cyrl | 99.0 | 99.0 |
| ace_Latn | 99.5 | 99.5 |
| azb_Arab | 99.5 | 99.5 |
| azj_Latn | 99.5 | 99.5 |
| fij_Latn | 99.5 | 99.5 |
| kjh_Cyrl | 99.5 | 99.5 |
| ktu_Latn | 99.5 | 99.5 |
| lua_Latn | 99.5 | 99.5 |
| lus_Latn | 100.0 | 99.5 |
| sna_Latn | 99.5 | 99.5 |
| ssw_Latn | 99.5 | 99.5 |
| tat_Cyrl | 99.5 | 99.5 |
| tpi_Latn | 100.0 | 99.5 |
| afr_Latn | 100.0 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| arb_Latn | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bam_Latn | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bem_Latn | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| cjk_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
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
| ibo_Latn | 100.0 | 100.0 |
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
| kir_Cyrl | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| knc_Latn | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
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
| sin_Sinh | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tso_Latn | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| twi_Latn_asan1239 | 100.0 | 100.0 |
| tyv_Cyrl | 100.0 | 100.0 |
| umb_Latn | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| vmw_Latn | 100.0 | 100.0 |
| war_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 26,312 | 99.9 | 99.9 | – | – | – | – |
| best label | 26,312 | 99.9 | 99.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | 98.5 | 0.075 | 98.5 | 0.075 |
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
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovenian (sl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Spanish (es) | 100.0 | 0.000 | 100.0 | 0.000 |
| Swedish (sv) | 99.9 | 0.012 | 99.9 | 0.012 |
| Bokmål (nb) | 99.2 | 0.037 | 99.2 | 0.041 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Icelandic (is) | 100.0 | 0.004 | 100.0 | 0.004 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,477 | 2 | 0.0 |
| best label | 2,477 | 2 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 0.0 | 0.0 |
| SRB | 0.0 | 0.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 95.6 | 93.9 | – | – | – | – |
| best label | 9,994 | 95.7 | 94.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | 93.7 | 1.472 | 93.8 | 1.526 |
| Dutch (nl) | – | 0.050 | – | 0.050 |
| English (en) | – | 0.070 | – | 0.080 |
| Finnish (fi) | – | 0.110 | – | 0.120 |
| French (fr) | – | 0.170 | – | 0.210 |
| German (de) | – | 0.260 | – | 0.290 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.050 | – | 0.060 |
| Italian (it) | – | 0.140 | – | 0.140 |
| Latvian (lv) | – | 0.020 | – | 0.020 |
| Polish (pl) | – | 0.020 | – | 0.030 |
| Portuguese (pt) | – | 0.040 | – | 0.050 |
| Romanian (ro) | – | 0.090 | – | 0.100 |
| Slovenian (sl) | – | 0.040 | – | 0.040 |
| Spanish (es) | – | 0.860 | – | 0.901 |
| Swedish (sv) | 95.6 | 0.280 | 95.9 | 0.320 |
| Bokmål (nb) | 94.6 | 1.443 | 94.7 | 1.510 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.100 | – | 0.120 |
| Turkish (tr) | – | 0.030 | – | 0.030 |
| Icelandic (is) | 98.4 | 0.214 | 98.4 | 0.214 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 2.4 |
| best label | 2,444 | 1 | 0.9 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 2.4 | 0.9 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 24 languages among ours: da, nl, en, fi, fr, de, el, hu, it, lv, pl, pt, ro, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,228 | 94.2 | 97.2 | – | – | – | – |
| best label | 9,228 | 93.7 | 97.3 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Danish (da) | – | 0.033 | – | 0.033 |
| Dutch (nl) | 98.4 | 0.080 | 98.0 | 0.126 |
| English (en) | 91.3 | 0.206 | 91.5 | 0.229 |
| Finnish (fi) | 99.3 | 0.011 | 99.2 | 0.023 |
| French (fr) | 97.1 | 0.137 | 97.2 | 0.137 |
| German (de) | 96.8 | 0.137 | 96.2 | 0.206 |
| Greek (el) | 83.3 | 0.000 | 76.9 | 0.011 |
| Hungarian (hu) | – | 0.054 | – | 0.065 |
| Italian (it) | 97.0 | 0.092 | 97.0 | 0.092 |
| Latvian (lv) | 99.4 | 0.024 | 99.3 | 0.048 |
| Polish (pl) | 50.0 | 0.022 | 50.0 | 0.022 |
| Portuguese (pt) | 97.7 | 0.092 | 97.6 | 0.115 |
| Romanian (ro) | – | 0.043 | – | 0.076 |
| Slovenian (sl) | – | 0.043 | – | 0.043 |
| Spanish (es) | 96.0 | 0.046 | 96.3 | 0.046 |
| Swedish (sv) | – | 0.033 | – | 0.033 |
| Bokmål (nb) | – | 0.033 | – | 0.033 |
| Russian (ru) | 99.7 | 0.000 | 99.7 | 0.000 |
| Japanese (ja) | 97.8 | 0.046 | 97.6 | 0.069 |
| Chinese (zh) | 99.4 | 0.085 | 99.4 | 0.097 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.1 | 0.272 | 99.0 | 0.299 |
| Turkish (tr) | 98.5 | 0.011 | 98.4 | 0.023 |
| Icelandic (is) | – | 0.022 | – | 0.022 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 77.1 |
| best label | 25,407 | 79 | 76.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fro | 0.0 | 0.0 |
| grc | 0.0 | 0.0 |
| ltg | 2.6 | 0.0 |
| ukr | 0.0 | 0.0 |
| wuu | 0.0 | 0.0 |
| arg | 1.8 | 1.0 |
| yue | 3.1 | 2.1 |
| vec | 5.2 | 3.6 |
| oci | 6.8 | 4.4 |
| lij | 6.8 | 4.8 |
| lat | 49.0 | 10.2 |
| ext | 14.3 | 14.3 |
| rcf | 19.2 | 15.0 |
| gcf | 25.0 | 20.8 |
| fry | 32.6 | 30.8 |
| gcr | 39.6 | 34.2 |
| acf | 43.8 | 40.4 |
| pcm | 50.0 | 50.0 |
| crh | 63.9 | 63.2 |
| nso | 68.7 | 68.7 |
| gug | 75.2 | 71.6 |
| guw | 75.0 | 75.0 |
| nyn | 80.0 | 80.0 |
| bre | 82.4 | 80.8 |
| fuv | 83.3 | 83.3 |
| tuk | 86.4 | 86.4 |
| sot | 91.4 | 90.4 |
| afr | 90.9 | 90.9 |
| gaz | 90.9 | 90.9 |
| bak | 93.5 | 91.3 |
| hau | 93.4 | 91.8 |
| yor | 92.2 | 91.8 |
| gla | 93.0 | 92.2 |
| kab | 94.0 | 92.2 |
| ibo | 94.0 | 92.9 |
| tat | 94.0 | 93.2 |
| sna | 93.8 | 93.4 |
| mlg | 95.4 | 94.2 |
| orm | 94.4 | 94.2 |
| uzb | 95.8 | 94.8 |
| bik | 96.0 | 95.6 |
| jav | 97.2 | 96.6 |
| kik | 96.8 | 96.8 |
| lug | 97.8 | 97.2 |
| urd | 97.5 | 97.5 |
| swh | 98.0 | 98.0 |
| bcl | 98.2 | 98.2 |
| lin | 98.2 | 98.2 |
| heb | 99.2 | 98.8 |
| tgl | 99.0 | 98.8 |
| azj | 99.0 | 99.0 |
| ind | 99.6 | 99.0 |
| tha | 99.4 | 99.0 |
| vie | 99.4 | 99.0 |
| asm | 99.1 | 99.1 |
| swa | 99.2 | 99.2 |
| mal | 99.4 | 99.4 |
| msa | 99.4 | 99.4 |
| ory | 99.4 | 99.4 |
| ben | 99.8 | 99.6 |
| fas | 99.6 | 99.6 |
| kan | 99.6 | 99.6 |
| pan | 99.6 | 99.6 |
| zsm | 99.7 | 99.7 |
| guj | 100.0 | 99.8 |
| mar | 99.8 | 99.8 |
| san | 99.8 | 99.8 |
| xho | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| amh | 100.0 | 100.0 |
| aze | 100.0 | 100.0 |
| fil | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| tel | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
