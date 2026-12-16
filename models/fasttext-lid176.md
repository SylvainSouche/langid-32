# fastText lid.176

[All models](../README.md)

fastText's own identifier, 176 languages.

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 120,476 | 69.5 | 91.3 | 0.0 | 0.0 | 0.0 | 0.0 |
| best label | 120,476 | 74.6 | 95.4 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 68.7 | 0.001 | 72.2 | 0.004 |
| Croatian (hr) | 40.5 | 0.018 | 57.6 | 0.100 |
| Czech (cs) | 77.1 | 0.123 | 79.2 | 0.388 |
| Danish (da) | 66.9 | 0.240 | 69.5 | 0.652 |
| Dutch (nl) | 77.5 | 0.005 | 82.0 | 0.029 |
| English (en) | 70.8 | 0.078 | 72.3 | 0.377 |
| Estonian (et) | 69.0 | 0.043 | 73.8 | 0.160 |
| Finnish (fi) | 77.2 | 0.014 | 81.3 | 0.075 |
| French (fr) | 75.2 | 0.014 | 79.2 | 0.050 |
| German (de) | 77.5 | 0.029 | 82.1 | 0.080 |
| Greek (el) | 73.9 | 0.007 | 78.9 | 0.035 |
| Hungarian (hu) | 83.9 | 0.009 | 87.0 | 0.115 |
| Irish (ga) | 57.6 | 0.000 | 67.2 | 0.027 |
| Italian (it) | 72.6 | 0.017 | 76.0 | 0.071 |
| Latvian (lv) | 70.7 | 0.001 | 76.6 | 0.026 |
| Lithuanian (lt) | 76.2 | 0.035 | 80.2 | 0.138 |
| Maltese (mt) | 50.6 | 0.000 | 66.4 | 0.003 |
| Polish (pl) | 83.0 | 0.028 | 85.6 | 0.172 |
| Portuguese (pt) | 72.6 | 0.017 | 76.7 | 0.073 |
| Romanian (ro) | 70.5 | 0.005 | 76.9 | 0.025 |
| Slovak (sk) | 58.9 | 0.051 | 68.0 | 0.211 |
| Slovenian (sl) | 62.5 | 0.034 | 68.5 | 0.238 |
| Spanish (es) | 74.9 | 0.057 | 77.9 | 0.287 |
| Swedish (sv) | 77.2 | 0.088 | 79.7 | 0.273 |
| Bokmål (nb) | 56.4 | 0.922 | 59.2 | 1.484 |
| Nynorsk (nn) | 35.6 | 0.074 | 46.2 | 0.255 |
| Russian (ru) | 72.7 | 0.063 | 75.5 | 0.179 |
| Japanese (ja) | 76.9 | 0.011 | 79.5 | 0.041 |
| Chinese (zh) | 70.2 | 0.042 | 72.2 | 0.104 |
| Korean (ko) | 76.0 | 0.009 | 79.4 | 0.026 |
| Arabic (ar) | 68.7 | 0.002 | 72.9 | 0.025 |
| Turkish (tr) | 77.2 | 0.000 | 81.8 | 0.010 |
| Catalan (ca) | 71.1 | 0.009 | 76.7 | 0.088 |
| Icelandic (is) | 73.7 | 0.003 | 78.6 | 0.019 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 92.6 |
| best label | 39,800 | 189 | 65.3 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.5 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| ccp_Cakm | 100.0 | 0.0 |
| fao_Latn | 21.5 | 0.0 |
| khk_Mong | 99.5 | 0.0 |
| mni_Mtei | 100.0 | 0.0 |
| szl_Latn | 1.0 | 0.0 |
| taq_Tfng | 99.0 | 0.0 |
| zgh_Tfng | 100.0 | 0.0 |
| apd_Arab | 1.0 | 0.5 |
| nqo_Nkoo | 99.5 | 0.5 |
| sat_Olck | 100.0 | 0.5 |
| fur_Latn | 63.5 | 1.0 |
| ltg_Latn | 37.5 | 1.0 |
| arz_Arab | 2.0 | 1.5 |
| min_Arab | 10.5 | 1.5 |
| gaz_Latn | 81.5 | 3.5 |
| bjn_Arab | 17.0 | 4.5 |
| nus_Latn | 89.5 | 4.5 |
| yue_Hant | 9.0 | 4.5 |
| ace_Arab | 15.5 | 5.5 |
| crh_Latn | 16.5 | 6.0 |
| knc_Arab | 39.0 | 6.0 |
| kbp_Latn | 100.0 | 7.5 |
| myv_Cyrl | 31.5 | 8.5 |
| frp_Latn_savo1253 | 30.5 | 10.0 |
| srd_Latn | 95.0 | 10.0 |
| pap_Latn | 88.5 | 10.5 |
| taq_Latn | 97.0 | 11.5 |
| twi_Latn_akua1239 | 99.0 | 12.0 |
| lus_Latn | 94.0 | 13.0 |
| smo_Latn | 98.5 | 13.0 |
| kab_Latn | 99.5 | 14.5 |
| xho_Latn | 99.5 | 14.5 |
| ewe_Latn | 99.5 | 16.5 |
| mri_Latn | 92.5 | 16.5 |
| twi_Latn_asan1239 | 99.5 | 16.5 |
| vec_Latn | 61.5 | 16.5 |
| ssw_Latn | 99.0 | 17.0 |
| kaa_Latn | 55.5 | 17.5 |
| arb_Latn | 98.0 | 18.0 |
| lld_Latn_gard1241 | 94.5 | 18.0 |
| zul_Latn | 97.0 | 18.0 |
| tpi_Latn | 98.0 | 19.0 |
| lij_Latn | 86.5 | 21.5 |
| lim_Latn | 68.5 | 22.0 |
| fuv_Latn | 100.0 | 22.5 |
| luo_Latn | 98.0 | 22.5 |
| arg_Latn | 49.5 | 25.5 |
| kea_Latn | 93.5 | 26.0 |
| kin_Latn | 100.0 | 27.5 |
| sna_Latn | 98.5 | 27.5 |
| mos_Latn | 98.0 | 29.0 |
| run_Latn | 100.0 | 31.5 |
| tsn_Latn | 98.0 | 34.5 |
| nya_Latn | 99.5 | 36.0 |
| lld_Latn | 99.0 | 38.0 |
| mfe_Latn | 96.5 | 38.0 |
| fon_Latn | 98.0 | 39.5 |
| scn_Latn | 77.0 | 42.5 |
| ast_Latn | 56.0 | 43.0 |
| cjk_Latn | 99.5 | 44.5 |
| lmo_Latn | 94.0 | 44.5 |
| knc_Latn | 99.5 | 45.0 |
| lug_Latn | 99.5 | 45.5 |
| pag_Latn | 94.0 | 45.5 |
| bos_Latn | 72.5 | 46.0 |
| dik_Latn | 93.5 | 46.0 |
| vmw_Latn | 99.5 | 47.0 |
| kac_Latn | 98.5 | 47.5 |
| lua_Latn | 99.5 | 48.5 |
| bam_Latn | 99.5 | 49.0 |
| dyu_Latn | 97.5 | 49.0 |
| hau_Latn | 100.0 | 49.0 |
| tso_Latn_MZ | 100.0 | 49.5 |
| nso_Latn | 99.5 | 50.0 |
| nya_Latn_MZ | 99.5 | 53.0 |
| fij_Latn | 100.0 | 53.5 |
| sot_Latn | 99.0 | 53.5 |
| oci_Latn_aran1260 | 85.0 | 54.0 |
| tso_Latn | 98.5 | 54.0 |
| ayr_Latn | 99.5 | 55.0 |
| tum_Latn | 100.0 | 55.5 |
| umb_Latn | 100.0 | 55.5 |
| bem_Latn | 99.0 | 58.5 |
| kmb_Latn | 99.0 | 58.5 |
| ibo_Latn | 98.5 | 61.5 |
| som_Latn | 100.0 | 62.0 |
| wol_Latn | 99.5 | 62.0 |
| oci_Latn | 82.5 | 63.5 |
| gug_Latn | 97.0 | 67.5 |
| kik_Latn | 99.5 | 68.5 |
| afr_Latn | 83.5 | 72.0 |
| yor_Latn | 94.0 | 73.5 |
| bug_Latn | 99.5 | 74.0 |
| kam_Latn | 99.5 | 76.0 |
| tyv_Cyrl | 96.0 | 76.0 |
| ace_Latn | 99.5 | 77.0 |
| seh_Latn_MZ | 100.0 | 78.0 |
| lin_Latn | 100.0 | 81.0 |
| kjh_Cyrl | 94.5 | 82.0 |
| quy_Latn | 99.5 | 85.0 |
| ktu_Latn | 99.5 | 87.5 |
| lmo_Latn_east2276 | 98.5 | 87.5 |
| glg_Latn | 94.0 | 89.5 |
| plt_Latn | 100.0 | 90.0 |
| sag_Latn | 100.0 | 90.0 |
| tuk_Latn | 96.5 | 90.5 |
| ban_Latn | 100.0 | 91.5 |
| hat_Latn | 100.0 | 91.5 |
| uzn_Latn | 99.5 | 92.0 |
| jav_Latn | 100.0 | 95.0 |
| min_Latn | 100.0 | 95.5 |
| ltz_Latn | 98.5 | 96.0 |
| sun_Latn | 99.5 | 96.0 |
| gla_Latn | 100.0 | 97.0 |
| ilo_Latn | 99.0 | 97.0 |
| bjn_Latn | 99.5 | 97.5 |
| swh_Latn | 99.5 | 97.5 |
| chv_Cyrl | 99.5 | 98.0 |
| snd_Arab | 98.5 | 98.0 |
| azj_Latn | 99.5 | 99.0 |
| ceb_Latn | 100.0 | 99.0 |
| mhr_Cyrl | 99.0 | 99.0 |
| war_Latn | 99.5 | 99.0 |
| cym_Latn | 100.0 | 99.5 |
| epo_Latn | 100.0 | 99.5 |
| kas_Arab | 100.0 | 99.5 |
| kmr_Latn | 100.0 | 99.5 |
| pbt_Arab | 100.0 | 99.5 |
| tat_Cyrl | 99.5 | 99.5 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bod_Tibt | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| eus_Latn | 100.0 | 100.0 |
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
| mkd_Cyrl | 100.0 | 100.0 |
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
| srp_Cyrl | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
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
| fixed rule | 37,444 | 95.6 | 93.7 | – | – | – | – |
| best label | 37,444 | 97.3 | 96.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 99.7 | 0.000 | 99.9 | 0.000 |
| Croatian (hr) | 63.2 | 0.003 | 82.0 | 0.017 |
| Czech (cs) | 99.5 | 0.025 | 98.8 | 0.066 |
| Danish (da) | 92.6 | 0.143 | 91.3 | 0.390 |
| Dutch (nl) | 99.8 | 0.000 | 99.9 | 0.000 |
| English (en) | 99.9 | 0.006 | 98.2 | 0.104 |
| Estonian (et) | 98.8 | 0.000 | 99.4 | 0.008 |
| Finnish (fi) | 100.0 | 0.003 | 99.6 | 0.025 |
| French (fr) | 100.0 | 0.000 | 99.7 | 0.019 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.003 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 99.9 | 0.003 | 99.6 | 0.025 |
| Irish (ga) | 94.6 | 0.000 | 99.5 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 99.3 | 0.036 |
| Latvian (lv) | 99.7 | 0.000 | 99.9 | 0.000 |
| Lithuanian (lt) | 99.9 | 0.003 | 99.9 | 0.003 |
| Maltese (mt) | 75.8 | 0.000 | 97.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 99.8 | 0.014 |
| Portuguese (pt) | 99.9 | 0.000 | 99.8 | 0.006 |
| Romanian (ro) | 99.9 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 97.5 | 0.000 | 98.9 | 0.000 |
| Slovenian (sl) | 93.5 | 0.003 | 98.5 | 0.019 |
| Spanish (es) | 99.9 | 0.008 | 99.4 | 0.033 |
| Swedish (sv) | 99.2 | 0.027 | 97.9 | 0.118 |
| Bokmål (nb) | 83.6 | 0.971 | 84.9 | 1.392 |
| Nynorsk (nn) | 55.9 | 0.011 | 65.5 | 0.082 |
| Russian (ru) | 99.9 | 0.006 | 99.9 | 0.006 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 98.9 | 0.000 | 99.7 | 0.006 |
| Icelandic (is) | 99.2 | 0.000 | 99.8 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 62.2 | 45.1 | – | – | – | – |
| best label | 2,723 | 82.1 | 69.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 62.2 | 0.000 | 82.1 | 0.000 |
| Czech (cs) | – | 0.000 | – | 0.000 |
| Danish (da) | – | 0.000 | – | 0.000 |
| Dutch (nl) | – | 0.000 | – | 0.000 |
| English (en) | – | 0.000 | – | 0.000 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.000 | – | 0.000 |
| French (fr) | – | 0.000 | – | 0.000 |
| German (de) | – | 0.000 | – | 0.000 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.037 |
| Irish (ga) | – | 0.000 | – | 0.000 |
| Italian (it) | – | 0.000 | – | 0.000 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.000 | – | 0.037 |
| Portuguese (pt) | – | 0.000 | – | 0.000 |
| Romanian (ro) | – | 0.000 | – | 0.000 |
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.147 | – | 0.477 |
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
| fixed rule | 2,477 | 2 | 86.2 |
| best label | 2,477 | 2 | 68.3 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 75.2 | 50.4 |
| SRB | 97.1 | 86.1 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 12,516 | 86.5 | 81.2 | – | – | – | – |
| best label | 12,516 | 88.3 | 87.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.072 |
| Czech (cs) | – | 0.032 | – | 0.136 |
| Danish (da) | 86.7 | 0.964 | 88.3 | 2.505 |
| Dutch (nl) | – | 0.008 | – | 0.112 |
| English (en) | – | 0.336 | – | 0.967 |
| Estonian (et) | – | 0.016 | – | 0.088 |
| Finnish (fi) | – | 0.008 | – | 0.048 |
| French (fr) | – | 0.008 | – | 0.072 |
| German (de) | – | 0.128 | – | 0.376 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.032 | – | 0.080 |
| Irish (ga) | – | 0.000 | – | 0.000 |
| Italian (it) | – | 0.032 | – | 0.120 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.000 | – | 0.016 |
| Portuguese (pt) | – | 0.024 | – | 0.088 |
| Romanian (ro) | – | 0.008 | – | 0.008 |
| Slovak (sk) | – | 0.000 | – | 0.032 |
| Slovenian (sl) | – | 0.000 | – | 0.016 |
| Spanish (es) | – | 0.088 | – | 0.232 |
| Swedish (sv) | 96.7 | 0.479 | 95.9 | 1.099 |
| Bokmål (nb) | 80.7 | 5.416 | 80.2 | 8.304 |
| Nynorsk (nn) | 73.1 | 0.260 | 80.2 | 0.700 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.008 |
| Chinese (zh) | – | 0.000 | – | 0.024 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.000 | – | 0.008 |
| Catalan (ca) | – | 0.032 | – | 0.088 |
| Icelandic (is) | 95.2 | 0.000 | 96.8 | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 34.2 |
| best label | 2,444 | 1 | 0.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 34.2 | 0.6 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 86.5 | 91.9 | – | – | – | – |
| best label | 10,429 | 84.9 | 94.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 94.1 | 0.000 | 94.6 | 0.010 |
| Croatian (hr) | – | 0.000 | – | 0.019 |
| Czech (cs) | 96.9 | 0.000 | 97.3 | 0.060 |
| Danish (da) | – | 0.029 | – | 0.067 |
| Dutch (nl) | 97.7 | 0.030 | 98.2 | 0.050 |
| English (en) | 90.1 | 0.393 | 83.6 | 1.642 |
| Estonian (et) | 85.4 | 0.010 | 89.4 | 0.020 |
| Finnish (fi) | 96.1 | 0.020 | 96.7 | 0.101 |
| French (fr) | 94.6 | 0.091 | 95.4 | 0.252 |
| German (de) | 94.4 | 0.131 | 92.4 | 0.554 |
| Greek (el) | 60.0 | 0.000 | 54.5 | 0.010 |
| Hungarian (hu) | – | 0.000 | – | 0.010 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.000 |
| Italian (it) | 93.5 | 0.020 | 94.9 | 0.181 |
| Latvian (lv) | 97.1 | 0.000 | 98.2 | 0.000 |
| Lithuanian (lt) | – | 0.010 | – | 0.019 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | 50.0 | 0.019 | 22.2 | 0.067 |
| Portuguese (pt) | 95.5 | 0.010 | 96.3 | 0.101 |
| Romanian (ro) | – | 0.010 | – | 0.010 |
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.019 | – | 0.057 |
| Spanish (es) | 94.4 | 0.121 | 93.5 | 0.423 |
| Swedish (sv) | – | 0.019 | – | 0.077 |
| Bokmål (nb) | – | 0.000 | – | 0.038 |
| Nynorsk (nn) | – | 0.000 | – | 0.000 |
| Russian (ru) | 98.2 | 0.081 | 98.1 | 0.131 |
| Japanese (ja) | 96.9 | 0.141 | 95.4 | 0.302 |
| Chinese (zh) | 96.6 | 0.021 | 97.5 | 0.053 |
| Korean (ko) | 85.7 | 0.000 | 80.0 | 0.010 |
| Arabic (ar) | 95.9 | 0.000 | 96.7 | 0.000 |
| Turkish (tr) | 96.4 | 0.010 | 97.7 | 0.030 |
| Catalan (ca) | 93.8 | 0.010 | 94.5 | 0.029 |
| Icelandic (is) | – | 0.000 | – | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 87.6 |
| best label | 25,407 | 79 | 62.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| ace | 100.0 | 0.0 |
| ext | 57.1 | 0.0 |
| grc | 0.0 | 0.0 |
| guw | 75.0 | 0.0 |
| yue | 16.4 | 1.4 |
| fro | 12.8 | 2.6 |
| ltg | 18.4 | 2.6 |
| fuv | 100.0 | 2.8 |
| wuu | 5.4 | 3.8 |
| orm | 83.6 | 6.2 |
| gaz | 100.0 | 9.1 |
| arg | 43.4 | 10.8 |
| lin | 90.9 | 12.7 |
| kab | 93.1 | 13.8 |
| xho | 96.4 | 13.8 |
| vec | 66.8 | 19.2 |
| nyn | 100.0 | 20.0 |
| sna | 93.2 | 25.0 |
| crh | 49.4 | 27.9 |
| rcf | 76.6 | 28.2 |
| lij | 84.4 | 28.6 |
| lug | 96.0 | 33.6 |
| acf | 88.8 | 33.8 |
| nso | 95.0 | 35.4 |
| hau | 94.8 | 36.2 |
| ibo | 98.2 | 44.6 |
| sot | 98.8 | 47.2 |
| pcm | 50.0 | 50.0 |
| zul | 100.0 | 50.0 |
| oci | 81.8 | 52.2 |
| gcr | 94.6 | 54.0 |
| gcf | 83.3 | 54.2 |
| afr | 83.0 | 60.2 |
| tuk | 81.8 | 63.6 |
| gug | 94.8 | 64.8 |
| kik | 95.2 | 66.1 |
| yor | 90.8 | 67.2 |
| gla | 96.0 | 69.6 |
| lat | 91.8 | 75.5 |
| mlg | 97.6 | 76.4 |
| swa | 97.8 | 81.0 |
| uzb | 98.2 | 81.6 |
| jav | 98.8 | 83.4 |
| bik | 97.4 | 84.0 |
| bre | 94.8 | 84.4 |
| fry | 96.2 | 87.6 |
| swh | 98.0 | 88.6 |
| bcl | 98.9 | 89.6 |
| bak | 91.3 | 91.3 |
| tgl | 98.8 | 91.6 |
| ind | 99.0 | 92.6 |
| ory | 98.8 | 92.6 |
| tat | 95.2 | 92.6 |
| amh | 99.4 | 92.8 |
| fil | 96.5 | 93.1 |
| msa | 98.6 | 93.6 |
| zsm | 99.4 | 94.1 |
| vie | 99.0 | 96.2 |
| aze | 96.5 | 96.5 |
| pan | 99.6 | 97.0 |
| urd | 98.0 | 97.1 |
| asm | 99.5 | 97.2 |
| azj | 99.0 | 98.0 |
| heb | 100.0 | 98.0 |
| tha | 99.6 | 98.4 |
| guj | 99.4 | 98.6 |
| tel | 99.8 | 98.8 |
| mal | 99.6 | 99.2 |
| mar | 99.6 | 99.2 |
| san | 99.6 | 99.2 |
| kan | 99.6 | 99.6 |
| gom | 100.0 | 99.7 |
| ben | 99.8 | 99.8 |
| fas | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
