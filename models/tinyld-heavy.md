# TinyLD heavy

[All models](../README.md)

TinyLD's largest profile, 62 languages, 2.1 MB (MIT).

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 96,359 | 71.0 | 87.2 | 0.8 | 0.0 | 0.0 | 0.0 |
| best label | 96,359 | 79.3 | 92.6 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 66.8 | 0.001 | 73.3 | 0.003 |
| Czech (cs) | 72.3 | 0.303 | 79.6 | 0.485 |
| Danish (da) | 60.9 | 0.417 | 71.5 | 0.705 |
| Dutch (nl) | 70.9 | 0.063 | 82.1 | 0.123 |
| English (en) | 65.2 | 0.356 | 75.4 | 0.640 |
| Estonian (et) | 66.2 | 0.006 | 76.5 | 0.018 |
| Finnish (fi) | 73.3 | 0.251 | 80.9 | 0.415 |
| French (fr) | 73.3 | 0.106 | 83.2 | 0.202 |
| German (de) | 74.0 | 0.263 | 83.1 | 0.392 |
| Greek (el) | 79.4 | 0.028 | 84.7 | 0.048 |
| Hungarian (hu) | 77.0 | 0.110 | 84.5 | 0.181 |
| Irish (ga) | 67.1 | 0.025 | 77.0 | 0.041 |
| Italian (it) | 69.4 | 0.053 | 81.6 | 0.119 |
| Latvian (lv) | 75.7 | 0.011 | 83.8 | 0.038 |
| Lithuanian (lt) | 77.6 | 0.073 | 85.3 | 0.133 |
| Polish (pl) | 81.1 | 0.058 | 88.3 | 0.112 |
| Portuguese (pt) | 66.5 | 0.458 | 75.9 | 0.644 |
| Romanian (ro) | 75.3 | 0.062 | 82.8 | 0.098 |
| Slovak (sk) | 49.7 | 0.061 | 60.2 | 0.107 |
| Spanish (es) | 68.4 | 0.167 | 80.4 | 0.306 |
| Swedish (sv) | 68.0 | 0.196 | 76.8 | 0.302 |
| Bokmål (nb) | 45.5 | 0.042 | 62.7 | 0.141 |
| Russian (ru) | 73.5 | 0.086 | 77.3 | 0.234 |
| Japanese (ja) | 75.8 | 0.018 | 79.4 | 0.034 |
| Chinese (zh) | 73.1 | 0.004 | 76.7 | 0.004 |
| Korean (ko) | 75.1 | 0.000 | 78.8 | 0.000 |
| Arabic (ar) | 80.8 | 0.001 | 85.4 | 0.003 |
| Turkish (tr) | 77.1 | 0.029 | 86.1 | 0.054 |
| Icelandic (is) | 78.8 | 0.090 | 86.8 | 0.153 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 79.3 |
| best label | 39,800 | 189 | 71.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| yue_Hant | 8.5 | 0.0 |
| acm_Arab | 0.5 | 0.5 |
| apc_Arab_nort3139 | 0.5 | 0.5 |
| ars_Arab | 0.5 | 0.5 |
| fao_Latn | 5.5 | 1.0 |
| knc_Arab | 2.0 | 2.0 |
| glg_Latn | 28.5 | 3.5 |
| arg_Latn | 29.0 | 4.0 |
| bjn_Arab | 4.0 | 4.0 |
| lld_Latn | 29.0 | 4.5 |
| frp_Latn_savo1253 | 17.5 | 6.0 |
| oci_Latn_aran1260 | 31.5 | 7.0 |
| ltg_Latn | 27.0 | 7.5 |
| fur_Latn | 38.0 | 9.5 |
| lim_Latn | 37.5 | 10.0 |
| oci_Latn | 28.0 | 10.5 |
| ltz_Latn | 40.5 | 12.0 |
| ace_Arab | 16.5 | 14.0 |
| als_Latn | 32.5 | 14.5 |
| hat_Latn | 33.5 | 14.5 |
| pap_Latn | 49.0 | 14.5 |
| ast_Latn | 38.5 | 16.5 |
| wol_Latn | 39.5 | 16.5 |
| min_Arab | 18.5 | 17.0 |
| vec_Latn | 31.5 | 17.0 |
| lij_Latn | 43.0 | 19.0 |
| lld_Latn_gard1241 | 45.0 | 22.0 |
| szl_Latn | 33.0 | 22.0 |
| kea_Latn | 53.0 | 23.0 |
| tpi_Latn | 51.0 | 25.5 |
| smo_Latn | 45.5 | 27.0 |
| nso_Latn | 54.0 | 31.5 |
| afr_Latn | 50.0 | 32.0 |
| dyu_Latn | 52.0 | 32.0 |
| mfe_Latn | 69.0 | 32.5 |
| kmr_Latn | 47.5 | 33.5 |
| srd_Latn | 52.0 | 33.5 |
| azj_Latn | 42.0 | 34.0 |
| cym_Latn | 57.5 | 35.5 |
| lus_Latn | 59.0 | 35.5 |
| lmo_Latn_east2276 | 49.5 | 36.5 |
| lmo_Latn | 52.0 | 37.0 |
| sag_Latn | 54.5 | 38.5 |
| eus_Latn | 70.5 | 43.5 |
| luo_Latn | 66.5 | 44.0 |
| mri_Latn | 57.5 | 44.0 |
| scn_Latn | 60.5 | 44.0 |
| fuv_Latn | 64.0 | 45.0 |
| fij_Latn | 68.5 | 47.5 |
| ewe_Latn | 65.5 | 49.0 |
| snd_Arab | 51.5 | 50.0 |
| gla_Latn | 64.0 | 51.0 |
| ace_Latn | 65.5 | 52.0 |
| sun_Latn | 67.5 | 52.0 |
| chv_Cyrl | 77.5 | 54.0 |
| bug_Latn | 71.0 | 55.5 |
| sna_Latn | 70.0 | 55.5 |
| ssw_Latn | 67.5 | 55.5 |
| zul_Latn | 72.0 | 58.5 |
| arb_Latn | 70.5 | 59.0 |
| tso_Latn | 73.0 | 59.0 |
| som_Latn | 75.0 | 59.5 |
| gaz_Latn | 77.5 | 61.0 |
| crh_Latn | 70.5 | 62.5 |
| quy_Latn | 78.0 | 62.5 |
| sot_Latn | 77.0 | 62.5 |
| hau_Latn | 74.0 | 63.5 |
| tso_Latn_MZ | 80.5 | 64.0 |
| cjk_Latn | 82.0 | 66.0 |
| kac_Latn | 78.0 | 66.0 |
| gug_Latn | 81.0 | 67.5 |
| swh_Latn | 77.5 | 67.5 |
| lin_Latn | 78.0 | 68.0 |
| umb_Latn | 79.0 | 68.0 |
| uzn_Latn | 77.5 | 68.0 |
| nya_Latn_MZ | 80.5 | 68.5 |
| knc_Latn | 78.5 | 69.0 |
| myv_Cyrl | 84.0 | 69.5 |
| kam_Latn | 79.5 | 70.5 |
| nya_Latn | 82.5 | 72.0 |
| tgk_Cyrl | 90.5 | 72.0 |
| pag_Latn | 83.5 | 73.0 |
| xho_Latn | 83.5 | 74.0 |
| vmw_Latn | 88.5 | 74.5 |
| lua_Latn | 84.5 | 75.5 |
| lug_Latn | 85.5 | 75.5 |
| seh_Latn_MZ | 84.5 | 75.5 |
| plt_Latn | 86.0 | 76.0 |
| lao_Laoo | 97.5 | 76.5 |
| mhr_Cyrl | 87.5 | 76.5 |
| ayr_Latn | 88.5 | 77.5 |
| min_Latn | 83.5 | 78.0 |
| dik_Latn | 86.5 | 79.0 |
| tsn_Latn | 87.0 | 80.0 |
| bem_Latn | 86.5 | 80.5 |
| kmb_Latn | 88.0 | 80.5 |
| ban_Latn | 90.0 | 81.0 |
| kaa_Latn | 85.0 | 81.0 |
| ktu_Latn | 90.0 | 81.0 |
| jav_Latn | 89.5 | 81.5 |
| mos_Latn | 90.5 | 83.0 |
| tum_Latn | 91.0 | 84.0 |
| ilo_Latn | 91.0 | 84.5 |
| pbt_Arab | 85.5 | 84.5 |
| twi_Latn_asan1239 | 90.5 | 84.5 |
| kin_Latn | 90.5 | 86.0 |
| yor_Latn | 90.5 | 86.0 |
| ceb_Latn | 90.5 | 87.5 |
| ckb_Arab | 90.5 | 88.0 |
| fon_Latn | 93.0 | 88.5 |
| bjn_Latn | 94.0 | 90.0 |
| zsm_Latn | 94.0 | 90.0 |
| khk_Mong | 97.5 | 90.5 |
| taq_Latn | 94.5 | 92.0 |
| war_Latn | 96.0 | 92.0 |
| kir_Cyrl | 97.0 | 93.0 |
| uig_Arab | 95.0 | 93.0 |
| bos_Latn | 95.5 | 93.5 |
| ind_Latn | 94.5 | 93.5 |
| tyv_Cyrl | 96.5 | 93.5 |
| mkd_Cyrl | 95.0 | 94.0 |
| azb_Arab | 96.0 | 94.5 |
| run_Latn | 97.0 | 95.5 |
| khk_Cyrl | 97.0 | 96.0 |
| nqo_Nkoo | 99.5 | 96.0 |
| kjh_Cyrl | 98.0 | 96.5 |
| mni_Mtei | 99.0 | 96.5 |
| prs_Arab | 96.5 | 96.5 |
| tuk_Latn | 96.5 | 96.5 |
| kat_Geor | 100.0 | 97.0 |
| pan_Guru | 100.0 | 97.0 |
| sin_Sinh | 100.0 | 97.0 |
| twi_Latn_akua1239 | 98.5 | 97.0 |
| bod_Tibt | 100.0 | 97.5 |
| ory_Orya | 100.0 | 97.5 |
| sat_Olck | 99.5 | 97.5 |
| ukr_Cyrl | 99.5 | 97.5 |
| epo_Latn | 98.5 | 98.0 |
| fil_Latn | 99.5 | 98.5 |
| kbp_Latn | 98.5 | 98.5 |
| kik_Latn | 99.5 | 98.5 |
| pes_Arab | 98.5 | 98.5 |
| bam_Latn | 99.5 | 99.0 |
| ibo_Latn | 99.5 | 99.0 |
| srp_Cyrl | 99.0 | 99.0 |
| bak_Cyrl | 99.5 | 99.5 |
| kaz_Cyrl | 99.5 | 99.5 |
| tat_Cyrl | 100.0 | 99.5 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ccp_Cakm | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| kab_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 31,372 | 93.1 | 89.6 | – | – | – | – |
| best label | 31,372 | 94.7 | 93.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.3 | 0.003 | 96.5 | 0.003 |
| Czech (cs) | 94.5 | 0.290 | 93.4 | 0.425 |
| Danish (da) | 73.7 | 0.893 | 77.9 | 1.242 |
| Dutch (nl) | 92.1 | 0.046 | 94.3 | 0.099 |
| English (en) | 89.0 | 0.349 | 90.3 | 0.560 |
| Estonian (et) | 86.4 | 0.013 | 90.5 | 0.030 |
| Finnish (fi) | 94.5 | 0.270 | 93.8 | 0.385 |
| French (fr) | 96.8 | 0.072 | 97.9 | 0.099 |
| German (de) | 95.1 | 0.198 | 94.3 | 0.313 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 97.4 | 0.115 | 97.3 | 0.148 |
| Irish (ga) | 89.7 | 0.010 | 92.5 | 0.013 |
| Italian (it) | 94.6 | 0.046 | 97.1 | 0.096 |
| Latvian (lv) | 97.1 | 0.003 | 98.5 | 0.003 |
| Lithuanian (lt) | 98.0 | 0.089 | 97.5 | 0.145 |
| Polish (pl) | 99.2 | 0.040 | 98.6 | 0.089 |
| Portuguese (pt) | 93.4 | 0.076 | 96.9 | 0.112 |
| Romanian (ro) | 99.0 | 0.049 | 98.7 | 0.076 |
| Slovak (sk) | 82.7 | 0.036 | 87.1 | 0.063 |
| Spanish (es) | 90.7 | 0.151 | 95.8 | 0.204 |
| Swedish (sv) | 87.8 | 0.231 | 88.7 | 0.356 |
| Bokmål (nb) | 65.2 | 0.037 | 77.4 | 0.092 |
| Russian (ru) | 97.2 | 0.079 | 97.5 | 0.145 |
| Japanese (ja) | 99.3 | 0.046 | 99.1 | 0.059 |
| Chinese (zh) | 98.1 | 0.000 | 99.4 | 0.000 |
| Korean (ko) | 99.9 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.9 | 0.000 | 99.9 | 0.000 |
| Turkish (tr) | 99.0 | 0.043 | 98.6 | 0.079 |
| Icelandic (is) | 97.7 | 0.115 | 96.7 | 0.204 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,477 | 2 | 96.3 |
| best label | 2,477 | 2 | 94.9 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| SRB | 96.2 | 94.1 |
| BiH | 96.5 | 95.6 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 76.3 | 69.1 | – | – | – | – |
| best label | 9,994 | 79.2 | 73.8 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Czech (cs) | – | 0.640 | – | 0.650 |
| Danish (da) | 67.2 | 8.716 | 72.2 | 9.764 |
| Dutch (nl) | – | 0.650 | – | 0.800 |
| English (en) | – | 2.021 | – | 2.231 |
| Estonian (et) | – | 0.060 | – | 0.090 |
| Finnish (fi) | – | 0.851 | – | 1.051 |
| French (fr) | – | 0.370 | – | 0.660 |
| German (de) | – | 1.451 | – | 1.551 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.290 | – | 0.330 |
| Irish (ga) | – | 0.100 | – | 0.130 |
| Italian (it) | – | 0.260 | – | 0.390 |
| Latvian (lv) | – | 0.040 | – | 0.100 |
| Lithuanian (lt) | – | 0.180 | – | 0.210 |
| Polish (pl) | – | 0.290 | – | 0.360 |
| Portuguese (pt) | – | 0.110 | – | 0.260 |
| Romanian (ro) | – | 0.160 | – | 0.200 |
| Slovak (sk) | – | 0.200 | – | 0.280 |
| Spanish (es) | – | 0.480 | – | 0.760 |
| Swedish (sv) | 79.4 | 2.349 | 80.2 | 2.509 |
| Bokmål (nb) | 62.6 | 0.548 | 68.4 | 1.389 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.150 | – | 0.240 |
| Icelandic (is) | 96.0 | 1.031 | 96.0 | 1.112 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 6.0 |
| best label | 2,444 | 1 | 3.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 6.0 | 3.4 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,336 | 80.4 | 84.3 | – | – | – | – |
| best label | 10,336 | 82.1 | 90.8 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 85.1 | 0.010 | 89.3 | 0.020 |
| Czech (cs) | 93.1 | 0.061 | 94.6 | 0.112 |
| Danish (da) | – | 0.068 | – | 0.213 |
| Dutch (nl) | 88.7 | 0.081 | 92.1 | 0.254 |
| English (en) | 74.7 | 0.732 | 81.1 | 0.986 |
| Estonian (et) | 71.1 | 0.000 | 78.2 | 0.112 |
| Finnish (fi) | 91.8 | 0.264 | 91.6 | 0.569 |
| French (fr) | 86.5 | 0.081 | 91.2 | 0.285 |
| German (de) | 88.1 | 0.132 | 89.6 | 0.346 |
| Greek (el) | 66.7 | 0.029 | 55.6 | 0.058 |
| Hungarian (hu) | – | 0.135 | – | 0.232 |
| Irish (ga) | 0.0 | 0.039 | 0.0 | 0.097 |
| Italian (it) | 81.3 | 0.071 | 89.3 | 0.295 |
| Latvian (lv) | 95.0 | 0.011 | 96.5 | 0.042 |
| Lithuanian (lt) | – | 0.097 | – | 0.232 |
| Polish (pl) | 22.2 | 0.068 | 8.3 | 0.213 |
| Portuguese (pt) | 87.5 | 0.091 | 92.0 | 0.315 |
| Romanian (ro) | – | 0.087 | – | 0.242 |
| Slovak (sk) | – | 0.029 | – | 0.116 |
| Spanish (es) | 79.1 | 0.061 | 89.1 | 0.244 |
| Swedish (sv) | – | 0.048 | – | 0.077 |
| Bokmål (nb) | – | 0.058 | – | 0.135 |
| Russian (ru) | 92.5 | 0.051 | 96.0 | 0.132 |
| Japanese (ja) | 96.8 | 0.061 | 97.2 | 0.071 |
| Chinese (zh) | 95.6 | 0.021 | 98.2 | 0.032 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 98.4 | 0.000 | 98.7 | 0.000 |
| Turkish (tr) | 94.5 | 0.041 | 96.0 | 0.071 |
| Icelandic (is) | – | 0.039 | – | 0.068 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 81.0 |
| best label | 25,407 | 79 | 66.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| ltg | 5.3 | 0.0 |
| pcm | 100.0 | 0.0 |
| wuu | 11.6 | 3.4 |
| yue | 26.8 | 5.7 |
| rcf | 31.2 | 7.5 |
| fro | 64.1 | 7.7 |
| arg | 63.4 | 10.8 |
| gcr | 42.3 | 13.5 |
| fry | 60.4 | 15.0 |
| oci | 44.6 | 15.0 |
| vec | 51.2 | 16.8 |
| gcf | 41.7 | 20.8 |
| lij | 61.2 | 21.8 |
| bre | 61.6 | 23.2 |
| acf | 57.4 | 24.8 |
| ext | 71.4 | 28.6 |
| afr | 58.0 | 29.5 |
| azj | 51.8 | 32.4 |
| aze | 65.5 | 37.9 |
| fuv | 77.8 | 38.9 |
| gla | 63.6 | 41.8 |
| nso | 66.7 | 44.4 |
| guw | 75.0 | 50.0 |
| orm | 65.6 | 51.4 |
| sna | 76.4 | 55.0 |
| jav | 80.8 | 57.2 |
| hau | 82.2 | 59.8 |
| gaz | 90.9 | 63.6 |
| crh | 75.3 | 63.7 |
| gug | 84.8 | 65.2 |
| uzb | 81.8 | 65.4 |
| lug | 80.0 | 70.0 |
| xho | 89.4 | 70.6 |
| sot | 90.8 | 71.6 |
| swa | 85.4 | 74.8 |
| zul | 75.0 | 75.0 |
| swh | 86.8 | 75.2 |
| mlg | 89.6 | 76.8 |
| nyn | 100.0 | 80.0 |
| pan | 98.6 | 81.4 |
| zsm | 90.6 | 83.0 |
| bik | 92.0 | 85.6 |
| tgl | 92.8 | 86.4 |
| fil | 89.7 | 87.9 |
| mal | 99.4 | 88.2 |
| msa | 92.6 | 88.6 |
| ory | 99.4 | 89.0 |
| ind | 95.6 | 90.8 |
| tuk | 90.9 | 90.9 |
| bcl | 97.8 | 91.5 |
| lat | 98.0 | 91.8 |
| yor | 95.0 | 92.4 |
| bak | 97.8 | 93.5 |
| kik | 96.8 | 93.5 |
| tat | 98.6 | 95.6 |
| kab | 98.3 | 95.7 |
| fas | 96.4 | 96.0 |
| urd | 97.5 | 97.1 |
| heb | 99.2 | 98.0 |
| vie | 99.6 | 98.4 |
| ibo | 100.0 | 98.8 |
| tel | 99.6 | 99.0 |
| tha | 99.4 | 99.0 |
| guj | 99.4 | 99.2 |
| san | 99.8 | 99.2 |
| asm | 100.0 | 99.5 |
| hin | 99.8 | 99.6 |
| gom | 100.0 | 99.7 |
| amh | 99.8 | 99.8 |
| ben | 100.0 | 99.8 |
| kan | 99.8 | 99.8 |
| mar | 100.0 | 99.8 |
| ace | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| lin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
