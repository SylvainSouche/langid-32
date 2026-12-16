# polyglot-multilabel

[All models](../README.md)

XLM-RoBERTa-base, 105 languages, one score per language (MIT)

Weights: [polyglot-tagger/multilabel-language-identification](https://huggingface.co/polyglot-tagger/multilabel-language-identification/tree/163392aa1aaa890138b8575fe4e8d5b17159b485)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 115,429 | 80.9 | 98.4 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 115,429 | 98.1 | 97.8 | 93.5 | 88.7 | 83.4 | 77.3 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 79.9 | 0.003 | 98.1 | 0.011 |
| Croatian (hr) | 57.2 | 0.015 | 93.5 | 0.114 |
| Czech (cs) | 75.8 | 0.022 | 96.9 | 0.093 |
| Danish (da) | 77.3 | 0.034 | 96.5 | 0.101 |
| Dutch (nl) | 79.5 | 0.010 | 98.4 | 0.089 |
| English (en) | 80.5 | 0.078 | 91.8 | 0.314 |
| Estonian (et) | 81.8 | 0.004 | 99.2 | 0.025 |
| Finnish (fi) | 85.0 | 0.015 | 98.3 | 0.141 |
| French (fr) | 74.2 | 0.008 | 98.3 | 0.081 |
| German (de) | 77.5 | 0.010 | 98.0 | 0.088 |
| Greek (el) | 91.4 | 0.014 | 99.7 | 0.018 |
| Hungarian (hu) | 81.9 | 0.012 | 98.9 | 0.077 |
| Irish (ga) | 85.6 | 0.002 | 99.6 | 0.024 |
| Italian (it) | 76.4 | 0.015 | 98.1 | 0.100 |
| Latvian (lv) | 85.0 | 0.005 | 99.5 | 0.029 |
| Lithuanian (lt) | 84.7 | 0.021 | 98.6 | 0.094 |
| Maltese (mt) | 86.4 | 0.005 | 99.2 | 0.031 |
| Polish (pl) | 86.4 | 0.014 | 98.8 | 0.065 |
| Portuguese (pt) | 79.1 | 0.006 | 97.8 | 0.104 |
| Romanian (ro) | 80.0 | 0.019 | 98.5 | 0.112 |
| Slovak (sk) | 79.0 | 0.050 | 96.8 | 0.120 |
| Slovenian (sl) | 77.0 | 0.022 | 97.7 | 0.122 |
| Spanish (es) | 74.6 | 0.036 | 96.6 | 0.116 |
| Swedish (sv) | 76.3 | 0.001 | 98.9 | 0.041 |
| Bokmål (nb) | 78.6 | 0.054 | 97.3 | 0.081 |
| Russian (ru) | 79.8 | 0.023 | 98.5 | 0.134 |
| Japanese (ja) | 94.7 | 0.008 | 99.5 | 0.035 |
| Chinese (zh) | 86.4 | 0.005 | 98.7 | 0.100 |
| Korean (ko) | 91.8 | 0.000 | 99.3 | 0.005 |
| Arabic (ar) | 80.3 | 0.002 | 99.9 | 0.006 |
| Turkish (tr) | 83.5 | 0.015 | 98.7 | 0.095 |
| Catalan (ca) | 75.8 | 0.003 | 98.1 | 0.100 |
| Icelandic (is) | 87.7 | 0.002 | 99.8 | 0.016 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 91.4 |
| thresholds tuned by us | 39,800 | 189 | 86.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| azj_Latn | 0.5 | 0.0 |
| fao_Latn | 0.0 | 0.0 |
| ltg_Latn | 0.5 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| yue_Hant | 0.0 | 0.0 |
| crh_Latn | 6.0 | 1.0 |
| tuk_Latn | 24.0 | 7.5 |
| ace_Arab | 47.0 | 8.0 |
| vec_Latn | 35.0 | 8.5 |
| min_Arab | 51.0 | 9.0 |
| bjn_Arab | 36.5 | 10.5 |
| ast_Latn | 29.0 | 13.0 |
| arg_Latn | 33.5 | 13.5 |
| taq_Latn | 42.0 | 24.0 |
| scn_Latn | 58.0 | 24.5 |
| kaa_Latn | 45.0 | 25.0 |
| lim_Latn | 53.0 | 26.5 |
| lij_Latn | 68.5 | 33.0 |
| kab_Latn | 51.0 | 34.5 |
| bos_Latn | 71.0 | 36.0 |
| chv_Cyrl | 64.0 | 43.5 |
| knc_Arab | 61.0 | 45.5 |
| ayr_Latn | 76.5 | 54.0 |
| kea_Latn | 83.0 | 56.0 |
| lld_Latn | 90.5 | 67.0 |
| mfe_Latn | 84.0 | 67.0 |
| nus_Latn | 79.0 | 69.0 |
| fur_Latn | 88.5 | 71.0 |
| nso_Latn | 85.0 | 71.0 |
| pap_Latn | 93.5 | 71.5 |
| quy_Latn | 94.5 | 77.0 |
| gug_Latn | 96.5 | 81.0 |
| lld_Latn_gard1241 | 94.5 | 81.0 |
| myv_Cyrl | 93.5 | 81.5 |
| smo_Latn | 93.5 | 81.5 |
| fij_Latn | 96.5 | 82.0 |
| fuv_Latn | 94.5 | 82.5 |
| arb_Latn | 90.0 | 86.0 |
| lus_Latn | 95.0 | 86.0 |
| mos_Latn | 97.0 | 86.0 |
| ewe_Latn | 98.0 | 88.5 |
| shn_Mymr | 100.0 | 88.5 |
| frp_Latn_savo1253 | 97.5 | 89.0 |
| hat_Latn | 100.0 | 89.5 |
| srd_Latn | 98.0 | 89.5 |
| tpi_Latn | 95.0 | 89.5 |
| dik_Latn | 95.5 | 90.0 |
| wol_Latn | 99.5 | 91.5 |
| luo_Latn | 99.0 | 93.0 |
| lmo_Latn | 97.0 | 93.5 |
| dyu_Latn | 98.5 | 95.0 |
| kac_Latn | 99.0 | 95.5 |
| mri_Latn | 98.0 | 95.5 |
| tha_Thai | 100.0 | 96.0 |
| bam_Latn | 100.0 | 96.5 |
| khk_Mong | 99.5 | 96.5 |
| kas_Deva | 100.0 | 97.0 |
| kbp_Latn | 98.0 | 97.0 |
| lao_Laoo | 100.0 | 97.0 |
| pag_Latn | 98.5 | 97.0 |
| pbt_Arab | 100.0 | 97.0 |
| glg_Latn | 99.5 | 97.5 |
| khm_Khmr | 100.0 | 97.5 |
| knc_Latn | 100.0 | 97.5 |
| mhr_Cyrl | 100.0 | 97.5 |
| tel_Telu | 100.0 | 97.5 |
| tsn_Latn | 100.0 | 97.5 |
| tso_Latn_MZ | 99.5 | 97.5 |
| twi_Latn_asan1239 | 99.5 | 97.5 |
| bug_Latn | 99.5 | 98.0 |
| cjk_Latn | 99.5 | 98.0 |
| fon_Latn | 99.5 | 98.0 |
| gom_Deva | 100.0 | 98.0 |
| lin_Latn | 100.0 | 98.0 |
| lmo_Latn_east2276 | 99.5 | 98.0 |
| min_Latn | 99.5 | 98.0 |
| nya_Latn_MZ | 100.0 | 98.0 |
| san_Deva | 100.0 | 98.0 |
| sot_Latn | 99.5 | 98.0 |
| umb_Latn | 99.5 | 98.0 |
| azb_Arab | 100.0 | 98.5 |
| bem_Latn | 100.0 | 98.5 |
| ilo_Latn | 99.5 | 98.5 |
| ktu_Latn | 99.5 | 98.5 |
| lua_Latn | 100.0 | 98.5 |
| seh_Latn_MZ | 100.0 | 98.5 |
| taq_Tfng | 100.0 | 98.5 |
| tso_Latn | 99.5 | 98.5 |
| twi_Latn_akua1239 | 99.5 | 98.5 |
| ban_Latn | 100.0 | 99.0 |
| bgc_Deva | 100.0 | 99.0 |
| hau_Latn | 99.5 | 99.0 |
| hye_Armn | 100.0 | 99.0 |
| kas_Arab | 100.0 | 99.0 |
| khk_Cyrl | 100.0 | 99.0 |
| kik_Latn | 99.0 | 99.0 |
| kmb_Latn | 100.0 | 99.0 |
| mni_Mtei | 100.0 | 99.0 |
| mya_Mymr | 100.0 | 99.0 |
| npi_Deva | 100.0 | 99.0 |
| nqo_Nkoo | 100.0 | 99.0 |
| pes_Arab | 100.0 | 99.0 |
| run_Latn | 100.0 | 99.0 |
| sag_Latn | 100.0 | 99.0 |
| tum_Latn | 100.0 | 99.0 |
| ace_Latn | 99.5 | 99.5 |
| afr_Latn | 100.0 | 99.5 |
| amh_Ethi | 100.0 | 99.5 |
| bjn_Latn | 100.0 | 99.5 |
| gaz_Latn | 100.0 | 99.5 |
| guj_Gujr | 100.0 | 99.5 |
| kam_Latn | 100.0 | 99.5 |
| kan_Knda | 100.0 | 99.5 |
| kat_Geor | 100.0 | 99.5 |
| ltz_Latn | 100.0 | 99.5 |
| oci_Latn_aran1260 | 99.5 | 99.5 |
| ory_Orya | 100.0 | 99.5 |
| tam_Taml | 100.0 | 99.5 |
| tat_Cyrl | 100.0 | 99.5 |
| tgk_Cyrl | 100.0 | 99.5 |
| tyv_Cyrl | 100.0 | 99.5 |
| vmw_Latn | 100.0 | 99.5 |
| zgh_Tfng | 100.0 | 99.5 |
| als_Latn | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bod_Tibt | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ccp_Cakm | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| epo_Latn | 100.0 | 100.0 |
| eus_Latn | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| ibo_Latn | 100.0 | 100.0 |
| ind_Latn | 100.0 | 100.0 |
| jav_Latn | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| kin_Latn | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kjh_Cyrl | 100.0 | 100.0 |
| kmr_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mkd_Cyrl | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| oci_Latn | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| srp_Cyrl | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| war_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| yor_Latn | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 36,432 | 99.4 | 99.1 | – | – | – | – |
| thresholds tuned by us | 36,432 | 99.7 | 99.5 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 100.0 | 0.000 |
| Croatian (hr) | 82.1 | 0.000 | 95.8 | 0.000 |
| Czech (cs) | 100.0 | 0.000 | 100.0 | 0.000 |
| Danish (da) | 99.3 | 0.034 | 99.2 | 0.040 |
| Dutch (nl) | 100.0 | 0.000 | 99.9 | 0.009 |
| English (en) | 100.0 | 0.000 | 100.0 | 0.000 |
| Estonian (et) | 100.0 | 0.000 | 100.0 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 99.4 | 0.034 |
| French (fr) | 100.0 | 0.000 | 99.7 | 0.017 |
| German (de) | 100.0 | 0.000 | 99.7 | 0.017 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 99.9 | 0.006 |
| Irish (ga) | 100.0 | 0.000 | 99.8 | 0.011 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Latvian (lv) | 100.0 | 0.000 | 99.9 | 0.006 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.000 | 99.9 | 0.006 |
| Polish (pl) | 100.0 | 0.000 | 99.9 | 0.009 |
| Portuguese (pt) | 99.9 | 0.000 | 99.9 | 0.009 |
| Romanian (ro) | 100.0 | 0.000 | 99.7 | 0.020 |
| Slovak (sk) | 100.0 | 0.003 | 100.0 | 0.003 |
| Slovenian (sl) | 100.0 | 0.000 | 100.0 | 0.003 |
| Spanish (es) | 100.0 | 0.000 | 99.9 | 0.009 |
| Swedish (sv) | 100.0 | 0.000 | 99.7 | 0.020 |
| Bokmål (nb) | 99.7 | 0.009 | 99.5 | 0.003 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.003 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 99.6 | 0.023 |
| Catalan (ca) | 100.0 | 0.000 | 99.9 | 0.009 |
| Icelandic (is) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 2,723 | 87.2 | 77.4 | – | – | – | – |
| thresholds tuned by us | 2,723 | 96.2 | 92.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 87.2 | 0.000 | 96.2 | 0.000 |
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
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.073 | – | 0.073 |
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
| best label | 2,477 | 2 | 77.0 |
| thresholds tuned by us | 2,477 | 2 | 52.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 70.5 | 45.5 |
| SRB | 83.4 | 59.4 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 9,994 | 96.7 | 95.4 | – | – | – | – |
| thresholds tuned by us | 9,994 | 96.8 | 94.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.000 |
| Czech (cs) | – | 0.000 | – | 0.000 |
| Danish (da) | 95.6 | 1.061 | 95.9 | 1.035 |
| Dutch (nl) | – | 0.020 | – | 0.110 |
| English (en) | – | 0.720 | – | 0.230 |
| Estonian (et) | – | 0.000 | – | 0.010 |
| Finnish (fi) | – | 0.060 | – | 0.140 |
| French (fr) | – | 0.110 | – | 0.520 |
| German (de) | – | 0.290 | – | 0.630 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.040 | – | 0.150 |
| Irish (ga) | – | 0.000 | – | 0.030 |
| Italian (it) | – | 0.140 | – | 0.360 |
| Latvian (lv) | – | 0.000 | – | 0.010 |
| Lithuanian (lt) | – | 0.010 | – | 0.010 |
| Maltese (mt) | – | 0.020 | – | 0.030 |
| Polish (pl) | – | 0.000 | – | 0.070 |
| Portuguese (pt) | – | 0.030 | – | 0.280 |
| Romanian (ro) | – | 0.020 | – | 0.020 |
| Slovak (sk) | – | 0.000 | – | 0.010 |
| Slovenian (sl) | – | 0.020 | – | 0.010 |
| Spanish (es) | – | 0.610 | – | 1.011 |
| Swedish (sv) | 96.7 | 0.160 | 96.3 | 1.001 |
| Bokmål (nb) | 96.2 | 1.229 | 96.5 | 0.508 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.010 | – | 0.070 |
| Catalan (ca) | – | 0.030 | – | 0.220 |
| Icelandic (is) | 98.4 | 0.040 | 98.5 | 0.080 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 0.2 |
| thresholds tuned by us | 2,444 | 1 | 0.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 0.2 | 0.4 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 10,429 | 87.5 | 95.5 | – | – | – | – |
| thresholds tuned by us | 10,429 | 85.6 | 93.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.3 | 0.048 | 93.6 | 0.087 |
| Croatian (hr) | – | 0.010 | – | 0.029 |
| Czech (cs) | 97.8 | 0.030 | 98.1 | 0.020 |
| Danish (da) | – | 0.201 | – | 0.077 |
| Dutch (nl) | 98.4 | 0.101 | 95.6 | 0.423 |
| English (en) | 90.0 | 0.262 | 81.6 | 0.121 |
| Estonian (et) | 94.3 | 0.000 | 95.2 | 0.000 |
| Finnish (fi) | 98.2 | 0.151 | 93.7 | 0.665 |
| French (fr) | 95.1 | 0.071 | 94.8 | 0.312 |
| German (de) | 94.3 | 0.030 | 94.5 | 0.252 |
| Greek (el) | 72.7 | 0.000 | 71.4 | 0.019 |
| Hungarian (hu) | – | 0.048 | – | 0.278 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.000 |
| Italian (it) | 96.8 | 0.101 | 94.5 | 0.423 |
| Latvian (lv) | 98.8 | 0.000 | 99.2 | 0.010 |
| Lithuanian (lt) | – | 0.125 | – | 0.211 |
| Maltese (mt) | – | 0.000 | – | 0.105 |
| Polish (pl) | 20.0 | 0.077 | 10.5 | 0.163 |
| Portuguese (pt) | 96.3 | 0.071 | 93.8 | 0.504 |
| Romanian (ro) | – | 0.230 | – | 0.911 |
| Slovak (sk) | – | 0.067 | – | 0.038 |
| Slovenian (sl) | – | 0.077 | – | 0.048 |
| Spanish (es) | 92.9 | 0.030 | 94.0 | 0.161 |
| Swedish (sv) | – | 0.029 | – | 0.144 |
| Bokmål (nb) | – | 0.163 | – | 0.019 |
| Russian (ru) | 97.2 | 0.050 | 98.2 | 0.060 |
| Japanese (ja) | 97.6 | 0.030 | 97.6 | 0.071 |
| Chinese (zh) | 99.4 | 0.074 | 99.3 | 0.106 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.5 | 0.000 | 99.7 | 0.012 |
| Turkish (tr) | 97.7 | 0.101 | 92.4 | 0.695 |
| Catalan (ca) | 94.2 | 0.077 | 86.7 | 0.252 |
| Icelandic (is) | – | 0.010 | – | 0.057 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 80.7 |
| thresholds tuned by us | 25,407 | 79 | 76.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| ltg | 0.0 | 0.0 |
| pcm | 0.0 | 50.0 |
| tuk | 9.1 | 0.0 |
| wuu | 0.2 | 0.2 |
| yue | 1.9 | 0.9 |
| azj | 13.4 | 4.8 |
| aze | 27.6 | 6.9 |
| crh | 24.9 | 10.9 |
| fro | 53.8 | 12.8 |
| vec | 31.8 | 13.6 |
| ext | 42.9 | 14.3 |
| kab | 32.8 | 19.8 |
| fry | 50.6 | 22.0 |
| lij | 46.9 | 28.6 |
| arg | 62.2 | 33.0 |
| nyn | 60.0 | 60.0 |
| gug | 78.6 | 68.6 |
| rcf | 81.3 | 72.3 |
| nso | 79.8 | 74.8 |
| fuv | 86.1 | 75.0 |
| gcf | 87.5 | 75.0 |
| guw | 75.0 | 75.0 |
| zul | 75.0 | 75.0 |
| sna | 84.6 | 78.8 |
| afr | 87.5 | 79.5 |
| acf | 90.2 | 84.4 |
| hau | 91.8 | 88.6 |
| tha | 98.6 | 89.0 |
| lat | 98.0 | 89.8 |
| gla | 95.2 | 90.0 |
| gcr | 96.4 | 90.1 |
| gaz | 90.9 | 90.9 |
| sot | 94.6 | 91.0 |
| ibo | 92.3 | 92.3 |
| bre | 95.0 | 93.2 |
| oci | 95.6 | 93.4 |
| bak | 93.5 | 93.5 |
| tat | 96.0 | 93.6 |
| mlg | 96.0 | 94.2 |
| yor | 96.6 | 94.2 |
| urd | 96.1 | 94.6 |
| lug | 97.0 | 95.2 |
| jav | 97.8 | 95.4 |
| uzb | 97.8 | 95.6 |
| guj | 99.2 | 96.0 |
| orm | 97.4 | 96.2 |
| bcl | 98.2 | 96.3 |
| bik | 97.4 | 96.4 |
| ben | 99.6 | 96.6 |
| heb | 98.8 | 96.8 |
| pan | 99.2 | 96.8 |
| swa | 97.6 | 96.8 |
| tgl | 98.4 | 96.8 |
| kan | 99.0 | 97.4 |
| xho | 97.6 | 97.4 |
| amh | 99.6 | 98.0 |
| mal | 99.4 | 98.2 |
| swh | 98.8 | 98.2 |
| fil | 98.3 | 100.0 |
| kik | 98.4 | 98.4 |
| asm | 100.0 | 98.6 |
| hin | 100.0 | 98.6 |
| ind | 98.8 | 98.8 |
| msa | 99.0 | 98.8 |
| ory | 98.8 | 99.0 |
| san | 99.6 | 99.0 |
| vie | 99.0 | 99.0 |
| zsm | 99.1 | 99.4 |
| tel | 99.8 | 99.4 |
| mar | 99.8 | 99.6 |
| fas | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| lin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
