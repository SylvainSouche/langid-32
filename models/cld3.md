# CLD3

[All models](../README.md)

Google's Compact Language Detector 3 built as WebAssembly, 107 languages, 1.1 MB (Apache-2.0).

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 115,429 | 73.8 | 96.0 | 0.3 | 0.0 | 0.0 | 0.0 |
| best label | 115,429 | 77.0 | 95.9 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 69.4 | 0.017 | 69.8 | 0.042 |
| Croatian (hr) | 48.4 | 0.018 | 53.0 | 0.059 |
| Czech (cs) | 76.8 | 0.163 | 79.9 | 0.250 |
| Danish (da) | 72.1 | 0.194 | 74.3 | 0.283 |
| Dutch (nl) | 76.2 | 0.025 | 79.4 | 0.044 |
| English (en) | 67.3 | 0.051 | 69.9 | 0.063 |
| Estonian (et) | 74.4 | 0.040 | 77.5 | 0.069 |
| Finnish (fi) | 75.7 | 0.052 | 78.2 | 0.073 |
| French (fr) | 75.1 | 0.049 | 78.1 | 0.084 |
| German (de) | 77.1 | 0.055 | 79.9 | 0.092 |
| Greek (el) | 71.6 | 0.005 | 80.1 | 0.017 |
| Hungarian (hu) | 80.2 | 0.106 | 83.3 | 0.219 |
| Irish (ga) | 77.5 | 0.019 | 80.4 | 0.032 |
| Italian (it) | 72.5 | 0.029 | 75.0 | 0.043 |
| Latvian (lv) | 77.3 | 0.150 | 79.3 | 0.324 |
| Lithuanian (lt) | 74.3 | 0.030 | 76.3 | 0.054 |
| Maltese (mt) | 78.4 | 0.034 | 82.0 | 0.096 |
| Polish (pl) | 79.8 | 0.029 | 83.0 | 0.057 |
| Portuguese (pt) | 73.4 | 0.058 | 76.0 | 0.088 |
| Romanian (ro) | 73.7 | 0.042 | 76.4 | 0.092 |
| Slovak (sk) | 71.5 | 0.270 | 73.1 | 0.379 |
| Slovenian (sl) | 74.1 | 0.111 | 75.6 | 0.174 |
| Spanish (es) | 76.0 | 0.072 | 78.3 | 0.094 |
| Swedish (sv) | 77.2 | 0.109 | 78.8 | 0.291 |
| Bokmål (nb) | 70.2 | 0.171 | 73.0 | 0.216 |
| Russian (ru) | 71.1 | 0.027 | 72.0 | 0.073 |
| Japanese (ja) | 72.2 | 0.015 | 79.9 | 0.074 |
| Chinese (zh) | 73.1 | 0.011 | 78.2 | 0.103 |
| Korean (ko) | 72.0 | 0.000 | 79.0 | 0.007 |
| Arabic (ar) | 71.3 | 0.000 | 75.8 | 0.001 |
| Turkish (tr) | 78.4 | 0.041 | 81.0 | 0.076 |
| Catalan (ca) | 75.0 | 0.077 | 77.6 | 0.151 |
| Icelandic (is) | 83.2 | 0.101 | 85.8 | 0.217 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 88.4 |
| best label | 39,800 | 189 | 86.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| fao_Latn | 0.5 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| aeb_Arab | 1.0 | 0.5 |
| apc_Arab_sout3123 | 0.5 | 0.5 |
| apd_Arab | 0.5 | 0.5 |
| ary_Arab | 1.0 | 0.5 |
| frp_Latn_savo1253 | 3.0 | 0.5 |
| ltg_Latn | 2.5 | 0.5 |
| yue_Hant | 0.5 | 1.0 |
| apc_Arab_nort3139 | 1.0 | 1.0 |
| oci_Latn | 7.5 | 2.0 |
| ast_Latn | 6.5 | 6.0 |
| oci_Latn_aran1260 | 12.0 | 8.5 |
| arg_Latn | 12.0 | 11.0 |
| myv_Cyrl | 16.5 | 13.5 |
| vec_Latn | 24.0 | 14.5 |
| lld_Latn | 43.0 | 17.0 |
| tuk_Latn | 26.0 | 18.0 |
| fur_Latn | 33.0 | 20.5 |
| crh_Latn | 27.0 | 26.5 |
| lld_Latn_gard1241 | 45.5 | 30.0 |
| lmo_Latn | 38.0 | 31.5 |
| lij_Latn | 44.5 | 34.5 |
| lmo_Latn_east2276 | 45.5 | 40.0 |
| lim_Latn | 43.5 | 41.5 |
| kaa_Latn | 45.0 | 42.0 |
| srd_Latn | 57.0 | 42.0 |
| gug_Latn | 72.0 | 54.0 |
| kab_Latn | 73.5 | 56.5 |
| arb_Latn | 64.5 | 58.5 |
| kik_Latn | 73.5 | 60.0 |
| taq_Latn | 73.5 | 60.0 |
| bos_Latn | 61.5 | 60.5 |
| ewe_Latn | 75.0 | 61.0 |
| knc_Arab | 64.5 | 64.0 |
| twi_Latn_asan1239 | 83.5 | 67.0 |
| kea_Latn | 80.5 | 67.5 |
| ace_Arab | 73.0 | 70.5 |
| chv_Cyrl | 81.0 | 72.5 |
| uig_Arab | 79.0 | 72.5 |
| bam_Latn | 80.0 | 73.5 |
| twi_Latn_akua1239 | 85.0 | 75.0 |
| ayr_Latn | 87.5 | 77.5 |
| dik_Latn | 85.5 | 78.0 |
| kbp_Latn | 88.5 | 81.0 |
| tpi_Latn | 92.5 | 82.0 |
| pap_Latn | 91.5 | 83.0 |
| nus_Latn | 88.5 | 84.5 |
| wol_Latn | 90.0 | 85.0 |
| mhr_Cyrl | 89.5 | 87.0 |
| mos_Latn | 94.5 | 87.0 |
| bjn_Arab | 89.0 | 87.5 |
| kam_Latn | 91.0 | 88.0 |
| ccp_Cakm | 95.5 | 89.0 |
| fuv_Latn | 95.0 | 90.5 |
| fon_Latn | 93.0 | 91.0 |
| min_Arab | 94.5 | 93.5 |
| dyu_Latn | 96.5 | 94.5 |
| mfe_Latn | 96.0 | 95.0 |
| lus_Latn | 98.0 | 95.5 |
| bug_Latn | 98.0 | 96.0 |
| umb_Latn | 99.5 | 96.0 |
| ilo_Latn | 99.5 | 97.0 |
| tat_Cyrl | 97.5 | 97.0 |
| kas_Arab | 98.0 | 97.5 |
| knc_Latn | 99.0 | 97.5 |
| nqo_Nkoo | 97.5 | 97.5 |
| pag_Latn | 98.5 | 97.5 |
| azb_Arab | 98.5 | 98.0 |
| gaz_Latn | 98.5 | 98.0 |
| luo_Latn | 99.0 | 98.0 |
| scn_Latn | 99.0 | 98.0 |
| afr_Latn | 98.5 | 98.5 |
| nso_Latn | 99.5 | 98.5 |
| quy_Latn | 99.0 | 98.5 |
| ace_Latn | 99.0 | 99.0 |
| bak_Cyrl | 99.0 | 99.0 |
| epo_Latn | 99.0 | 99.0 |
| glg_Latn | 99.0 | 99.0 |
| mkd_Cyrl | 99.5 | 99.0 |
| sag_Latn | 99.0 | 99.0 |
| smo_Latn | 99.0 | 99.0 |
| snd_Arab | 100.0 | 99.0 |
| azj_Latn | 99.5 | 99.5 |
| khk_Mong | 100.0 | 99.5 |
| kjh_Cyrl | 100.0 | 99.5 |
| pbt_Arab | 100.0 | 99.5 |
| srp_Cyrl | 99.5 | 99.5 |
| taq_Tfng | 100.0 | 99.5 |
| tsn_Latn | 100.0 | 99.5 |
| tyv_Cyrl | 99.5 | 99.5 |
| vmw_Latn | 99.5 | 99.5 |
| zul_Latn | 100.0 | 99.5 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| bem_Latn | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| bod_Tibt | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| cjk_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| eus_Latn | 100.0 | 100.0 |
| fij_Latn | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hat_Latn | 100.0 | 100.0 |
| hau_Latn | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| ibo_Latn | 100.0 | 100.0 |
| ind_Latn | 100.0 | 100.0 |
| jav_Latn | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| kin_Latn | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| kmr_Latn | 100.0 | 100.0 |
| ktu_Latn | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| ltz_Latn | 100.0 | 100.0 |
| lua_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| min_Latn | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mni_Mtei | 100.0 | 100.0 |
| mri_Latn | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| nya_Latn_MZ | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| run_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| sot_Latn | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tso_Latn | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| war_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| yor_Latn | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 36,432 | 98.8 | 98.2 | – | – | – | – |
| best label | 36,432 | 98.7 | 98.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 99.8 | 0.003 | 99.8 | 0.003 |
| Croatian (hr) | 72.6 | 0.000 | 72.9 | 0.006 |
| Czech (cs) | 99.5 | 0.017 | 99.5 | 0.020 |
| Danish (da) | 96.3 | 0.138 | 96.2 | 0.150 |
| Dutch (nl) | 99.8 | 0.003 | 99.8 | 0.003 |
| English (en) | 99.6 | 0.000 | 99.6 | 0.003 |
| Estonian (et) | 99.7 | 0.003 | 99.8 | 0.003 |
| Finnish (fi) | 99.9 | 0.003 | 99.9 | 0.003 |
| French (fr) | 99.7 | 0.006 | 99.8 | 0.006 |
| German (de) | 99.9 | 0.003 | 99.9 | 0.003 |
| Greek (el) | 100.0 | 0.000 | 99.8 | 0.000 |
| Hungarian (hu) | 99.8 | 0.009 | 99.7 | 0.017 |
| Irish (ga) | 99.9 | 0.000 | 99.9 | 0.000 |
| Italian (it) | 99.8 | 0.003 | 99.9 | 0.003 |
| Latvian (lv) | 99.8 | 0.003 | 99.8 | 0.003 |
| Lithuanian (lt) | 99.7 | 0.009 | 99.7 | 0.009 |
| Maltese (mt) | 99.9 | 0.000 | 99.9 | 0.003 |
| Polish (pl) | 99.9 | 0.003 | 99.8 | 0.006 |
| Portuguese (pt) | 99.6 | 0.003 | 99.7 | 0.003 |
| Romanian (ro) | 99.7 | 0.000 | 99.8 | 0.000 |
| Slovak (sk) | 99.3 | 0.014 | 99.3 | 0.014 |
| Slovenian (sl) | 99.4 | 0.017 | 99.3 | 0.025 |
| Spanish (es) | 99.7 | 0.006 | 99.6 | 0.009 |
| Swedish (sv) | 99.3 | 0.020 | 99.2 | 0.025 |
| Bokmål (nb) | 97.8 | 0.058 | 97.8 | 0.061 |
| Russian (ru) | 99.7 | 0.000 | 99.9 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 99.8 | 0.003 |
| Chinese (zh) | 100.0 | 0.000 | 99.6 | 0.006 |
| Korean (ko) | 100.0 | 0.000 | 98.9 | 0.009 |
| Arabic (ar) | 99.9 | 0.000 | 99.9 | 0.000 |
| Turkish (tr) | 99.9 | 0.000 | 99.9 | 0.000 |
| Catalan (ca) | 99.7 | 0.003 | 99.7 | 0.003 |
| Icelandic (is) | 99.8 | 0.006 | 99.8 | 0.006 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 71.2 | 55.3 | – | – | – | – |
| best label | 2,723 | 71.7 | 55.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 71.2 | 0.000 | 71.7 | 0.000 |
| Czech (cs) | – | 0.000 | – | 0.000 |
| Danish (da) | – | 0.000 | – | 0.000 |
| Dutch (nl) | – | 0.000 | – | 0.000 |
| English (en) | – | 0.000 | – | 0.000 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.000 | – | 0.000 |
| French (fr) | – | 0.000 | – | 0.000 |
| German (de) | – | 0.000 | – | 0.000 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.000 |
| Irish (ga) | – | 0.000 | – | 0.000 |
| Italian (it) | – | 0.000 | – | 0.000 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.000 | – | 0.000 |
| Portuguese (pt) | – | 0.000 | – | 0.000 |
| Romanian (ro) | – | 0.000 | – | 0.000 |
| Slovak (sk) | – | 0.037 | – | 0.037 |
| Slovenian (sl) | – | 0.477 | – | 0.624 |
| Spanish (es) | – | 0.000 | – | 0.000 |
| Swedish (sv) | – | 0.000 | – | 0.000 |
| Bokmål (nb) | – | 0.000 | – | 0.000 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.000 | – | 0.000 |
| Catalan (ca) | – | 0.000 | – | 0.000 |
| Icelandic (is) | – | 0.000 | – | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,477 | 2 | 62.3 |
| best label | 2,477 | 2 | 60.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 60.6 | 59.8 |
| SRB | 63.9 | 61.7 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 91.8 | 89.0 | – | – | – | – |
| best label | 9,994 | 91.9 | 89.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.010 | – | 0.030 |
| Czech (cs) | – | 0.070 | – | 0.080 |
| Danish (da) | 88.3 | 2.693 | 88.4 | 2.852 |
| Dutch (nl) | – | 0.080 | – | 0.140 |
| English (en) | – | 0.200 | – | 0.240 |
| Estonian (et) | – | 0.110 | – | 0.170 |
| Finnish (fi) | – | 0.140 | – | 0.210 |
| French (fr) | – | 0.120 | – | 0.150 |
| German (de) | – | 0.260 | – | 0.290 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.080 | – | 0.100 |
| Irish (ga) | – | 0.080 | – | 0.110 |
| Italian (it) | – | 0.110 | – | 0.120 |
| Latvian (lv) | – | 0.040 | – | 0.140 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Maltese (mt) | – | 0.040 | – | 0.050 |
| Polish (pl) | – | 0.000 | – | 0.010 |
| Portuguese (pt) | – | 0.040 | – | 0.050 |
| Romanian (ro) | – | 0.030 | – | 0.030 |
| Slovak (sk) | – | 0.030 | – | 0.040 |
| Slovenian (sl) | – | 0.040 | – | 0.060 |
| Spanish (es) | – | 0.310 | – | 0.340 |
| Swedish (sv) | 91.9 | 0.774 | 92.3 | 0.908 |
| Bokmål (nb) | 89.9 | 2.712 | 89.8 | 2.953 |
| Russian (ru) | – | 0.000 | – | 0.010 |
| Japanese (ja) | – | 0.010 | – | 0.010 |
| Chinese (zh) | – | 0.000 | – | 0.010 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.060 | – | 0.100 |
| Catalan (ca) | – | 0.250 | – | 0.280 |
| Icelandic (is) | 97.2 | 0.188 | 97.2 | 0.214 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 14.0 |
| best label | 2,444 | 1 | 13.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 14.0 | 13.1 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 85.7 | 91.2 | – | – | – | – |
| best label | 10,429 | 82.7 | 90.8 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 90.9 | 0.068 | 89.4 | 0.126 |
| Croatian (hr) | – | 0.029 | – | 0.048 |
| Czech (cs) | 94.4 | 0.010 | 94.7 | 0.030 |
| Danish (da) | – | 0.115 | – | 0.144 |
| Dutch (nl) | 95.5 | 0.101 | 95.6 | 0.101 |
| English (en) | 86.0 | 0.242 | 86.3 | 0.352 |
| Estonian (et) | 89.2 | 0.091 | 89.3 | 0.111 |
| Finnish (fi) | 96.0 | 0.101 | 96.0 | 0.141 |
| French (fr) | 93.6 | 0.131 | 93.6 | 0.151 |
| German (de) | 92.6 | 0.161 | 92.7 | 0.212 |
| Greek (el) | 76.9 | 0.010 | 66.7 | 0.010 |
| Hungarian (hu) | – | 0.096 | – | 0.105 |
| Irish (ga) | 0.0 | 0.038 | 0.0 | 0.038 |
| Italian (it) | 94.9 | 0.081 | 94.9 | 0.111 |
| Latvian (lv) | 96.9 | 0.042 | 96.9 | 0.062 |
| Lithuanian (lt) | – | 0.048 | – | 0.067 |
| Maltese (mt) | – | 0.134 | – | 0.173 |
| Polish (pl) | 28.6 | 0.048 | 15.4 | 0.105 |
| Portuguese (pt) | 90.6 | 0.131 | 90.6 | 0.141 |
| Romanian (ro) | – | 0.057 | – | 0.067 |
| Slovak (sk) | – | 0.153 | – | 0.182 |
| Slovenian (sl) | – | 0.105 | – | 0.115 |
| Spanish (es) | 90.5 | 0.141 | 90.4 | 0.191 |
| Swedish (sv) | – | 0.153 | – | 0.355 |
| Bokmål (nb) | – | 0.153 | – | 0.211 |
| Russian (ru) | 93.8 | 0.020 | 94.0 | 0.030 |
| Japanese (ja) | 96.3 | 0.030 | 93.8 | 0.232 |
| Chinese (zh) | 98.2 | 0.096 | 94.5 | 0.148 |
| Korean (ko) | 100.0 | 0.000 | 66.7 | 0.077 |
| Arabic (ar) | 97.6 | 0.000 | 97.3 | 0.000 |
| Turkish (tr) | 95.6 | 0.030 | 96.0 | 0.040 |
| Catalan (ca) | 86.2 | 0.174 | 85.3 | 0.194 |
| Icelandic (is) | – | 0.019 | – | 0.019 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 84.1 |
| best label | 25,407 | 79 | 80.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| wuu | 1.2 | 0.8 |
| fro | 2.6 | 2.6 |
| ltg | 5.3 | 2.6 |
| yue | 6.4 | 9.0 |
| oci | 14.2 | 6.8 |
| tuk | 18.2 | 9.1 |
| vec | 30.8 | 22.0 |
| arg | 28.8 | 25.4 |
| ext | 42.9 | 28.6 |
| lij | 49.0 | 35.4 |
| crh | 50.4 | 47.4 |
| pcm | 100.0 | 50.0 |
| bre | 71.8 | 53.4 |
| kab | 68.1 | 54.3 |
| fuv | 75.0 | 55.6 |
| gug | 71.2 | 58.8 |
| kik | 75.8 | 64.5 |
| rcf | 70.8 | 67.8 |
| bak | 82.6 | 78.3 |
| gcr | 96.4 | 85.6 |
| gcf | 87.5 | 87.5 |
| acf | 91.6 | 90.2 |
| gla | 92.6 | 90.8 |
| tat | 91.8 | 90.8 |
| afr | 90.9 | 90.9 |
| gaz | 90.9 | 90.9 |
| lin | 92.7 | 92.7 |
| nso | 98.0 | 93.9 |
| ben | 99.6 | 94.0 |
| pan | 99.0 | 94.4 |
| yor | 95.4 | 94.6 |
| orm | 96.0 | 95.2 |
| urd | 97.1 | 95.6 |
| mal | 99.8 | 95.6 |
| vie | 96.8 | 95.6 |
| asm | 98.6 | 95.8 |
| ory | 98.6 | 95.8 |
| lat | 98.0 | 95.9 |
| mlg | 97.6 | 96.0 |
| ibo | 98.8 | 96.4 |
| aze | 96.5 | 96.5 |
| bik | 97.4 | 96.6 |
| tgl | 97.2 | 96.6 |
| jav | 97.6 | 96.8 |
| uzb | 98.2 | 96.8 |
| fry | 97.8 | 97.4 |
| guj | 99.4 | 97.4 |
| heb | 99.4 | 97.4 |
| ind | 98.2 | 97.6 |
| lug | 99.0 | 97.8 |
| mar | 99.6 | 98.0 |
| swa | 99.4 | 98.0 |
| fil | 98.3 | 98.3 |
| azj | 98.8 | 98.4 |
| hau | 98.8 | 98.6 |
| kan | 100.0 | 98.6 |
| msa | 98.8 | 98.6 |
| sna | 99.4 | 98.8 |
| swh | 99.4 | 98.8 |
| tha | 99.8 | 98.8 |
| bcl | 99.3 | 98.9 |
| san | 99.8 | 99.0 |
| amh | 99.8 | 99.2 |
| hin | 99.4 | 99.2 |
| sot | 99.6 | 99.4 |
| tel | 99.8 | 99.4 |
| zsm | 99.4 | 99.4 |
| xho | 100.0 | 99.6 |
| gom | 99.7 | 99.7 |
| fas | 100.0 | 99.8 |
| hbo | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| guw | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
