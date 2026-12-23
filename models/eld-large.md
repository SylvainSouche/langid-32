# ELD large

[All models](../README.md)

JavaScript, n-gram statistics, 60 languages, 4.5 MB: ELD's most accurate size (Apache-2.0).

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 105,598 | 73.1 | 62.0 | 32.0 | 5.8 | 0.5 | 0.0 |
| best label | 105,598 | 82.7 | 99.0 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 64.2 | 3.647 | 89.1 | 0.034 |
| Croatian (hr) | 60.8 | 2.135 | 78.3 | 0.025 |
| Czech (cs) | 66.0 | 1.854 | 79.9 | 0.051 |
| Danish (da) | 56.8 | 3.562 | 78.9 | 0.057 |
| Dutch (nl) | 79.8 | 0.433 | 83.4 | 0.006 |
| English (en) | 77.4 | 0.423 | 78.9 | 0.141 |
| Estonian (et) | 76.9 | 0.497 | 79.5 | 0.009 |
| Finnish (fi) | 78.1 | 0.428 | 81.4 | 0.005 |
| French (fr) | 75.7 | 0.695 | 82.3 | 0.029 |
| German (de) | 79.6 | 0.375 | 82.9 | 0.040 |
| Greek (el) | 92.8 | 0.010 | 94.2 | 0.006 |
| Hungarian (hu) | 84.1 | 0.015 | 82.1 | 0.005 |
| Italian (it) | 74.0 | 0.785 | 81.7 | 0.033 |
| Latvian (lv) | 81.0 | 0.259 | 81.9 | 0.001 |
| Lithuanian (lt) | 78.5 | 0.430 | 80.3 | 0.015 |
| Polish (pl) | 83.3 | 0.126 | 84.2 | 0.010 |
| Portuguese (pt) | 63.7 | 1.961 | 79.0 | 0.015 |
| Romanian (ro) | 78.0 | 0.483 | 80.0 | 0.016 |
| Slovak (sk) | 54.7 | 2.653 | 77.3 | 0.059 |
| Slovenian (sl) | 64.1 | 1.834 | 78.3 | 0.016 |
| Spanish (es) | 57.7 | 3.363 | 82.5 | 0.045 |
| Swedish (sv) | 66.0 | 1.740 | 79.9 | 0.006 |
| Bokmål (nb) | 51.5 | 4.680 | 79.8 | 0.145 |
| Russian (ru) | 64.1 | 3.650 | 88.4 | 0.046 |
| Japanese (ja) | 68.9 | 2.579 | 90.4 | 0.007 |
| Chinese (zh) | 81.3 | 0.409 | 86.2 | 0.000 |
| Korean (ko) | 89.9 | 0.000 | 91.0 | 0.001 |
| Arabic (ar) | 87.0 | 0.001 | 83.0 | 0.001 |
| Turkish (tr) | 85.1 | 0.010 | 83.3 | 0.009 |
| Catalan (ca) | 61.4 | 2.631 | 82.2 | 0.024 |
| Icelandic (is) | 85.2 | 0.081 | 84.9 | 0.007 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 77.1 |
| best label | 39,800 | 189 | 62.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| ace_Arab | 0.0 | 42.0 |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 6.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arg_Latn | 3.5 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| ast_Latn | 6.0 | 0.0 |
| azb_Arab | 0.0 | 100.0 |
| bel_Cyrl | 0.0 | 100.0 |
| bjn_Arab | 0.0 | 43.0 |
| bos_Latn | 0.0 | 0.0 |
| chv_Cyrl | 0.0 | 10.5 |
| fao_Latn | 11.5 | 0.0 |
| frp_Latn_savo1253 | 57.5 | 0.0 |
| fur_Latn | 77.0 | 0.0 |
| glg_Latn | 3.5 | 0.0 |
| khk_Cyrl | 0.0 | 41.0 |
| kir_Cyrl | 0.0 | 18.5 |
| kjh_Cyrl | 0.0 | 57.0 |
| lij_Latn | 59.5 | 0.0 |
| lim_Latn | 54.5 | 0.0 |
| lmo_Latn | 82.5 | 0.0 |
| ltg_Latn | 59.0 | 0.0 |
| ltz_Latn | 73.5 | 0.0 |
| mhr_Cyrl | 0.0 | 11.0 |
| min_Arab | 0.0 | 52.5 |
| mkd_Cyrl | 0.0 | 78.0 |
| myv_Cyrl | 0.0 | 7.0 |
| oci_Latn | 18.0 | 0.0 |
| oci_Latn_aran1260 | 43.5 | 0.0 |
| pbt_Arab | 0.0 | 99.0 |
| pes_Arab | 0.0 | 100.0 |
| scn_Latn | 59.5 | 0.0 |
| snd_Arab | 0.0 | 79.0 |
| srd_Latn | 86.5 | 0.0 |
| srp_Cyrl | 0.0 | 100.0 |
| szl_Latn | 15.5 | 0.0 |
| tat_Cyrl | 0.0 | 6.0 |
| tgk_Cyrl | 0.0 | 17.0 |
| tyv_Cyrl | 0.0 | 9.5 |
| ukr_Cyrl | 0.0 | 100.0 |
| vec_Latn | 38.5 | 0.0 |
| yue_Hant | 2.5 | 0.0 |
| bak_Cyrl | 0.5 | 10.0 |
| kaz_Cyrl | 0.5 | 66.5 |
| knc_Arab | 0.5 | 26.0 |
| lld_Latn_gard1241 | 95.0 | 0.5 |
| prs_Arab | 0.5 | 100.0 |
| lmo_Latn_east2276 | 97.0 | 1.0 |
| lld_Latn | 96.0 | 1.5 |
| epo_Latn | 98.0 | 2.5 |
| crh_Latn | 3.0 | 10.0 |
| kas_Arab | 3.5 | 100.0 |
| urd_Arab | 3.5 | 100.0 |
| gug_Latn | 99.0 | 4.0 |
| cym_Latn | 100.0 | 5.0 |
| azj_Latn | 5.5 | 100.0 |
| kea_Latn | 99.0 | 6.0 |
| gaz_Latn | 95.0 | 8.0 |
| tuk_Latn | 53.0 | 8.5 |
| mfe_Latn | 98.5 | 11.5 |
| uig_Arab | 11.5 | 93.5 |
| gla_Latn | 100.0 | 14.5 |
| pap_Latn | 96.0 | 15.0 |
| tpi_Latn | 97.5 | 19.0 |
| twi_Latn_asan1239 | 100.0 | 19.5 |
| kmr_Latn | 99.5 | 21.5 |
| smo_Latn | 99.5 | 21.5 |
| twi_Latn_akua1239 | 100.0 | 26.5 |
| fuv_Latn | 99.5 | 28.0 |
| kbp_Latn | 100.0 | 31.0 |
| kab_Latn | 100.0 | 32.0 |
| taq_Latn | 99.0 | 34.0 |
| xho_Latn | 100.0 | 34.5 |
| ckb_Arab | 35.5 | 100.0 |
| umb_Latn | 100.0 | 37.5 |
| kaa_Latn | 41.5 | 38.5 |
| ewe_Latn | 100.0 | 40.0 |
| luo_Latn | 99.0 | 45.0 |
| lus_Latn | 99.0 | 45.0 |
| mri_Latn | 100.0 | 46.5 |
| zul_Latn | 100.0 | 47.0 |
| hat_Latn | 99.0 | 48.0 |
| knc_Latn | 99.5 | 49.0 |
| sna_Latn | 100.0 | 50.0 |
| kik_Latn | 99.5 | 50.5 |
| uzn_Latn | 96.5 | 50.5 |
| ssw_Latn | 100.0 | 51.0 |
| nya_Latn_MZ | 100.0 | 51.5 |
| quy_Latn | 99.5 | 52.5 |
| mos_Latn | 100.0 | 53.0 |
| shn_Mymr | 99.5 | 53.0 |
| wol_Latn | 99.5 | 55.0 |
| cjk_Latn | 100.0 | 56.0 |
| lug_Latn | 100.0 | 56.0 |
| nus_Latn | 100.0 | 56.5 |
| dik_Latn | 100.0 | 58.0 |
| tso_Latn_MZ | 100.0 | 58.5 |
| arb_Latn | 100.0 | 59.5 |
| nya_Latn | 100.0 | 61.0 |
| plt_Latn | 100.0 | 65.0 |
| nso_Latn | 99.5 | 67.0 |
| sot_Latn | 99.5 | 67.5 |
| lua_Latn | 100.0 | 68.0 |
| kmb_Latn | 100.0 | 68.5 |
| bam_Latn | 100.0 | 69.0 |
| run_Latn | 100.0 | 69.5 |
| fij_Latn | 100.0 | 70.5 |
| khm_Khmr | 100.0 | 71.0 |
| kin_Latn | 100.0 | 71.5 |
| sag_Latn | 100.0 | 72.0 |
| seh_Latn_MZ | 100.0 | 72.5 |
| vmw_Latn | 99.5 | 72.5 |
| hau_Latn | 100.0 | 73.5 |
| ayr_Latn | 100.0 | 74.0 |
| som_Latn | 100.0 | 74.5 |
| bem_Latn | 100.0 | 75.0 |
| tso_Latn | 100.0 | 76.0 |
| tum_Latn | 100.0 | 76.0 |
| kam_Latn | 99.0 | 76.5 |
| tsn_Latn | 99.5 | 80.0 |
| swh_Latn | 100.0 | 80.5 |
| ktu_Latn | 100.0 | 81.0 |
| lin_Latn | 100.0 | 82.0 |
| dyu_Latn | 100.0 | 82.5 |
| bug_Latn | 99.0 | 84.0 |
| fon_Latn | 100.0 | 86.0 |
| ibo_Latn | 100.0 | 86.5 |
| mya_Mymr | 100.0 | 90.0 |
| ace_Latn | 100.0 | 90.5 |
| khk_Mong | 100.0 | 91.0 |
| mni_Mtei | 100.0 | 93.0 |
| pag_Latn | 96.5 | 93.0 |
| taq_Tfng | 100.0 | 93.0 |
| bod_Tibt | 100.0 | 94.5 |
| nqo_Nkoo | 100.0 | 95.0 |
| kac_Latn | 100.0 | 95.5 |
| sat_Olck | 100.0 | 95.5 |
| ilo_Latn | 99.5 | 96.5 |
| sin_Sinh | 100.0 | 96.5 |
| ccp_Cakm | 97.5 | 97.0 |
| jav_Latn | 99.5 | 98.0 |
| zgh_Tfng | 100.0 | 98.5 |
| sun_Latn | 100.0 | 99.0 |
| war_Latn | 99.5 | 99.0 |
| yor_Latn | 99.0 | 100.0 |
| ban_Latn | 100.0 | 99.5 |
| bjn_Latn | 99.5 | 100.0 |
| ceb_Latn | 99.5 | 99.5 |
| min_Latn | 100.0 | 99.5 |
| zsm_Latn | 99.5 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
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
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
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
| fixed rule | 34,408 | 83.9 | 60.5 | – | – | – | – |
| best label | 34,408 | 99.9 | 99.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 66.7 | 3.030 | 100.0 | 0.003 |
| Croatian (hr) | 73.0 | 2.219 | 100.0 | 0.003 |
| Czech (cs) | 71.8 | 2.369 | 100.0 | 0.000 |
| Danish (da) | 48.1 | 6.519 | 98.2 | 0.048 |
| Dutch (nl) | 94.1 | 0.374 | 100.0 | 0.000 |
| English (en) | 96.7 | 0.207 | 99.9 | 0.009 |
| Estonian (et) | 90.9 | 0.587 | 100.0 | 0.000 |
| Finnish (fi) | 93.8 | 0.398 | 100.0 | 0.000 |
| French (fr) | 88.8 | 0.764 | 100.0 | 0.000 |
| German (de) | 95.5 | 0.281 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 91.4 | 0.569 | 100.0 | 0.000 |
| Latvian (lv) | 96.3 | 0.234 | 100.0 | 0.000 |
| Lithuanian (lt) | 93.8 | 0.395 | 100.0 | 0.000 |
| Polish (pl) | 98.6 | 0.087 | 100.0 | 0.000 |
| Portuguese (pt) | 73.4 | 2.192 | 100.0 | 0.000 |
| Romanian (ro) | 94.6 | 0.341 | 100.0 | 0.000 |
| Slovak (sk) | 69.2 | 2.689 | 100.0 | 0.000 |
| Slovenian (sl) | 73.8 | 2.126 | 100.0 | 0.000 |
| Spanish (es) | 55.4 | 4.875 | 100.0 | 0.000 |
| Swedish (sv) | 69.7 | 2.605 | 99.9 | 0.000 |
| Bokmål (nb) | 71.2 | 5.030 | 99.1 | 0.068 |
| Russian (ru) | 66.7 | 3.030 | 100.0 | 0.000 |
| Japanese (ja) | 51.2 | 5.767 | 100.0 | 0.000 |
| Chinese (zh) | 96.0 | 0.528 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 99.9 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 82.1 | 2.702 | 100.0 | 0.000 |
| Icelandic (is) | 99.6 | 0.021 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 100.0 | 22.9 | – | – | – | – |
| best label | 2,723 | 100.0 | 100.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Czech (cs) | – | 6.831 | – | 0.000 |
| Danish (da) | – | 0.000 | – | 0.000 |
| Dutch (nl) | – | 0.000 | – | 0.000 |
| English (en) | – | 0.000 | – | 0.000 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.000 | – | 0.000 |
| French (fr) | – | 0.037 | – | 0.000 |
| German (de) | – | 0.000 | – | 0.000 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.000 |
| Italian (it) | – | 0.000 | – | 0.000 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.073 | – | 0.000 |
| Polish (pl) | – | 1.359 | – | 0.000 |
| Portuguese (pt) | – | 0.000 | – | 0.000 |
| Romanian (ro) | – | 0.000 | – | 0.000 |
| Slovak (sk) | – | 8.263 | – | 0.000 |
| Slovenian (sl) | – | 76.937 | – | 0.037 |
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
| fixed rule | 2,477 | 2 | 0.2 |
| best label | 2,477 | 2 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 0.3 | 0.0 |
| SRB | 0.1 | 0.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 71.7 | 35.6 | – | – | – | – |
| best label | 9,994 | 94.7 | 93.3 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.030 | – | 0.000 |
| Czech (cs) | – | 0.020 | – | 0.000 |
| Danish (da) | 60.1 | 39.918 | 92.4 | 0.836 |
| Dutch (nl) | – | 1.331 | – | 0.090 |
| English (en) | – | 1.341 | – | 0.791 |
| Estonian (et) | – | 0.080 | – | 0.020 |
| Finnish (fi) | – | 0.050 | – | 0.020 |
| French (fr) | – | 0.380 | – | 0.250 |
| German (de) | – | 1.601 | – | 0.270 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.050 | – | 0.010 |
| Italian (it) | – | 0.240 | – | 0.120 |
| Latvian (lv) | – | 0.030 | – | 0.010 |
| Lithuanian (lt) | – | 0.040 | – | 0.010 |
| Polish (pl) | – | 0.090 | – | 0.060 |
| Portuguese (pt) | – | 0.140 | – | 0.060 |
| Romanian (ro) | – | 0.200 | – | 0.050 |
| Slovak (sk) | – | 0.040 | – | 0.030 |
| Slovenian (sl) | – | 0.030 | – | 0.040 |
| Spanish (es) | – | 0.740 | – | 0.810 |
| Swedish (sv) | 73.2 | 18.326 | 95.4 | 0.200 |
| Bokmål (nb) | 57.0 | 49.112 | 92.8 | 3.754 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.120 | – | 0.050 |
| Catalan (ca) | – | 0.480 | – | 0.170 |
| Icelandic (is) | 96.7 | 0.964 | 98.4 | 0.067 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 13.1 |
| best label | 2,444 | 1 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 13.1 | 0.0 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 31 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, it, lv, lt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,428 | 76.8 | 65.8 | – | – | – | – |
| best label | 10,428 | 92.1 | 96.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 30.3 | 4.757 | 90.3 | 0.165 |
| Croatian (hr) | – | 0.489 | – | 0.067 |
| Czech (cs) | 94.8 | 0.212 | 97.4 | 0.010 |
| Danish (da) | – | 0.853 | – | 0.048 |
| Dutch (nl) | 91.2 | 0.866 | 98.9 | 0.020 |
| English (en) | 85.2 | 1.390 | 88.8 | 0.826 |
| Estonian (et) | 76.8 | 1.622 | 93.2 | 0.020 |
| Finnish (fi) | 93.7 | 0.604 | 98.6 | 0.091 |
| French (fr) | 88.2 | 1.088 | 96.3 | 0.212 |
| German (de) | 87.5 | 1.058 | 94.3 | 0.292 |
| Greek (el) | 66.7 | 0.029 | 76.9 | 0.010 |
| Hungarian (hu) | – | 0.201 | – | 0.048 |
| Italian (it) | 86.3 | 1.229 | 96.6 | 0.121 |
| Latvian (lv) | 97.2 | 0.292 | 98.7 | 0.031 |
| Lithuanian (lt) | – | 1.918 | – | 0.077 |
| Polish (pl) | 5.1 | 0.355 | 25.0 | 0.057 |
| Portuguese (pt) | 75.0 | 3.062 | 96.9 | 0.111 |
| Romanian (ro) | – | 0.997 | – | 0.086 |
| Slovak (sk) | – | 3.481 | – | 0.077 |
| Slovenian (sl) | – | 0.700 | – | 0.038 |
| Spanish (es) | 72.4 | 3.455 | 95.8 | 0.161 |
| Swedish (sv) | – | 0.671 | – | 0.000 |
| Bokmål (nb) | – | 0.921 | – | 0.192 |
| Russian (ru) | 89.8 | 1.078 | 97.1 | 0.030 |
| Japanese (ja) | 52.8 | 8.370 | 97.7 | 0.040 |
| Chinese (zh) | 94.3 | 0.732 | 98.6 | 0.021 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.4 | 0.000 | 99.0 | 0.000 |
| Turkish (tr) | 95.1 | 0.201 | 97.9 | 0.040 |
| Catalan (ca) | 30.1 | 4.122 | 95.4 | 0.087 |
| Icelandic (is) | – | 0.221 | – | 0.048 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 74.1 |
| best label | 25,407 | 79 | 58.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fro | 12.8 | 0.0 |
| grc | 0.0 | 0.0 |
| lat | 87.8 | 0.0 |
| ltg | 34.2 | 0.0 |
| pcm | 0.0 | 0.0 |
| ukr | 0.0 | 100.0 |
| uzs | 0.0 | 100.0 |
| wuu | 2.2 | 0.2 |
| fas | 0.4 | 100.0 |
| lij | 68.7 | 0.7 |
| arg | 11.6 | 1.0 |
| fry | 84.8 | 1.0 |
| vec | 45.4 | 1.4 |
| yue | 12.1 | 1.7 |
| bak | 2.2 | 6.5 |
| afr | 23.9 | 2.3 |
| oci | 32.6 | 2.4 |
| tat | 2.4 | 13.4 |
| fuv | 94.4 | 2.8 |
| bre | 92.2 | 5.8 |
| urd | 8.3 | 96.6 |
| tuk | 40.9 | 9.1 |
| gla | 91.8 | 9.8 |
| gug | 93.4 | 11.2 |
| orm | 93.6 | 13.4 |
| aze | 13.8 | 96.5 |
| ext | 14.3 | 28.6 |
| rcf | 83.0 | 17.0 |
| azj | 24.2 | 98.4 |
| zul | 75.0 | 25.0 |
| crh | 25.9 | 27.9 |
| gaz | 100.0 | 27.3 |
| gcr | 96.4 | 28.8 |
| kab | 92.2 | 30.2 |
| nyn | 100.0 | 40.0 |
| xho | 98.2 | 43.8 |
| sna | 94.2 | 44.0 |
| gcf | 87.5 | 45.8 |
| acf | 90.0 | 46.4 |
| guw | 100.0 | 50.0 |
| mlg | 96.0 | 50.4 |
| uzb | 96.2 | 52.8 |
| lug | 98.8 | 55.8 |
| kik | 98.4 | 56.5 |
| nso | 99.0 | 56.6 |
| sot | 99.0 | 59.2 |
| ibo | 94.6 | 59.5 |
| hau | 93.4 | 65.4 |
| swa | 95.6 | 69.6 |
| swh | 98.2 | 76.8 |
| jav | 97.0 | 88.8 |
| bik | 95.2 | 93.2 |
| yor | 94.2 | 97.6 |
| bcl | 95.6 | 94.8 |
| fil | 94.8 | 100.0 |
| ind | 97.6 | 96.4 |
| zsm | 96.8 | 99.4 |
| tgl | 96.8 | 96.8 |
| ory | 97.4 | 98.4 |
| asm | 98.1 | 97.7 |
| msa | 98.0 | 98.6 |
| lin | 100.0 | 98.2 |
| heb | 99.0 | 98.2 |
| vie | 98.6 | 98.6 |
| ben | 98.8 | 99.4 |
| pan | 99.0 | 98.8 |
| guj | 99.0 | 99.0 |
| mal | 99.4 | 99.0 |
| tha | 99.0 | 99.2 |
| san | 99.4 | 99.2 |
| tel | 99.8 | 99.4 |
| kan | 100.0 | 99.6 |
| mar | 99.6 | 100.0 |
| gom | 100.0 | 99.7 |
| amh | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |

</details>
