# fastText lid.176

[All models](../README.md)

fastText's own identifier, 176 languages.

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 120,476 | 74.6 | 95.4 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 120,476 | 74.9 | 92.7 | 9.4 | 0.1 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 72.2 | 0.004 | 81.5 | 0.049 |
| Croatian (hr) | 57.6 | 0.100 | 59.7 | 0.074 |
| Czech (cs) | 79.2 | 0.388 | 76.1 | 0.095 |
| Danish (da) | 69.5 | 0.652 | 59.5 | 0.082 |
| Dutch (nl) | 82.0 | 0.029 | 85.9 | 0.077 |
| English (en) | 72.3 | 0.377 | 71.7 | 0.108 |
| Estonian (et) | 73.8 | 0.160 | 73.1 | 0.103 |
| Finnish (fi) | 81.3 | 0.075 | 82.1 | 0.095 |
| French (fr) | 79.2 | 0.050 | 82.2 | 0.095 |
| German (de) | 82.1 | 0.080 | 84.6 | 0.093 |
| Greek (el) | 78.9 | 0.035 | 83.2 | 0.105 |
| Hungarian (hu) | 87.0 | 0.115 | 88.8 | 0.084 |
| Irish (ga) | 67.2 | 0.027 | 72.7 | 0.096 |
| Italian (it) | 76.0 | 0.071 | 78.5 | 0.110 |
| Latvian (lv) | 76.6 | 0.026 | 80.0 | 0.094 |
| Lithuanian (lt) | 80.2 | 0.138 | 79.4 | 0.084 |
| Maltese (mt) | 66.4 | 0.003 | 73.6 | 0.048 |
| Polish (pl) | 85.6 | 0.172 | 86.6 | 0.112 |
| Portuguese (pt) | 76.7 | 0.073 | 78.4 | 0.107 |
| Romanian (ro) | 76.9 | 0.025 | 81.1 | 0.105 |
| Slovak (sk) | 68.0 | 0.211 | 63.7 | 0.112 |
| Slovenian (sl) | 68.5 | 0.238 | 67.6 | 0.113 |
| Spanish (es) | 77.9 | 0.287 | 77.3 | 0.114 |
| Swedish (sv) | 79.7 | 0.273 | 77.3 | 0.085 |
| Bokmål (nb) | 59.2 | 1.484 | 26.5 | 0.117 |
| Nynorsk (nn) | 46.2 | 0.255 | 38.6 | 0.075 |
| Russian (ru) | 75.5 | 0.179 | 73.7 | 0.092 |
| Japanese (ja) | 79.5 | 0.041 | 81.9 | 0.082 |
| Chinese (zh) | 72.2 | 0.104 | 71.4 | 0.084 |
| Korean (ko) | 79.4 | 0.026 | 83.8 | 0.093 |
| Arabic (ar) | 72.9 | 0.025 | 75.0 | 0.102 |
| Turkish (tr) | 81.8 | 0.010 | 89.3 | 0.091 |
| Catalan (ca) | 76.7 | 0.088 | 77.1 | 0.098 |
| Icelandic (is) | 78.6 | 0.019 | 83.6 | 0.098 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 65.3 |
| thresholds tuned by us | 39,800 | 189 | 82.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 1.5 | 0.0 |
| ccp_Cakm | 0.0 | 89.5 |
| fao_Latn | 0.0 | 6.0 |
| khk_Mong | 0.0 | 93.5 |
| mni_Mtei | 0.0 | 93.5 |
| szl_Latn | 0.0 | 0.0 |
| taq_Tfng | 0.0 | 70.5 |
| zgh_Tfng | 0.0 | 69.5 |
| apd_Arab | 0.5 | 0.5 |
| min_Arab | 1.5 | 0.5 |
| nqo_Nkoo | 0.5 | 85.5 |
| sat_Olck | 0.5 | 88.5 |
| ace_Arab | 5.5 | 1.0 |
| fur_Latn | 1.0 | 5.0 |
| ltg_Latn | 1.0 | 2.5 |
| bjn_Arab | 4.5 | 1.5 |
| crh_Latn | 6.0 | 2.0 |
| kaa_Latn | 17.5 | 2.0 |
| knc_Arab | 6.0 | 2.0 |
| frp_Latn_savo1253 | 10.0 | 2.5 |
| gaz_Latn | 3.5 | 40.0 |
| nus_Latn | 4.5 | 68.0 |
| yue_Hant | 4.5 | 4.5 |
| kbp_Latn | 7.5 | 96.0 |
| myv_Cyrl | 8.5 | 15.0 |
| srd_Latn | 10.0 | 38.5 |
| pap_Latn | 10.5 | 59.0 |
| taq_Latn | 11.5 | 81.0 |
| twi_Latn_akua1239 | 12.0 | 93.5 |
| lus_Latn | 13.0 | 84.5 |
| smo_Latn | 13.0 | 66.0 |
| kab_Latn | 14.5 | 88.5 |
| xho_Latn | 14.5 | 91.5 |
| lim_Latn | 22.0 | 15.0 |
| ewe_Latn | 16.5 | 90.0 |
| mri_Latn | 16.5 | 62.0 |
| twi_Latn_asan1239 | 16.5 | 96.5 |
| vec_Latn | 16.5 | 18.0 |
| ssw_Latn | 17.0 | 95.5 |
| arb_Latn | 18.0 | 91.0 |
| lld_Latn_gard1241 | 18.0 | 39.5 |
| zul_Latn | 18.0 | 91.0 |
| tpi_Latn | 19.0 | 49.5 |
| lij_Latn | 21.5 | 31.5 |
| fuv_Latn | 22.5 | 84.0 |
| luo_Latn | 22.5 | 81.5 |
| afr_Latn | 72.0 | 23.5 |
| arg_Latn | 25.5 | 26.5 |
| kea_Latn | 26.0 | 50.0 |
| kin_Latn | 27.5 | 90.0 |
| sna_Latn | 27.5 | 93.5 |
| mos_Latn | 29.0 | 89.5 |
| run_Latn | 31.5 | 88.0 |
| tsn_Latn | 34.5 | 81.0 |
| bos_Latn | 46.0 | 36.0 |
| nya_Latn | 36.0 | 98.0 |
| scn_Latn | 42.5 | 37.0 |
| lld_Latn | 38.0 | 76.0 |
| mfe_Latn | 38.0 | 68.0 |
| fon_Latn | 39.5 | 83.5 |
| ast_Latn | 43.0 | 43.0 |
| cjk_Latn | 44.5 | 94.5 |
| lmo_Latn | 44.5 | 61.0 |
| knc_Latn | 45.0 | 88.0 |
| lug_Latn | 45.5 | 85.0 |
| oci_Latn_aran1260 | 54.0 | 45.5 |
| pag_Latn | 45.5 | 89.0 |
| dik_Latn | 46.0 | 80.5 |
| vmw_Latn | 47.0 | 94.5 |
| kac_Latn | 47.5 | 94.0 |
| lua_Latn | 48.5 | 97.0 |
| bam_Latn | 49.0 | 88.5 |
| dyu_Latn | 49.0 | 65.5 |
| hau_Latn | 49.0 | 94.5 |
| tso_Latn_MZ | 49.5 | 96.5 |
| nso_Latn | 50.0 | 82.0 |
| oci_Latn | 63.5 | 51.5 |
| nya_Latn_MZ | 53.0 | 96.5 |
| fij_Latn | 53.5 | 99.5 |
| sot_Latn | 53.5 | 80.5 |
| tso_Latn | 54.0 | 97.0 |
| ayr_Latn | 55.0 | 99.0 |
| tum_Latn | 55.5 | 94.5 |
| umb_Latn | 55.5 | 86.0 |
| uzn_Latn | 92.0 | 55.5 |
| yor_Latn | 73.5 | 58.0 |
| bem_Latn | 58.5 | 95.0 |
| kmb_Latn | 58.5 | 96.5 |
| tuk_Latn | 90.5 | 58.5 |
| ibo_Latn | 61.5 | 92.0 |
| som_Latn | 62.0 | 98.5 |
| wol_Latn | 62.0 | 64.0 |
| gug_Latn | 67.5 | 79.5 |
| kik_Latn | 68.5 | 98.5 |
| gla_Latn | 97.0 | 72.0 |
| bug_Latn | 74.0 | 88.5 |
| kam_Latn | 76.0 | 96.0 |
| tyv_Cyrl | 76.0 | 88.5 |
| ace_Latn | 77.0 | 94.0 |
| glg_Latn | 89.5 | 78.0 |
| seh_Latn_MZ | 78.0 | 95.5 |
| lin_Latn | 81.0 | 92.0 |
| lmo_Latn_east2276 | 87.5 | 81.5 |
| kjh_Cyrl | 82.0 | 86.0 |
| quy_Latn | 85.0 | 94.5 |
| ktu_Latn | 87.5 | 95.0 |
| ltz_Latn | 96.0 | 88.0 |
| plt_Latn | 90.0 | 93.5 |
| sag_Latn | 90.0 | 94.5 |
| azj_Latn | 99.0 | 91.5 |
| ban_Latn | 91.5 | 98.0 |
| hat_Latn | 91.5 | 96.0 |
| sun_Latn | 96.0 | 93.5 |
| jav_Latn | 95.0 | 95.5 |
| min_Latn | 95.5 | 97.0 |
| kmr_Latn | 99.5 | 96.5 |
| chv_Cyrl | 98.0 | 97.0 |
| ilo_Latn | 97.0 | 98.0 |
| snd_Arab | 98.0 | 97.0 |
| bjn_Latn | 97.5 | 98.5 |
| mkd_Cyrl | 100.0 | 97.5 |
| swh_Latn | 97.5 | 99.0 |
| mhr_Cyrl | 99.0 | 98.0 |
| ceb_Latn | 99.0 | 98.5 |
| kas_Arab | 99.5 | 98.5 |
| pbt_Arab | 99.5 | 98.5 |
| tgk_Cyrl | 100.0 | 98.5 |
| srp_Cyrl | 100.0 | 99.0 |
| war_Latn | 99.0 | 99.5 |
| azb_Arab | 100.0 | 99.5 |
| cym_Latn | 99.5 | 99.5 |
| epo_Latn | 99.5 | 99.5 |
| eus_Latn | 100.0 | 99.5 |
| tat_Cyrl | 99.5 | 99.5 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bod_Tibt | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| ind_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 37,444 | 97.3 | 96.9 | – | – | – | – |
| thresholds tuned by us | 37,444 | 96.3 | 93.3 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 99.9 | 0.000 | 100.0 | 0.003 |
| Croatian (hr) | 82.0 | 0.017 | 87.0 | 0.014 |
| Czech (cs) | 98.8 | 0.066 | 99.5 | 0.019 |
| Danish (da) | 91.3 | 0.390 | 86.7 | 0.019 |
| Dutch (nl) | 99.9 | 0.000 | 100.0 | 0.000 |
| English (en) | 98.2 | 0.104 | 99.7 | 0.017 |
| Estonian (et) | 99.4 | 0.008 | 99.6 | 0.003 |
| Finnish (fi) | 99.6 | 0.025 | 99.4 | 0.036 |
| French (fr) | 99.7 | 0.019 | 99.0 | 0.058 |
| German (de) | 100.0 | 0.003 | 100.0 | 0.003 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 99.6 | 0.025 | 99.9 | 0.008 |
| Irish (ga) | 99.5 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 99.3 | 0.036 | 99.2 | 0.044 |
| Latvian (lv) | 99.9 | 0.000 | 99.9 | 0.003 |
| Lithuanian (lt) | 99.9 | 0.003 | 99.8 | 0.006 |
| Maltese (mt) | 97.0 | 0.000 | 99.2 | 0.000 |
| Polish (pl) | 99.8 | 0.014 | 99.7 | 0.017 |
| Portuguese (pt) | 99.8 | 0.006 | 99.7 | 0.017 |
| Romanian (ro) | 100.0 | 0.000 | 99.8 | 0.014 |
| Slovak (sk) | 98.9 | 0.000 | 99.1 | 0.000 |
| Slovenian (sl) | 98.5 | 0.019 | 97.4 | 0.008 |
| Spanish (es) | 99.4 | 0.033 | 99.7 | 0.017 |
| Swedish (sv) | 97.9 | 0.118 | 99.2 | 0.027 |
| Bokmål (nb) | 84.9 | 1.392 | 52.9 | 0.121 |
| Nynorsk (nn) | 65.5 | 0.082 | 59.2 | 0.019 |
| Russian (ru) | 99.9 | 0.006 | 99.9 | 0.006 |
| Japanese (ja) | 100.0 | 0.000 | 99.8 | 0.011 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.003 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 99.6 | 0.022 |
| Catalan (ca) | 99.7 | 0.006 | 99.7 | 0.006 |
| Icelandic (is) | 99.8 | 0.000 | 99.9 | 0.008 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 2,723 | 82.1 | 69.6 | – | – | – | – |
| thresholds tuned by us | 2,723 | 86.4 | 76.1 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 82.1 | 0.000 | 86.4 | 0.000 |
| Czech (cs) | – | 0.000 | – | 0.000 |
| Danish (da) | – | 0.000 | – | 0.000 |
| Dutch (nl) | – | 0.000 | – | 0.000 |
| English (en) | – | 0.000 | – | 0.000 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.000 | – | 0.000 |
| French (fr) | – | 0.000 | – | 0.000 |
| German (de) | – | 0.000 | – | 0.000 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.037 | – | 0.037 |
| Irish (ga) | – | 0.000 | – | 0.000 |
| Italian (it) | – | 0.000 | – | 0.000 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.037 | – | 0.037 |
| Portuguese (pt) | – | 0.000 | – | 0.000 |
| Romanian (ro) | – | 0.000 | – | 0.000 |
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.477 | – | 0.294 |
| Spanish (es) | – | 0.000 | – | 0.000 |
| Swedish (sv) | – | 0.000 | – | 0.000 |
| Bokmål (nb) | – | 0.000 | – | 0.000 |
| Nynorsk (nn) | – | 0.000 | – | 0.000 |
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
| best label | 2,477 | 2 | 68.3 |
| thresholds tuned by us | 2,477 | 2 | 62.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 50.4 | 42.3 |
| SRB | 86.1 | 83.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 12,516 | 88.3 | 87.0 | – | – | – | – |
| thresholds tuned by us | 12,516 | 81.5 | 72.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.008 |
| Croatian (hr) | – | 0.072 | – | 0.016 |
| Czech (cs) | – | 0.136 | – | 0.032 |
| Danish (da) | 88.3 | 2.505 | 79.7 | 0.229 |
| Dutch (nl) | – | 0.112 | – | 0.208 |
| English (en) | – | 0.967 | – | 0.407 |
| Estonian (et) | – | 0.088 | – | 0.048 |
| Finnish (fi) | – | 0.048 | – | 0.048 |
| French (fr) | – | 0.072 | – | 0.192 |
| German (de) | – | 0.376 | – | 0.543 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.080 | – | 0.072 |
| Irish (ga) | – | 0.000 | – | 0.024 |
| Italian (it) | – | 0.120 | – | 0.176 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.016 | – | 0.000 |
| Portuguese (pt) | – | 0.088 | – | 0.136 |
| Romanian (ro) | – | 0.008 | – | 0.040 |
| Slovak (sk) | – | 0.032 | – | 0.008 |
| Slovenian (sl) | – | 0.016 | – | 0.008 |
| Spanish (es) | – | 0.232 | – | 0.096 |
| Swedish (sv) | 95.9 | 1.099 | 96.6 | 0.509 |
| Bokmål (nb) | 80.2 | 8.304 | 57.6 | 0.700 |
| Nynorsk (nn) | 80.2 | 0.700 | 75.6 | 0.300 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.008 | – | 0.008 |
| Chinese (zh) | – | 0.024 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.032 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.008 | – | 0.064 |
| Catalan (ca) | – | 0.088 | – | 0.128 |
| Icelandic (is) | 96.8 | 0.000 | 97.8 | 0.050 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 0.6 |
| thresholds tuned by us | 2,444 | 1 | 7.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 0.6 | 7.8 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 10,429 | 84.9 | 94.6 | – | – | – | – |
| thresholds tuned by us | 10,429 | 84.3 | 93.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 94.6 | 0.010 | 93.8 | 0.116 |
| Croatian (hr) | – | 0.019 | – | 0.019 |
| Czech (cs) | 97.3 | 0.060 | 96.6 | 0.000 |
| Danish (da) | – | 0.067 | – | 0.000 |
| Dutch (nl) | 98.2 | 0.050 | 97.2 | 0.201 |
| English (en) | 83.6 | 1.642 | 90.5 | 0.493 |
| Estonian (et) | 89.4 | 0.020 | 87.8 | 0.010 |
| Finnish (fi) | 96.7 | 0.101 | 95.8 | 0.121 |
| French (fr) | 95.4 | 0.252 | 94.4 | 0.393 |
| German (de) | 92.4 | 0.554 | 92.8 | 0.544 |
| Greek (el) | 54.5 | 0.010 | 46.2 | 0.029 |
| Hungarian (hu) | – | 0.010 | – | 0.010 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.000 |
| Italian (it) | 94.9 | 0.181 | 94.6 | 0.342 |
| Latvian (lv) | 98.2 | 0.000 | 98.7 | 0.000 |
| Lithuanian (lt) | – | 0.019 | – | 0.019 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | 22.2 | 0.067 | 28.6 | 0.048 |
| Portuguese (pt) | 96.3 | 0.101 | 96.4 | 0.161 |
| Romanian (ro) | – | 0.010 | – | 0.057 |
| Slovak (sk) | – | 0.000 | – | 0.010 |
| Slovenian (sl) | – | 0.057 | – | 0.038 |
| Spanish (es) | 93.5 | 0.423 | 94.9 | 0.161 |
| Swedish (sv) | – | 0.077 | – | 0.019 |
| Bokmål (nb) | – | 0.038 | – | 0.000 |
| Nynorsk (nn) | – | 0.000 | – | 0.000 |
| Russian (ru) | 98.1 | 0.131 | 98.6 | 0.081 |
| Japanese (ja) | 95.4 | 0.302 | 94.6 | 0.413 |
| Chinese (zh) | 97.5 | 0.053 | 97.6 | 0.032 |
| Korean (ko) | 80.0 | 0.010 | 66.7 | 0.058 |
| Arabic (ar) | 96.7 | 0.000 | 98.0 | 0.000 |
| Turkish (tr) | 97.7 | 0.030 | 96.7 | 0.242 |
| Catalan (ca) | 94.5 | 0.029 | 95.0 | 0.019 |
| Icelandic (is) | – | 0.000 | – | 0.010 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 62.7 |
| thresholds tuned by us | 25,407 | 79 | 71.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| ace | 0.0 | 0.0 |
| ext | 0.0 | 14.3 |
| grc | 0.0 | 0.0 |
| guw | 0.0 | 75.0 |
| pcm | 50.0 | 0.0 |
| yue | 1.4 | 5.7 |
| fro | 2.6 | 2.6 |
| ltg | 2.6 | 5.3 |
| fuv | 2.8 | 80.6 |
| wuu | 3.8 | 4.4 |
| orm | 6.2 | 48.6 |
| gaz | 9.1 | 36.4 |
| arg | 10.8 | 23.6 |
| lin | 12.7 | 10.9 |
| kab | 13.8 | 74.1 |
| xho | 13.8 | 84.6 |
| crh | 27.9 | 19.0 |
| vec | 19.2 | 25.8 |
| nyn | 20.0 | 80.0 |
| sna | 25.0 | 75.8 |
| rcf | 28.2 | 32.4 |
| lij | 28.6 | 36.0 |
| lug | 33.6 | 78.8 |
| acf | 33.8 | 40.4 |
| nso | 35.4 | 74.8 |
| hau | 36.2 | 83.0 |
| afr | 60.2 | 39.8 |
| oci | 52.2 | 40.2 |
| ibo | 44.6 | 84.5 |
| sot | 47.2 | 90.2 |
| gcf | 54.2 | 50.0 |
| zul | 50.0 | 50.0 |
| gcr | 54.0 | 53.1 |
| uzb | 81.6 | 53.8 |
| tuk | 63.6 | 54.5 |
| gla | 69.6 | 61.8 |
| gug | 64.8 | 74.4 |
| kik | 66.1 | 91.9 |
| yor | 67.2 | 66.6 |
| lat | 75.5 | 79.6 |
| mlg | 76.4 | 89.0 |
| swa | 81.0 | 92.0 |
| fry | 87.6 | 82.2 |
| jav | 83.4 | 89.8 |
| bik | 84.0 | 93.0 |
| bre | 84.4 | 85.4 |
| swh | 88.6 | 95.0 |
| bcl | 89.6 | 96.3 |
| aze | 96.5 | 89.7 |
| ory | 92.6 | 91.0 |
| bak | 91.3 | 91.3 |
| tgl | 91.6 | 96.8 |
| ind | 92.6 | 96.2 |
| tat | 92.6 | 93.4 |
| amh | 92.8 | 93.4 |
| fil | 93.1 | 94.8 |
| msa | 93.6 | 97.4 |
| zsm | 94.1 | 97.4 |
| azj | 98.0 | 95.4 |
| vie | 96.2 | 97.6 |
| mar | 99.2 | 96.4 |
| guj | 98.6 | 96.8 |
| pan | 97.0 | 99.2 |
| urd | 97.1 | 97.1 |
| asm | 97.2 | 98.6 |
| heb | 98.0 | 99.6 |
| san | 99.2 | 98.0 |
| tha | 98.4 | 99.4 |
| tel | 98.8 | 99.6 |
| hbo | 100.0 | 99.2 |
| mal | 99.2 | 99.2 |
| hin | 100.0 | 99.6 |
| kan | 99.6 | 99.6 |
| gom | 99.7 | 100.0 |
| ben | 99.8 | 99.8 |
| fas | 100.0 | 99.8 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
