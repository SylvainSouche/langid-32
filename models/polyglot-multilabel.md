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
| fixed rule | 115,429 | 97.6 | 97.3 | 91.1 | 84.4 | 76.8 | 66.3 |
| best label | 115,429 | 80.9 | 98.4 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 96.9 | 0.003 | 79.9 | 0.003 |
| Croatian (hr) | 78.3 | 0.038 | 57.2 | 0.015 |
| Czech (cs) | 96.9 | 0.056 | 75.8 | 0.022 |
| Danish (da) | 96.2 | 0.086 | 77.3 | 0.034 |
| Dutch (nl) | 98.4 | 0.026 | 79.5 | 0.010 |
| English (en) | 92.7 | 0.441 | 80.5 | 0.078 |
| Estonian (et) | 99.1 | 0.010 | 81.8 | 0.004 |
| Finnish (fi) | 99.2 | 0.046 | 85.0 | 0.015 |
| French (fr) | 97.5 | 0.016 | 74.2 | 0.008 |
| German (de) | 97.2 | 0.025 | 77.5 | 0.010 |
| Greek (el) | 99.7 | 0.017 | 91.4 | 0.014 |
| Hungarian (hu) | 99.4 | 0.016 | 81.9 | 0.012 |
| Irish (ga) | 99.6 | 0.002 | 85.6 | 0.002 |
| Italian (it) | 98.1 | 0.027 | 76.4 | 0.015 |
| Latvian (lv) | 99.5 | 0.006 | 85.0 | 0.005 |
| Lithuanian (lt) | 98.9 | 0.052 | 84.7 | 0.021 |
| Maltese (mt) | 99.3 | 0.006 | 86.4 | 0.005 |
| Polish (pl) | 98.9 | 0.024 | 86.4 | 0.014 |
| Portuguese (pt) | 97.3 | 0.018 | 79.1 | 0.006 |
| Romanian (ro) | 99.2 | 0.022 | 80.0 | 0.019 |
| Slovak (sk) | 96.8 | 0.121 | 79.0 | 0.050 |
| Slovenian (sl) | 97.7 | 0.082 | 77.0 | 0.022 |
| Spanish (es) | 95.5 | 0.041 | 74.6 | 0.036 |
| Swedish (sv) | 98.7 | 0.005 | 76.3 | 0.001 |
| Bokmål (nb) | 97.1 | 0.142 | 78.6 | 0.054 |
| Russian (ru) | 99.0 | 0.067 | 79.8 | 0.023 |
| Japanese (ja) | 99.6 | 0.028 | 94.7 | 0.008 |
| Chinese (zh) | 99.1 | 0.062 | 86.4 | 0.005 |
| Korean (ko) | 99.3 | 0.005 | 91.8 | 0.000 |
| Arabic (ar) | 97.1 | 0.005 | 80.3 | 0.002 |
| Turkish (tr) | 99.4 | 0.010 | 83.5 | 0.015 |
| Catalan (ca) | 98.3 | 0.011 | 75.8 | 0.003 |
| Icelandic (is) | 99.9 | 0.004 | 87.7 | 0.002 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 91.8 |
| best label | 39,800 | 189 | 91.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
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
| azj_Latn | 0.0 | 0.5 |
| fao_Latn | 0.0 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| yue_Hant | 0.0 | 0.0 |
| ltg_Latn | 0.5 | 0.5 |
| crh_Latn | 1.5 | 6.0 |
| bjn_Arab | 24.0 | 36.5 |
| tuk_Latn | 29.5 | 24.0 |
| ast_Latn | 32.0 | 29.0 |
| arg_Latn | 30.0 | 33.5 |
| vec_Latn | 43.0 | 35.0 |
| min_Arab | 35.5 | 51.0 |
| ace_Arab | 37.0 | 47.0 |
| taq_Latn | 60.5 | 42.0 |
| kaa_Latn | 61.0 | 45.0 |
| lim_Latn | 45.0 | 53.0 |
| kab_Latn | 68.0 | 51.0 |
| scn_Latn | 76.0 | 58.0 |
| knc_Arab | 64.0 | 61.0 |
| chv_Cyrl | 73.5 | 64.0 |
| lij_Latn | 71.0 | 68.5 |
| bos_Latn | 75.5 | 71.0 |
| ayr_Latn | 85.0 | 76.5 |
| nus_Latn | 96.5 | 79.0 |
| kea_Latn | 85.5 | 83.0 |
| mfe_Latn | 83.5 | 84.0 |
| nso_Latn | 89.0 | 85.0 |
| fur_Latn | 88.5 | 88.5 |
| arb_Latn | 95.5 | 90.0 |
| lld_Latn | 91.5 | 90.5 |
| fij_Latn | 92.5 | 96.5 |
| pap_Latn | 93.0 | 93.5 |
| quy_Latn | 93.0 | 94.5 |
| myv_Cyrl | 94.0 | 93.5 |
| smo_Latn | 96.5 | 93.5 |
| fuv_Latn | 97.5 | 94.5 |
| lld_Latn_gard1241 | 94.5 | 94.5 |
| lus_Latn | 98.5 | 95.0 |
| tpi_Latn | 97.5 | 95.0 |
| dik_Latn | 99.0 | 95.5 |
| srd_Latn | 96.0 | 98.0 |
| gug_Latn | 97.0 | 96.5 |
| lmo_Latn | 97.5 | 97.0 |
| mos_Latn | 99.0 | 97.0 |
| shn_Mymr | 97.0 | 100.0 |
| frp_Latn_savo1253 | 97.5 | 97.5 |
| ewe_Latn | 98.0 | 98.0 |
| kbp_Latn | 100.0 | 98.0 |
| mri_Latn | 99.5 | 98.0 |
| pag_Latn | 98.0 | 98.5 |
| cjk_Latn | 98.5 | 99.5 |
| dyu_Latn | 99.0 | 98.5 |
| gom_Deva | 98.5 | 100.0 |
| min_Latn | 98.5 | 99.5 |
| taq_Tfng | 98.5 | 100.0 |
| glg_Latn | 99.0 | 99.5 |
| kac_Latn | 100.0 | 99.0 |
| khk_Mong | 99.0 | 99.5 |
| kik_Latn | 99.0 | 99.0 |
| luo_Latn | 99.5 | 99.0 |
| tel_Telu | 99.0 | 100.0 |
| tso_Latn_MZ | 99.0 | 99.5 |
| umb_Latn | 99.0 | 99.5 |
| wol_Latn | 99.0 | 99.5 |
| ace_Latn | 100.0 | 99.5 |
| ban_Latn | 99.5 | 100.0 |
| bem_Latn | 99.5 | 100.0 |
| ben_Beng | 99.5 | 100.0 |
| bug_Latn | 100.0 | 99.5 |
| fon_Latn | 99.5 | 99.5 |
| hat_Latn | 99.5 | 100.0 |
| hau_Latn | 99.5 | 99.5 |
| ibo_Latn | 99.5 | 100.0 |
| ilo_Latn | 100.0 | 99.5 |
| kan_Knda | 99.5 | 100.0 |
| khk_Cyrl | 99.5 | 100.0 |
| kmb_Latn | 99.5 | 100.0 |
| ktu_Latn | 99.5 | 99.5 |
| lao_Laoo | 99.5 | 100.0 |
| lmo_Latn_east2276 | 100.0 | 99.5 |
| lua_Latn | 99.5 | 100.0 |
| mhr_Cyrl | 99.5 | 100.0 |
| oci_Latn_aran1260 | 99.5 | 99.5 |
| run_Latn | 99.5 | 100.0 |
| sag_Latn | 99.5 | 100.0 |
| seh_Latn_MZ | 99.5 | 100.0 |
| sot_Latn | 99.5 | 99.5 |
| tam_Taml | 99.5 | 100.0 |
| tso_Latn | 100.0 | 99.5 |
| tum_Latn | 99.5 | 100.0 |
| twi_Latn_akua1239 | 100.0 | 99.5 |
| twi_Latn_asan1239 | 100.0 | 99.5 |
| afr_Latn | 100.0 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bam_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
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
| gaz_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| ind_Latn | 100.0 | 100.0 |
| jav_Latn | 100.0 | 100.0 |
| kam_Latn | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| kin_Latn | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kjh_Cyrl | 100.0 | 100.0 |
| kmr_Latn | 100.0 | 100.0 |
| knc_Latn | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| ltz_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mkd_Cyrl | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mni_Mtei | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nqo_Nkoo | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| nya_Latn_MZ | 100.0 | 100.0 |
| oci_Latn | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| srp_Cyrl | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tat_Cyrl | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tsn_Latn | 100.0 | 100.0 |
| tyv_Cyrl | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| vmw_Latn | 100.0 | 100.0 |
| war_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| yor_Latn | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 36,432 | 99.2 | 98.8 | – | – | – | – |
| best label | 36,432 | 99.4 | 99.1 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 100.0 | 0.000 |
| Croatian (hr) | 76.4 | 0.000 | 82.1 | 0.000 |
| Czech (cs) | 100.0 | 0.000 | 100.0 | 0.000 |
| Danish (da) | 99.3 | 0.031 | 99.3 | 0.034 |
| Dutch (nl) | 100.0 | 0.000 | 100.0 | 0.000 |
| English (en) | 99.8 | 0.011 | 100.0 | 0.000 |
| Estonian (et) | 100.0 | 0.000 | 100.0 | 0.000 |
| Finnish (fi) | 99.9 | 0.009 | 100.0 | 0.000 |
| French (fr) | 100.0 | 0.003 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.003 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.000 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.003 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 100.0 | 0.000 | 99.9 | 0.000 |
| Romanian (ro) | 100.0 | 0.003 | 100.0 | 0.000 |
| Slovak (sk) | 100.0 | 0.003 | 100.0 | 0.003 |
| Slovenian (sl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Spanish (es) | 100.0 | 0.000 | 100.0 | 0.000 |
| Swedish (sv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Bokmål (nb) | 99.6 | 0.009 | 99.7 | 0.009 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 99.9 | 0.003 | 100.0 | 0.000 |
| Icelandic (is) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 82.7 | 70.5 | – | – | – | – |
| best label | 2,723 | 87.2 | 77.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 82.7 | 0.000 | 87.2 | 0.000 |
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
| fixed rule | 2,477 | 2 | 82.1 |
| best label | 2,477 | 2 | 77.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 76.4 | 70.5 |
| SRB | 87.9 | 83.4 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 96.7 | 94.4 | – | – | – | – |
| best label | 9,994 | 96.7 | 95.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.000 |
| Czech (cs) | – | 0.000 | – | 0.000 |
| Danish (da) | 95.5 | 0.783 | 95.6 | 1.061 |
| Dutch (nl) | – | 0.030 | – | 0.020 |
| English (en) | – | 0.730 | – | 0.720 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.050 | – | 0.060 |
| French (fr) | – | 0.070 | – | 0.110 |
| German (de) | – | 0.190 | – | 0.290 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.010 | – | 0.040 |
| Irish (ga) | – | 0.000 | – | 0.000 |
| Italian (it) | – | 0.100 | – | 0.140 |
| Latvian (lv) | – | 0.010 | – | 0.000 |
| Lithuanian (lt) | – | 0.010 | – | 0.010 |
| Maltese (mt) | – | 0.000 | – | 0.020 |
| Polish (pl) | – | 0.000 | – | 0.000 |
| Portuguese (pt) | – | 0.000 | – | 0.030 |
| Romanian (ro) | – | 0.010 | – | 0.020 |
| Slovak (sk) | – | 0.010 | – | 0.000 |
| Slovenian (sl) | – | 0.010 | – | 0.020 |
| Spanish (es) | – | 0.440 | – | 0.610 |
| Swedish (sv) | 96.7 | 0.134 | 96.7 | 0.160 |
| Bokmål (nb) | 96.3 | 1.069 | 96.2 | 1.229 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.010 | – | 0.010 |
| Catalan (ca) | – | 0.020 | – | 0.030 |
| Icelandic (is) | 98.4 | 0.000 | 98.4 | 0.040 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 13.9 |
| best label | 2,444 | 1 | 0.2 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 13.9 | 0.2 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 87.5 | 93.5 | – | – | – | – |
| best label | 10,429 | 87.5 | 95.5 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.3 | 0.048 | 93.3 | 0.048 |
| Croatian (hr) | – | 0.000 | – | 0.010 |
| Czech (cs) | 97.8 | 0.020 | 97.8 | 0.030 |
| Danish (da) | – | 0.048 | – | 0.201 |
| Dutch (nl) | 98.6 | 0.081 | 98.4 | 0.101 |
| English (en) | 84.8 | 0.493 | 90.0 | 0.262 |
| Estonian (et) | 94.1 | 0.000 | 94.3 | 0.000 |
| Finnish (fi) | 98.4 | 0.121 | 98.2 | 0.151 |
| French (fr) | 92.7 | 0.081 | 95.1 | 0.071 |
| German (de) | 91.7 | 0.030 | 94.3 | 0.030 |
| Greek (el) | 66.7 | 0.010 | 72.7 | 0.000 |
| Hungarian (hu) | – | 0.029 | – | 0.048 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.000 |
| Italian (it) | 95.7 | 0.111 | 96.8 | 0.101 |
| Latvian (lv) | 99.0 | 0.000 | 98.8 | 0.000 |
| Lithuanian (lt) | – | 0.105 | – | 0.125 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | 40.0 | 0.029 | 20.0 | 0.077 |
| Portuguese (pt) | 95.1 | 0.050 | 96.3 | 0.071 |
| Romanian (ro) | – | 0.038 | – | 0.230 |
| Slovak (sk) | – | 0.029 | – | 0.067 |
| Slovenian (sl) | – | 0.038 | – | 0.077 |
| Spanish (es) | 90.3 | 0.030 | 92.9 | 0.030 |
| Swedish (sv) | – | 0.029 | – | 0.029 |
| Bokmål (nb) | – | 0.029 | – | 0.163 |
| Russian (ru) | 96.8 | 0.010 | 97.2 | 0.050 |
| Japanese (ja) | 97.4 | 0.050 | 97.6 | 0.030 |
| Chinese (zh) | 99.4 | 0.085 | 99.4 | 0.074 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.5 | 0.012 | 99.5 | 0.000 |
| Turkish (tr) | 98.2 | 0.060 | 97.7 | 0.101 |
| Catalan (ca) | 95.7 | 0.029 | 94.2 | 0.077 |
| Icelandic (is) | – | 0.010 | – | 0.010 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 85.2 |
| best label | 25,407 | 79 | 80.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| ltg | 0.0 | 0.0 |
| pcm | 100.0 | 0.0 |
| wuu | 0.2 | 0.2 |
| yue | 3.3 | 1.9 |
| tuk | 27.3 | 9.1 |
| azj | 11.6 | 13.4 |
| aze | 13.8 | 27.6 |
| crh | 26.7 | 24.9 |
| vec | 46.8 | 31.8 |
| kab | 54.3 | 32.8 |
| fry | 41.6 | 50.6 |
| ext | 71.4 | 42.9 |
| lij | 60.5 | 46.9 |
| fro | 69.2 | 53.8 |
| nyn | 100.0 | 60.0 |
| arg | 70.8 | 62.2 |
| guw | 100.0 | 75.0 |
| zul | 100.0 | 75.0 |
| gug | 85.8 | 78.6 |
| nso | 87.9 | 79.8 |
| rcf | 86.0 | 81.3 |
| sna | 92.2 | 84.6 |
| fuv | 88.9 | 86.1 |
| afr | 90.9 | 87.5 |
| gcf | 91.7 | 87.5 |
| acf | 93.6 | 90.2 |
| gaz | 90.9 | 90.9 |
| hau | 95.8 | 91.8 |
| ibo | 100.0 | 92.3 |
| bak | 93.5 | 93.5 |
| sot | 96.4 | 94.6 |
| bre | 96.8 | 95.0 |
| gla | 97.6 | 95.2 |
| oci | 96.6 | 95.6 |
| mlg | 97.8 | 96.0 |
| tat | 96.4 | 96.0 |
| urd | 97.1 | 96.1 |
| gcr | 96.4 | 96.4 |
| yor | 97.4 | 96.6 |
| lug | 99.2 | 97.0 |
| ory | 97.0 | 98.8 |
| bik | 98.8 | 97.4 |
| orm | 99.2 | 97.4 |
| tha | 97.4 | 98.6 |
| swa | 98.4 | 97.6 |
| xho | 98.0 | 97.6 |
| jav | 98.6 | 97.8 |
| pan | 97.8 | 99.2 |
| uzb | 98.0 | 97.8 |
| lat | 98.0 | 98.0 |
| amh | 98.0 | 99.6 |
| bcl | 98.5 | 98.2 |
| tgl | 98.2 | 98.4 |
| fil | 98.3 | 98.3 |
| kik | 100.0 | 98.4 |
| heb | 98.4 | 98.8 |
| mal | 98.4 | 99.4 |
| ben | 98.6 | 99.6 |
| ind | 99.6 | 98.8 |
| kan | 98.8 | 99.0 |
| swh | 99.4 | 98.8 |
| guj | 99.0 | 99.2 |
| msa | 99.6 | 99.0 |
| vie | 99.4 | 99.0 |
| zsm | 99.4 | 99.1 |
| hin | 99.4 | 100.0 |
| asm | 99.5 | 100.0 |
| fas | 99.6 | 99.8 |
| san | 99.8 | 99.6 |
| mar | 99.8 | 99.8 |
| tel | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| lin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
