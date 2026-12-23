# ELD extra small

[All models](../README.md)

ELD's smallest size, 60 languages, 1.0 MB (Apache-2.0).

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 105,598 | 71.9 | 69.6 | 22.5 | 3.0 | 0.2 | 0.0 |
| best label | 105,598 | 82.3 | 98.4 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 63.9 | 3.654 | 92.5 | 0.045 |
| Croatian (hr) | 63.8 | 1.363 | 79.0 | 0.066 |
| Czech (cs) | 66.1 | 1.287 | 79.7 | 0.097 |
| Danish (da) | 55.9 | 3.433 | 80.4 | 0.131 |
| Dutch (nl) | 80.3 | 0.396 | 86.6 | 0.014 |
| English (en) | 77.3 | 0.414 | 81.4 | 0.171 |
| Estonian (et) | 76.5 | 0.155 | 79.0 | 0.015 |
| Finnish (fi) | 76.6 | 0.141 | 79.7 | 0.010 |
| French (fr) | 75.5 | 0.652 | 84.6 | 0.043 |
| German (de) | 79.2 | 0.304 | 85.1 | 0.042 |
| Greek (el) | 80.5 | 0.004 | 81.0 | 0.004 |
| Hungarian (hu) | 75.4 | 0.006 | 77.5 | 0.008 |
| Italian (it) | 74.4 | 0.828 | 85.6 | 0.062 |
| Latvian (lv) | 76.5 | 0.096 | 79.8 | 0.004 |
| Lithuanian (lt) | 75.9 | 0.188 | 78.5 | 0.014 |
| Polish (pl) | 76.4 | 0.049 | 79.1 | 0.015 |
| Portuguese (pt) | 64.0 | 1.866 | 82.0 | 0.049 |
| Romanian (ro) | 76.5 | 0.485 | 82.3 | 0.037 |
| Slovak (sk) | 54.2 | 1.929 | 77.0 | 0.070 |
| Slovenian (sl) | 66.5 | 1.014 | 78.0 | 0.044 |
| Spanish (es) | 59.8 | 2.757 | 84.8 | 0.115 |
| Swedish (sv) | 66.4 | 1.516 | 83.5 | 0.016 |
| Bokmål (nb) | 53.0 | 4.006 | 80.9 | 0.148 |
| Russian (ru) | 64.1 | 3.639 | 91.5 | 0.051 |
| Japanese (ja) | 81.3 | 0.434 | 88.8 | 0.013 |
| Chinese (zh) | 76.6 | 0.085 | 79.8 | 0.004 |
| Korean (ko) | 73.4 | 0.000 | 75.4 | 0.000 |
| Arabic (ar) | 87.2 | 0.001 | 86.7 | 0.002 |
| Turkish (tr) | 83.7 | 0.013 | 85.2 | 0.023 |
| Catalan (ca) | 65.7 | 1.248 | 80.8 | 0.017 |
| Icelandic (is) | 82.0 | 0.064 | 84.4 | 0.011 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 78.2 |
| best label | 39,800 | 189 | 64.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| ace_Arab | 0.0 | 40.5 |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 10.5 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arg_Latn | 6.5 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| ast_Latn | 11.0 | 0.0 |
| azb_Arab | 0.0 | 100.0 |
| bel_Cyrl | 0.0 | 100.0 |
| bjn_Arab | 0.0 | 33.0 |
| bos_Latn | 3.5 | 0.0 |
| chv_Cyrl | 0.0 | 7.5 |
| fao_Latn | 34.5 | 0.0 |
| frp_Latn_savo1253 | 71.0 | 0.0 |
| fur_Latn | 78.0 | 0.0 |
| glg_Latn | 9.5 | 0.0 |
| khk_Cyrl | 0.0 | 38.0 |
| kir_Cyrl | 0.0 | 16.5 |
| kjh_Cyrl | 0.0 | 54.0 |
| lim_Latn | 59.5 | 0.0 |
| lmo_Latn | 87.5 | 0.0 |
| ltz_Latn | 87.0 | 0.0 |
| mhr_Cyrl | 0.0 | 9.0 |
| min_Arab | 0.0 | 40.5 |
| mkd_Cyrl | 0.0 | 81.0 |
| myv_Cyrl | 0.0 | 11.5 |
| oci_Latn | 38.5 | 0.0 |
| oci_Latn_aran1260 | 67.5 | 0.0 |
| pes_Arab | 0.0 | 100.0 |
| scn_Latn | 61.5 | 0.0 |
| snd_Arab | 0.0 | 69.0 |
| srd_Latn | 91.5 | 0.0 |
| srp_Cyrl | 0.0 | 100.0 |
| szl_Latn | 42.5 | 0.0 |
| tat_Cyrl | 0.0 | 7.0 |
| tgk_Cyrl | 0.0 | 11.0 |
| tyv_Cyrl | 0.0 | 10.5 |
| ukr_Cyrl | 0.0 | 100.0 |
| vec_Latn | 47.5 | 0.0 |
| yue_Hant | 12.5 | 0.0 |
| kaz_Cyrl | 0.5 | 65.5 |
| knc_Arab | 0.5 | 33.0 |
| lij_Latn | 66.5 | 0.5 |
| pbt_Arab | 0.5 | 99.5 |
| prs_Arab | 0.5 | 100.0 |
| bak_Cyrl | 1.0 | 10.5 |
| epo_Latn | 97.0 | 1.0 |
| ltg_Latn | 79.5 | 1.0 |
| lld_Latn_gard1241 | 96.0 | 1.5 |
| lmo_Latn_east2276 | 97.0 | 2.0 |
| kas_Arab | 3.5 | 99.0 |
| crh_Latn | 4.5 | 11.5 |
| urd_Arab | 4.5 | 100.0 |
| lld_Latn | 97.0 | 5.0 |
| azj_Latn | 6.0 | 100.0 |
| gug_Latn | 98.5 | 6.0 |
| cym_Latn | 99.0 | 7.0 |
| tuk_Latn | 54.5 | 8.0 |
| mfe_Latn | 98.0 | 9.0 |
| kea_Latn | 97.5 | 10.0 |
| uig_Arab | 10.0 | 74.5 |
| pap_Latn | 95.5 | 12.5 |
| twi_Latn_asan1239 | 99.0 | 25.0 |
| tpi_Latn | 96.5 | 26.0 |
| gaz_Latn | 99.5 | 26.5 |
| gla_Latn | 100.0 | 27.5 |
| kaa_Latn | 47.5 | 31.5 |
| luo_Latn | 99.5 | 34.5 |
| umb_Latn | 100.0 | 36.5 |
| twi_Latn_akua1239 | 100.0 | 37.0 |
| smo_Latn | 98.5 | 39.0 |
| lus_Latn | 98.5 | 40.5 |
| ckb_Arab | 41.0 | 100.0 |
| fuv_Latn | 98.5 | 41.0 |
| taq_Latn | 100.0 | 41.0 |
| kbp_Latn | 100.0 | 41.5 |
| kmr_Latn | 100.0 | 42.5 |
| kab_Latn | 100.0 | 43.0 |
| xho_Latn | 100.0 | 43.5 |
| hat_Latn | 100.0 | 45.5 |
| nya_Latn_MZ | 99.5 | 47.5 |
| ewe_Latn | 100.0 | 50.5 |
| ssw_Latn | 99.5 | 50.5 |
| uzn_Latn | 97.5 | 51.5 |
| cjk_Latn | 99.5 | 52.0 |
| sna_Latn | 100.0 | 52.0 |
| zul_Latn | 100.0 | 53.0 |
| nya_Latn | 99.0 | 56.0 |
| arb_Latn | 100.0 | 57.5 |
| knc_Latn | 99.5 | 59.5 |
| plt_Latn | 100.0 | 59.5 |
| mri_Latn | 100.0 | 60.0 |
| quy_Latn | 99.5 | 60.5 |
| wol_Latn | 99.0 | 61.0 |
| shn_Mymr | 99.5 | 62.5 |
| run_Latn | 100.0 | 63.5 |
| sot_Latn | 99.5 | 63.5 |
| kik_Latn | 99.0 | 66.5 |
| lug_Latn | 100.0 | 66.5 |
| tso_Latn_MZ | 100.0 | 67.0 |
| nus_Latn | 100.0 | 68.0 |
| ayr_Latn | 100.0 | 68.5 |
| dik_Latn | 100.0 | 68.5 |
| kin_Latn | 100.0 | 68.5 |
| seh_Latn_MZ | 100.0 | 68.5 |
| mos_Latn | 100.0 | 69.5 |
| lin_Latn | 100.0 | 72.0 |
| lua_Latn | 99.5 | 73.0 |
| ktu_Latn | 99.5 | 73.5 |
| bem_Latn | 100.0 | 75.0 |
| kmb_Latn | 100.0 | 75.0 |
| swh_Latn | 99.5 | 76.0 |
| khm_Khmr | 100.0 | 77.5 |
| hau_Latn | 100.0 | 78.0 |
| tum_Latn | 100.0 | 78.0 |
| fij_Latn | 100.0 | 78.5 |
| bam_Latn | 100.0 | 79.0 |
| kam_Latn | 99.5 | 79.0 |
| som_Latn | 100.0 | 79.5 |
| bug_Latn | 99.0 | 80.5 |
| nso_Latn | 99.5 | 82.5 |
| sag_Latn | 100.0 | 82.5 |
| tso_Latn | 100.0 | 84.0 |
| vmw_Latn | 100.0 | 84.5 |
| pag_Latn | 98.0 | 85.0 |
| ibo_Latn | 100.0 | 87.5 |
| ace_Latn | 99.5 | 88.0 |
| dyu_Latn | 100.0 | 88.5 |
| fon_Latn | 100.0 | 89.5 |
| tsn_Latn | 99.5 | 89.5 |
| khk_Mong | 100.0 | 94.0 |
| taq_Tfng | 100.0 | 94.0 |
| ilo_Latn | 99.5 | 94.5 |
| mya_Mymr | 99.5 | 94.5 |
| mni_Mtei | 100.0 | 95.0 |
| kac_Latn | 100.0 | 96.0 |
| jav_Latn | 100.0 | 96.5 |
| nqo_Nkoo | 100.0 | 96.5 |
| sun_Latn | 100.0 | 96.5 |
| bod_Tibt | 100.0 | 97.5 |
| sat_Olck | 100.0 | 97.5 |
| ccp_Cakm | 98.5 | 98.0 |
| war_Latn | 100.0 | 98.0 |
| ceb_Latn | 98.5 | 99.5 |
| ban_Latn | 100.0 | 99.0 |
| min_Latn | 99.0 | 99.0 |
| sin_Sinh | 100.0 | 99.0 |
| yor_Latn | 99.0 | 100.0 |
| zgh_Tfng | 100.0 | 99.0 |
| kas_Deva | 99.5 | 100.0 |
| lao_Laoo | 99.5 | 100.0 |
| zsm_Latn | 99.5 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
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
| kat_Geor | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 34,408 | 87.0 | 70.8 | – | – | – | – |
| best label | 34,408 | 99.8 | 99.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 66.7 | 3.030 | 100.0 | 0.003 |
| Croatian (hr) | 79.2 | 1.512 | 99.9 | 0.006 |
| Czech (cs) | 77.9 | 1.650 | 99.9 | 0.009 |
| Danish (da) | 49.8 | 6.052 | 96.7 | 0.117 |
| Dutch (nl) | 95.5 | 0.273 | 100.0 | 0.000 |
| English (en) | 96.5 | 0.210 | 99.9 | 0.006 |
| Estonian (et) | 95.0 | 0.237 | 100.0 | 0.003 |
| Finnish (fi) | 96.8 | 0.171 | 100.0 | 0.000 |
| French (fr) | 90.0 | 0.668 | 99.9 | 0.006 |
| German (de) | 97.2 | 0.165 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 99.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 89.9 | 0.677 | 100.0 | 0.000 |
| Latvian (lv) | 97.7 | 0.093 | 100.0 | 0.000 |
| Lithuanian (lt) | 96.7 | 0.168 | 100.0 | 0.000 |
| Polish (pl) | 98.2 | 0.030 | 100.0 | 0.000 |
| Portuguese (pt) | 74.8 | 2.024 | 100.0 | 0.003 |
| Romanian (ro) | 93.5 | 0.398 | 100.0 | 0.000 |
| Slovak (sk) | 74.8 | 1.919 | 99.9 | 0.000 |
| Slovenian (sl) | 82.2 | 1.225 | 99.9 | 0.003 |
| Spanish (es) | 60.4 | 3.956 | 99.5 | 0.030 |
| Swedish (sv) | 72.3 | 2.246 | 99.9 | 0.000 |
| Bokmål (nb) | 73.8 | 4.342 | 98.3 | 0.090 |
| Russian (ru) | 66.7 | 3.030 | 100.0 | 0.000 |
| Japanese (ja) | 86.2 | 0.964 | 99.8 | 0.009 |
| Chinese (zh) | 97.5 | 0.074 | 99.9 | 0.000 |
| Korean (ko) | 99.5 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 99.9 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 89.5 | 1.316 | 99.7 | 0.000 |
| Icelandic (is) | 99.2 | 0.027 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 99.8 | 49.5 | – | – | – | – |
| best label | 2,723 | 99.9 | 99.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 99.8 | 0.000 | 99.9 | 0.000 |
| Czech (cs) | – | 3.783 | – | 0.000 |
| Danish (da) | – | 0.000 | – | 0.000 |
| Dutch (nl) | – | 0.000 | – | 0.000 |
| English (en) | – | 0.000 | – | 0.000 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.000 | – | 0.000 |
| French (fr) | – | 0.037 | – | 0.000 |
| German (de) | – | 0.000 | – | 0.000 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.000 |
| Italian (it) | – | 0.037 | – | 0.000 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.404 | – | 0.000 |
| Portuguese (pt) | – | 0.000 | – | 0.000 |
| Romanian (ro) | – | 0.000 | – | 0.000 |
| Slovak (sk) | – | 3.966 | – | 0.000 |
| Slovenian (sl) | – | 49.945 | – | 0.257 |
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
| fixed rule | 2,477 | 2 | 1.5 |
| best label | 2,477 | 2 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 2.0 | 0.0 |
| SRB | 1.0 | 0.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 72.8 | 40.1 | – | – | – | – |
| best label | 9,994 | 93.8 | 92.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.020 | – | 0.000 |
| Czech (cs) | – | 0.030 | – | 0.020 |
| Danish (da) | 62.7 | 32.873 | 91.4 | 1.260 |
| Dutch (nl) | – | 2.071 | – | 0.140 |
| English (en) | – | 1.521 | – | 0.680 |
| Estonian (et) | – | 0.080 | – | 0.040 |
| Finnish (fi) | – | 0.040 | – | 0.020 |
| French (fr) | – | 0.430 | – | 0.330 |
| German (de) | – | 1.561 | – | 0.220 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.020 | – | 0.030 |
| Italian (it) | – | 0.350 | – | 0.200 |
| Latvian (lv) | – | 0.020 | – | 0.010 |
| Lithuanian (lt) | – | 0.030 | – | 0.010 |
| Polish (pl) | – | 0.060 | – | 0.040 |
| Portuguese (pt) | – | 0.160 | – | 0.050 |
| Romanian (ro) | – | 0.170 | – | 0.080 |
| Slovak (sk) | – | 0.040 | – | 0.030 |
| Slovenian (sl) | – | 0.020 | – | 0.030 |
| Spanish (es) | – | 0.600 | – | 0.810 |
| Swedish (sv) | 73.6 | 17.058 | 94.5 | 0.280 |
| Bokmål (nb) | 59.7 | 42.138 | 91.3 | 4.275 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.420 | – | 0.150 |
| Catalan (ca) | – | 0.350 | – | 0.120 |
| Icelandic (is) | 95.3 | 0.884 | 98.0 | 0.040 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 31.1 |
| best label | 2,444 | 1 | 0.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 31.1 | 0.5 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,428 | 77.2 | 74.9 | – | – | – | – |
| best label | 10,428 | 88.6 | 94.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 30.3 | 4.777 | 90.7 | 0.155 |
| Croatian (hr) | – | 0.288 | – | 0.048 |
| Czech (cs) | 93.4 | 0.171 | 96.7 | 0.020 |
| Danish (da) | – | 0.805 | – | 0.173 |
| Dutch (nl) | 91.7 | 0.745 | 98.5 | 0.101 |
| English (en) | 85.2 | 1.209 | 89.0 | 0.725 |
| Estonian (et) | 77.2 | 0.494 | 90.1 | 0.040 |
| Finnish (fi) | 93.9 | 0.191 | 96.6 | 0.212 |
| French (fr) | 87.3 | 1.048 | 96.2 | 0.212 |
| German (de) | 88.8 | 0.624 | 94.2 | 0.242 |
| Greek (el) | 60.0 | 0.000 | 60.0 | 0.000 |
| Hungarian (hu) | – | 0.096 | – | 0.000 |
| Italian (it) | 85.7 | 1.229 | 96.3 | 0.171 |
| Latvian (lv) | 96.0 | 0.094 | 98.0 | 0.021 |
| Lithuanian (lt) | – | 0.719 | – | 0.086 |
| Polish (pl) | 9.5 | 0.182 | 22.2 | 0.067 |
| Portuguese (pt) | 75.4 | 2.830 | 95.1 | 0.272 |
| Romanian (ro) | – | 0.882 | – | 0.125 |
| Slovak (sk) | – | 2.618 | – | 0.096 |
| Slovenian (sl) | – | 0.585 | – | 0.057 |
| Spanish (es) | 74.9 | 2.830 | 94.0 | 0.252 |
| Swedish (sv) | – | 0.575 | – | 0.057 |
| Bokmål (nb) | – | 0.805 | – | 0.173 |
| Russian (ru) | 89.9 | 1.078 | 96.9 | 0.030 |
| Japanese (ja) | 89.7 | 0.786 | 95.8 | 0.121 |
| Chinese (zh) | 90.1 | 0.096 | 95.5 | 0.032 |
| Korean (ko) | 66.7 | 0.000 | 66.7 | 0.000 |
| Arabic (ar) | 99.5 | 0.000 | 98.8 | 0.000 |
| Turkish (tr) | 94.6 | 0.191 | 98.0 | 0.020 |
| Catalan (ca) | 41.9 | 2.235 | 90.4 | 0.145 |
| Icelandic (is) | – | 0.125 | – | 0.029 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 75.4 |
| best label | 25,407 | 79 | 61.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| ace | 0.0 | 100.0 |
| ext | 57.1 | 0.0 |
| fro | 20.5 | 0.0 |
| grc | 0.0 | 0.0 |
| pcm | 0.0 | 0.0 |
| ukr | 0.0 | 100.0 |
| uzs | 0.0 | 100.0 |
| fas | 0.4 | 100.0 |
| arg | 23.2 | 0.8 |
| lij | 73.5 | 1.4 |
| fry | 87.2 | 1.6 |
| bak | 2.2 | 4.3 |
| tat | 2.2 | 14.2 |
| oci | 58.4 | 2.6 |
| vec | 49.8 | 3.0 |
| lat | 89.8 | 4.1 |
| ltg | 36.8 | 5.3 |
| bre | 93.0 | 7.8 |
| afr | 33.0 | 8.0 |
| yue | 38.5 | 9.3 |
| urd | 9.3 | 96.1 |
| wuu | 29.4 | 10.8 |
| tuk | 36.4 | 13.6 |
| aze | 17.2 | 96.5 |
| gla | 92.2 | 18.6 |
| gug | 94.6 | 21.0 |
| zul | 100.0 | 25.0 |
| rcf | 84.0 | 27.7 |
| crh | 28.4 | 31.9 |
| azj | 28.8 | 97.8 |
| orm | 97.0 | 30.0 |
| xho | 97.4 | 38.6 |
| kab | 93.1 | 41.4 |
| fuv | 97.2 | 41.7 |
| gaz | 90.9 | 45.5 |
| uzb | 96.2 | 46.6 |
| mlg | 95.6 | 54.0 |
| sna | 93.8 | 56.0 |
| acf | 88.4 | 57.2 |
| lug | 99.0 | 59.6 |
| gcr | 95.5 | 62.2 |
| gcf | 95.8 | 62.5 |
| kik | 100.0 | 64.5 |
| hau | 93.6 | 66.0 |
| sot | 99.0 | 67.8 |
| ibo | 96.4 | 68.5 |
| nso | 99.0 | 70.7 |
| swa | 96.0 | 72.0 |
| guw | 100.0 | 75.0 |
| swh | 97.4 | 75.6 |
| nyn | 100.0 | 80.0 |
| jav | 96.2 | 89.2 |
| bcl | 93.3 | 93.0 |
| fil | 93.1 | 98.3 |
| bik | 94.8 | 93.4 |
| yor | 94.6 | 98.4 |
| tgl | 96.0 | 97.6 |
| ind | 96.8 | 96.4 |
| zsm | 97.4 | 98.8 |
| ory | 97.4 | 98.2 |
| asm | 99.1 | 97.7 |
| msa | 98.0 | 98.0 |
| lin | 100.0 | 98.2 |
| ben | 98.4 | 99.4 |
| heb | 99.2 | 98.4 |
| vie | 98.6 | 98.6 |
| mal | 99.2 | 99.0 |
| tha | 99.0 | 99.2 |
| guj | 99.2 | 99.2 |
| pan | 99.4 | 99.2 |
| amh | 99.4 | 99.6 |
| san | 99.4 | 99.4 |
| tel | 100.0 | 99.4 |
| kan | 100.0 | 99.6 |
| gom | 100.0 | 99.7 |
| hin | 99.8 | 100.0 |
| mar | 99.8 | 100.0 |
| hbo | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |

</details>
