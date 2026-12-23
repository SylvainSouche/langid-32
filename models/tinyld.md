# TinyLD

[All models](../README.md)

JavaScript, n-gram statistics, 62 languages, 0.6 MB (MIT).

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 96,359 | 70.6 | 85.3 | 0.7 | 0.0 | 0.0 | 0.0 |
| best label | 96,359 | 80.8 | 94.3 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 66.6 | 0.001 | 74.1 | 0.005 |
| Czech (cs) | 73.1 | 0.120 | 82.1 | 0.202 |
| Danish (da) | 57.5 | 0.096 | 73.7 | 0.297 |
| Dutch (nl) | 69.7 | 0.040 | 83.3 | 0.111 |
| English (en) | 59.3 | 0.157 | 76.6 | 0.346 |
| Estonian (et) | 68.8 | 0.013 | 79.8 | 0.032 |
| Finnish (fi) | 73.6 | 0.132 | 82.6 | 0.263 |
| French (fr) | 69.4 | 0.058 | 82.7 | 0.148 |
| German (de) | 74.9 | 0.153 | 84.9 | 0.245 |
| Greek (el) | 79.7 | 0.029 | 85.7 | 0.049 |
| Hungarian (hu) | 76.9 | 0.064 | 85.5 | 0.122 |
| Irish (ga) | 72.8 | 0.029 | 82.3 | 0.058 |
| Italian (it) | 63.4 | 0.026 | 80.6 | 0.084 |
| Latvian (lv) | 76.2 | 0.014 | 84.8 | 0.054 |
| Lithuanian (lt) | 77.3 | 0.050 | 86.3 | 0.103 |
| Polish (pl) | 81.5 | 0.038 | 88.9 | 0.104 |
| Portuguese (pt) | 64.3 | 0.394 | 76.2 | 0.574 |
| Romanian (ro) | 75.1 | 0.037 | 83.8 | 0.081 |
| Slovak (sk) | 52.7 | 0.046 | 64.2 | 0.113 |
| Spanish (es) | 65.2 | 0.066 | 81.2 | 0.173 |
| Swedish (sv) | 69.5 | 0.119 | 79.5 | 0.215 |
| Bokmål (nb) | 52.9 | 0.071 | 71.1 | 0.272 |
| Russian (ru) | 70.7 | 0.035 | 77.6 | 0.274 |
| Japanese (ja) | 76.1 | 0.004 | 80.6 | 0.012 |
| Chinese (zh) | 68.0 | 0.001 | 76.9 | 0.002 |
| Korean (ko) | 74.9 | 0.000 | 79.5 | 0.001 |
| Arabic (ar) | 81.0 | 0.001 | 86.3 | 0.003 |
| Turkish (tr) | 76.7 | 0.014 | 86.4 | 0.029 |
| Icelandic (is) | 79.1 | 0.073 | 87.4 | 0.141 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 81.8 |
| best label | 39,800 | 189 | 72.3 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.5 | 0.5 |
| ars_Arab | 0.5 | 0.5 |
| fao_Latn | 6.5 | 0.5 |
| knc_Arab | 1.5 | 1.5 |
| glg_Latn | 33.5 | 2.5 |
| yue_Hant | 32.5 | 2.5 |
| ltg_Latn | 21.0 | 3.0 |
| bjn_Arab | 3.5 | 3.5 |
| arg_Latn | 35.0 | 4.5 |
| frp_Latn_savo1253 | 17.0 | 6.0 |
| oci_Latn_aran1260 | 30.0 | 6.5 |
| lld_Latn | 40.5 | 7.0 |
| ace_Arab | 9.0 | 8.0 |
| fur_Latn | 45.5 | 8.0 |
| oci_Latn | 30.0 | 9.5 |
| lim_Latn | 38.0 | 10.0 |
| ast_Latn | 39.0 | 12.0 |
| lld_Latn_gard1241 | 44.0 | 13.0 |
| ltz_Latn | 51.5 | 13.5 |
| min_Arab | 16.0 | 14.5 |
| als_Latn | 31.0 | 15.0 |
| hat_Latn | 36.5 | 15.0 |
| lij_Latn | 45.0 | 16.0 |
| kea_Latn | 63.0 | 17.0 |
| vec_Latn | 31.5 | 17.0 |
| pap_Latn | 68.0 | 19.0 |
| wol_Latn | 43.5 | 21.0 |
| smo_Latn | 60.0 | 21.5 |
| szl_Latn | 33.5 | 22.0 |
| mfe_Latn | 73.5 | 25.0 |
| dyu_Latn | 54.0 | 28.5 |
| azj_Latn | 41.5 | 33.0 |
| srd_Latn | 56.5 | 33.0 |
| kmr_Latn | 47.5 | 34.0 |
| lmo_Latn | 50.0 | 34.5 |
| lmo_Latn_east2276 | 49.5 | 35.5 |
| cym_Latn | 60.0 | 36.5 |
| luo_Latn | 69.0 | 37.5 |
| chv_Cyrl | 82.0 | 39.5 |
| eus_Latn | 78.5 | 41.0 |
| snd_Arab | 44.0 | 42.5 |
| sag_Latn | 61.5 | 43.5 |
| tpi_Latn | 71.5 | 43.5 |
| scn_Latn | 60.5 | 44.0 |
| fuv_Latn | 80.5 | 44.5 |
| nso_Latn | 69.5 | 45.5 |
| myv_Cyrl | 89.5 | 46.0 |
| fij_Latn | 80.0 | 46.5 |
| lus_Latn | 74.0 | 47.0 |
| gla_Latn | 63.5 | 49.0 |
| som_Latn | 83.5 | 51.5 |
| sun_Latn | 66.0 | 52.0 |
| ewe_Latn | 74.0 | 53.5 |
| uzn_Latn | 71.5 | 54.0 |
| mri_Latn | 70.5 | 56.0 |
| quy_Latn | 77.5 | 56.5 |
| ace_Latn | 69.0 | 57.5 |
| bug_Latn | 77.0 | 61.5 |
| crh_Latn | 72.0 | 62.0 |
| gaz_Latn | 76.5 | 62.5 |
| zul_Latn | 76.0 | 63.0 |
| sot_Latn | 81.5 | 64.5 |
| afr_Latn | 75.5 | 65.0 |
| pag_Latn | 87.5 | 65.0 |
| gug_Latn | 77.5 | 65.5 |
| ssw_Latn | 77.5 | 66.5 |
| arb_Latn | 81.5 | 68.0 |
| tso_Latn | 80.0 | 68.5 |
| sna_Latn | 80.0 | 69.0 |
| xho_Latn | 80.0 | 70.5 |
| nya_Latn_MZ | 82.5 | 71.0 |
| tso_Latn_MZ | 85.0 | 71.0 |
| lin_Latn | 83.0 | 71.5 |
| swh_Latn | 81.5 | 73.5 |
| tgk_Cyrl | 92.5 | 73.5 |
| knc_Latn | 86.0 | 74.0 |
| hau_Latn | 87.5 | 74.5 |
| seh_Latn_MZ | 83.0 | 75.0 |
| ayr_Latn | 88.0 | 76.5 |
| plt_Latn | 89.5 | 76.5 |
| kac_Latn | 86.5 | 77.5 |
| mhr_Cyrl | 88.5 | 77.5 |
| nya_Latn | 87.0 | 79.0 |
| umb_Latn | 87.5 | 79.5 |
| dik_Latn | 88.0 | 80.0 |
| ilo_Latn | 92.5 | 80.0 |
| kam_Latn | 88.5 | 80.5 |
| pbt_Arab | 81.0 | 81.0 |
| tsn_Latn | 90.0 | 81.0 |
| kaa_Latn | 87.0 | 81.5 |
| lao_Laoo | 99.5 | 81.5 |
| cjk_Latn | 90.0 | 82.5 |
| lua_Latn | 88.5 | 82.5 |
| vmw_Latn | 93.5 | 83.5 |
| tum_Latn | 90.5 | 85.0 |
| bem_Latn | 92.0 | 85.5 |
| jav_Latn | 92.0 | 85.5 |
| mos_Latn | 91.5 | 85.5 |
| lug_Latn | 92.0 | 87.0 |
| yor_Latn | 96.0 | 87.0 |
| fon_Latn | 92.5 | 88.0 |
| kmb_Latn | 93.0 | 88.5 |
| min_Latn | 91.5 | 88.5 |
| ckb_Arab | 90.5 | 89.0 |
| ktu_Latn | 95.5 | 89.0 |
| twi_Latn_asan1239 | 93.5 | 90.0 |
| ban_Latn | 96.0 | 91.5 |
| taq_Latn | 94.5 | 92.0 |
| kir_Cyrl | 96.5 | 92.5 |
| uig_Arab | 94.5 | 93.0 |
| bos_Latn | 96.5 | 94.0 |
| ceb_Latn | 95.0 | 94.0 |
| khk_Mong | 98.0 | 94.5 |
| mkd_Cyrl | 99.5 | 94.5 |
| tyv_Cyrl | 96.0 | 94.5 |
| zsm_Latn | 97.0 | 94.5 |
| kin_Latn | 97.5 | 95.5 |
| ind_Latn | 97.0 | 96.0 |
| nqo_Nkoo | 100.0 | 96.5 |
| tuk_Latn | 96.5 | 96.5 |
| bjn_Latn | 97.5 | 97.0 |
| khk_Cyrl | 98.0 | 97.0 |
| twi_Latn_akua1239 | 98.5 | 97.0 |
| war_Latn | 99.0 | 97.0 |
| bod_Tibt | 100.0 | 97.5 |
| mni_Mtei | 99.0 | 97.5 |
| srp_Cyrl | 98.5 | 97.5 |
| azb_Arab | 98.5 | 98.0 |
| kat_Geor | 100.0 | 98.0 |
| kjh_Cyrl | 98.5 | 98.0 |
| pan_Guru | 100.0 | 98.0 |
| run_Latn | 98.5 | 98.0 |
| bam_Latn | 99.5 | 98.5 |
| epo_Latn | 99.5 | 98.5 |
| kbp_Latn | 98.5 | 98.5 |
| kik_Latn | 99.5 | 98.5 |
| prs_Arab | 98.5 | 98.5 |
| sat_Olck | 99.5 | 98.5 |
| ukr_Cyrl | 100.0 | 98.5 |
| fil_Latn | 99.5 | 99.0 |
| ory_Orya | 100.0 | 99.0 |
| sin_Sinh | 100.0 | 99.0 |
| tat_Cyrl | 100.0 | 99.0 |
| bak_Cyrl | 99.5 | 99.5 |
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
| ibo_Latn | 100.0 | 100.0 |
| kab_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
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
| pes_Arab | 100.0 | 100.0 |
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
| fixed rule | 31,372 | 93.3 | 88.4 | – | – | – | – |
| best label | 31,372 | 96.9 | 96.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.2 | 0.000 | 97.6 | 0.000 |
| Czech (cs) | 96.8 | 0.115 | 97.1 | 0.165 |
| Danish (da) | 73.6 | 0.267 | 86.8 | 0.553 |
| Dutch (nl) | 91.0 | 0.033 | 97.1 | 0.056 |
| English (en) | 85.1 | 0.158 | 94.3 | 0.283 |
| Estonian (et) | 90.6 | 0.000 | 94.9 | 0.010 |
| Finnish (fi) | 95.7 | 0.145 | 96.4 | 0.207 |
| French (fr) | 95.6 | 0.017 | 99.2 | 0.023 |
| German (de) | 96.8 | 0.082 | 96.9 | 0.168 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 98.1 | 0.056 | 98.7 | 0.066 |
| Irish (ga) | 95.0 | 0.013 | 96.1 | 0.017 |
| Italian (it) | 91.1 | 0.033 | 98.0 | 0.079 |
| Latvian (lv) | 97.4 | 0.003 | 98.7 | 0.003 |
| Lithuanian (lt) | 98.3 | 0.059 | 98.3 | 0.102 |
| Polish (pl) | 99.4 | 0.033 | 98.7 | 0.082 |
| Portuguese (pt) | 89.4 | 0.043 | 97.9 | 0.076 |
| Romanian (ro) | 99.2 | 0.033 | 98.9 | 0.063 |
| Slovak (sk) | 86.9 | 0.033 | 93.1 | 0.063 |
| Spanish (es) | 85.2 | 0.086 | 97.4 | 0.122 |
| Swedish (sv) | 90.5 | 0.096 | 93.8 | 0.145 |
| Bokmål (nb) | 74.1 | 0.051 | 89.0 | 0.143 |
| Russian (ru) | 95.7 | 0.013 | 98.2 | 0.105 |
| Japanese (ja) | 99.8 | 0.013 | 99.6 | 0.026 |
| Chinese (zh) | 92.1 | 0.000 | 99.5 | 0.000 |
| Korean (ko) | 99.9 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.9 | 0.000 | 99.9 | 0.000 |
| Turkish (tr) | 98.2 | 0.049 | 98.6 | 0.072 |
| Icelandic (is) | 97.8 | 0.115 | 97.0 | 0.191 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,477 | 2 | 97.7 |
| best label | 2,477 | 2 | 96.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| SRB | 96.6 | 94.0 |
| BiH | 98.8 | 98.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 80.7 | 71.9 | – | – | – | – |
| best label | 9,994 | 86.7 | 82.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Czech (cs) | – | 0.110 | – | 0.140 |
| Danish (da) | 68.3 | 1.844 | 81.0 | 3.622 |
| Dutch (nl) | – | 0.410 | – | 0.540 |
| English (en) | – | 1.281 | – | 1.521 |
| Estonian (et) | – | 0.060 | – | 0.130 |
| Finnish (fi) | – | 0.200 | – | 0.320 |
| French (fr) | – | 0.280 | – | 0.550 |
| German (de) | – | 0.720 | – | 0.890 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.230 | – | 0.240 |
| Irish (ga) | – | 0.170 | – | 0.210 |
| Italian (it) | – | 0.190 | – | 0.330 |
| Latvian (lv) | – | 0.090 | – | 0.200 |
| Lithuanian (lt) | – | 0.110 | – | 0.130 |
| Polish (pl) | – | 0.140 | – | 0.180 |
| Portuguese (pt) | – | 0.050 | – | 0.350 |
| Romanian (ro) | – | 0.040 | – | 0.130 |
| Slovak (sk) | – | 0.080 | – | 0.190 |
| Spanish (es) | – | 0.360 | – | 0.660 |
| Swedish (sv) | 87.3 | 1.415 | 88.6 | 1.708 |
| Bokmål (nb) | 71.2 | 0.721 | 80.9 | 2.204 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.040 | – | 0.240 |
| Icelandic (is) | 96.0 | 1.085 | 96.1 | 1.205 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 21.1 |
| best label | 2,444 | 1 | 15.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 21.1 | 15.6 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 29 languages among ours: bg, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, pl, pt, ro, sk, es, sv, nb, ru, ja, zh, ko, ar, tr, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,336 | 80.4 | 80.7 | – | – | – | – |
| best label | 10,336 | 81.8 | 90.5 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 85.0 | 0.000 | 89.9 | 0.020 |
| Czech (cs) | 92.1 | 0.030 | 94.8 | 0.071 |
| Danish (da) | – | 0.029 | – | 0.087 |
| Dutch (nl) | 87.7 | 0.020 | 93.6 | 0.173 |
| English (en) | 71.4 | 0.407 | 81.6 | 0.773 |
| Estonian (et) | 72.8 | 0.000 | 81.2 | 0.091 |
| Finnish (fi) | 92.1 | 0.081 | 92.3 | 0.498 |
| French (fr) | 84.8 | 0.030 | 91.3 | 0.335 |
| German (de) | 87.1 | 0.081 | 90.5 | 0.295 |
| Greek (el) | 66.7 | 0.029 | 52.6 | 0.068 |
| Hungarian (hu) | – | 0.068 | – | 0.252 |
| Irish (ga) | 0.0 | 0.010 | 0.0 | 0.106 |
| Italian (it) | 77.3 | 0.030 | 91.5 | 0.193 |
| Latvian (lv) | 95.0 | 0.011 | 96.7 | 0.042 |
| Lithuanian (lt) | – | 0.077 | – | 0.165 |
| Polish (pl) | 66.7 | 0.010 | 14.3 | 0.116 |
| Portuguese (pt) | 84.5 | 0.030 | 91.6 | 0.346 |
| Romanian (ro) | – | 0.048 | – | 0.203 |
| Slovak (sk) | – | 0.000 | – | 0.135 |
| Spanish (es) | 73.8 | 0.041 | 89.2 | 0.142 |
| Swedish (sv) | – | 0.019 | – | 0.116 |
| Bokmål (nb) | – | 0.048 | – | 0.184 |
| Russian (ru) | 88.6 | 0.000 | 96.1 | 0.163 |
| Japanese (ja) | 96.6 | 0.041 | 97.0 | 0.071 |
| Chinese (zh) | 88.8 | 0.000 | 95.6 | 0.021 |
| Korean (ko) | 85.7 | 0.000 | 85.7 | 0.000 |
| Arabic (ar) | 98.0 | 0.000 | 98.5 | 0.000 |
| Turkish (tr) | 93.0 | 0.020 | 94.6 | 0.091 |
| Icelandic (is) | – | 0.019 | – | 0.068 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 84.6 |
| best label | 25,407 | 79 | 67.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| ltg | 5.3 | 0.0 |
| pcm | 100.0 | 0.0 |
| fro | 69.2 | 5.1 |
| rcf | 41.1 | 9.2 |
| arg | 72.6 | 12.2 |
| gcr | 44.1 | 12.6 |
| yue | 49.9 | 13.8 |
| wuu | 25.0 | 14.4 |
| fry | 64.6 | 15.8 |
| oci | 50.2 | 17.2 |
| vec | 54.8 | 18.8 |
| nyn | 100.0 | 20.0 |
| lij | 60.5 | 20.4 |
| gcf | 45.8 | 25.0 |
| guw | 75.0 | 25.0 |
| acf | 63.8 | 25.6 |
| bre | 70.0 | 25.8 |
| ext | 85.7 | 28.6 |
| aze | 69.0 | 34.5 |
| azj | 56.8 | 40.0 |
| gla | 63.0 | 40.2 |
| fuv | 80.6 | 41.7 |
| orm | 74.6 | 49.8 |
| ukr | 100.0 | 50.0 |
| afr | 72.7 | 52.3 |
| nso | 83.8 | 59.6 |
| uzb | 86.6 | 60.0 |
| gaz | 90.9 | 63.6 |
| gug | 87.0 | 65.0 |
| sna | 89.0 | 66.2 |
| hau | 90.8 | 67.2 |
| jav | 89.2 | 68.6 |
| crh | 80.7 | 68.6 |
| xho | 92.2 | 72.2 |
| zul | 100.0 | 75.0 |
| sot | 94.2 | 76.0 |
| swh | 89.0 | 77.8 |
| lug | 86.4 | 78.0 |
| swa | 90.2 | 78.0 |
| mlg | 92.4 | 81.6 |
| pan | 99.6 | 83.2 |
| fil | 89.7 | 87.9 |
| ory | 99.4 | 88.8 |
| bik | 95.8 | 89.0 |
| mal | 99.6 | 89.0 |
| zsm | 94.7 | 89.1 |
| tgl | 94.8 | 89.6 |
| tuk | 95.5 | 90.9 |
| msa | 97.0 | 92.2 |
| bcl | 98.5 | 93.0 |
| yor | 96.4 | 93.2 |
| bak | 97.8 | 93.5 |
| ind | 97.2 | 93.6 |
| tat | 99.0 | 94.6 |
| kik | 96.8 | 95.2 |
| lat | 100.0 | 95.9 |
| kab | 99.1 | 96.5 |
| fas | 97.4 | 96.8 |
| urd | 98.0 | 97.5 |
| heb | 98.8 | 97.8 |
| ibo | 100.0 | 98.8 |
| tel | 99.6 | 99.0 |
| vie | 99.6 | 99.0 |
| tha | 100.0 | 99.2 |
| asm | 100.0 | 99.5 |
| hin | 99.8 | 99.6 |
| kan | 99.8 | 99.6 |
| san | 99.8 | 99.6 |
| ben | 100.0 | 99.8 |
| guj | 99.8 | 99.8 |
| mar | 100.0 | 99.8 |
| ace | 100.0 | 100.0 |
| amh | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| lin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
