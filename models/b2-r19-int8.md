# B2 round 19, int8

[All models](../README.md)

Our published B2: a Transformer that reads bytes, 34 languages, 3.3 MB.

Weights: [SylvainSouche/langid-32-b2](https://huggingface.co/SylvainSouche/langid-32-b2/tree/9350d6a8dfcf5e8af7ce09e73ee41b968971da33)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 120,476 | 98.8 | 98.9 | 95.8 | 93.8 | 92.1 | 88.6 |
| best label | 120,476 | 80.2 | 98.6 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 98.7 | 0.050 | 76.0 | 0.014 |
| Croatian (hr) | 97.0 | 0.054 | 67.9 | 0.009 |
| Czech (cs) | 98.5 | 0.034 | 74.8 | 0.011 |
| Danish (da) | 97.3 | 0.075 | 76.0 | 0.035 |
| Dutch (nl) | 99.3 | 0.017 | 78.1 | 0.002 |
| English (en) | 97.2 | 0.138 | 75.3 | 0.041 |
| Estonian (et) | 99.1 | 0.030 | 80.8 | 0.006 |
| Finnish (fi) | 99.0 | 0.020 | 74.2 | 0.003 |
| French (fr) | 99.2 | 0.046 | 84.0 | 0.012 |
| German (de) | 99.1 | 0.046 | 81.6 | 0.012 |
| Greek (el) | 99.6 | 0.018 | 85.1 | 0.006 |
| Hungarian (hu) | 99.5 | 0.022 | 90.4 | 0.008 |
| Irish (ga) | 99.6 | 0.019 | 85.6 | 0.002 |
| Italian (it) | 98.7 | 0.056 | 75.5 | 0.012 |
| Latvian (lv) | 99.7 | 0.009 | 81.9 | 0.003 |
| Lithuanian (lt) | 99.4 | 0.033 | 88.6 | 0.004 |
| Maltese (mt) | 99.7 | 0.006 | 83.7 | 0.003 |
| Polish (pl) | 99.5 | 0.024 | 80.5 | 0.009 |
| Portuguese (pt) | 98.5 | 0.050 | 78.8 | 0.022 |
| Romanian (ro) | 99.4 | 0.034 | 83.4 | 0.009 |
| Slovak (sk) | 98.4 | 0.091 | 68.9 | 0.038 |
| Slovenian (sl) | 97.9 | 0.117 | 84.5 | 0.021 |
| Spanish (es) | 97.9 | 0.080 | 69.9 | 0.026 |
| Swedish (sv) | 98.9 | 0.038 | 83.5 | 0.014 |
| Bokmål (nb) | 95.4 | 0.205 | 68.5 | 0.057 |
| Nynorsk (nn) | 97.3 | 0.133 | 71.5 | 0.036 |
| Russian (ru) | 98.8 | 0.053 | 75.4 | 0.011 |
| Japanese (ja) | 99.8 | 0.011 | 91.8 | 0.004 |
| Chinese (zh) | 99.6 | 0.003 | 78.9 | 0.001 |
| Korean (ko) | 99.4 | 0.004 | 95.2 | 0.002 |
| Arabic (ar) | 100.0 | 0.003 | 89.0 | 0.000 |
| Turkish (tr) | 99.6 | 0.007 | 74.9 | 0.002 |
| Catalan (ca) | 99.4 | 0.021 | 85.4 | 0.004 |
| Icelandic (is) | 99.6 | 0.004 | 87.0 | 0.004 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 97.6 |
| best label | 39,800 | 189 | 98.1 |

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
| ccp_Cakm | 0.0 | 2.0 |
| mni_Mtei | 0.0 | 0.0 |
| knc_Arab | 15.0 | 15.0 |
| bos_Latn | 25.0 | 64.0 |
| gug_Latn | 87.0 | 93.5 |
| crh_Latn | 94.0 | 95.5 |
| mfe_Latn | 95.5 | 99.0 |
| arb_Latn | 96.0 | 96.5 |
| kmr_Latn | 96.5 | 99.5 |
| yue_Hant | 96.5 | 97.0 |
| kea_Latn | 97.0 | 99.5 |
| ltg_Latn | 97.5 | 97.0 |
| lld_Latn | 97.5 | 99.0 |
| lij_Latn | 98.0 | 99.0 |
| mkd_Cyrl | 99.0 | 98.0 |
| plt_Latn | 98.0 | 98.5 |
| twi_Latn_asan1239 | 98.0 | 100.0 |
| ast_Latn | 98.5 | 99.0 |
| azj_Latn | 98.5 | 100.0 |
| epo_Latn | 98.5 | 99.5 |
| ewe_Latn | 98.5 | 100.0 |
| fur_Latn | 98.5 | 100.0 |
| fuv_Latn | 98.5 | 99.5 |
| hat_Latn | 98.5 | 100.0 |
| kaa_Latn | 98.5 | 99.5 |
| lim_Latn | 98.5 | 98.5 |
| lmo_Latn | 98.5 | 98.5 |
| myv_Cyrl | 98.5 | 98.5 |
| taq_Latn | 98.5 | 99.0 |
| uzn_Latn | 98.5 | 99.0 |
| vec_Latn | 98.5 | 99.5 |
| afr_Latn | 99.0 | 99.5 |
| bjn_Arab | 99.0 | 99.0 |
| bug_Latn | 99.0 | 100.0 |
| frp_Latn_savo1253 | 99.0 | 99.0 |
| gaz_Latn | 99.0 | 100.0 |
| kab_Latn | 99.0 | 100.0 |
| kik_Latn | 99.0 | 100.0 |
| kir_Cyrl | 99.0 | 100.0 |
| lld_Latn_gard1241 | 99.0 | 100.0 |
| ltz_Latn | 99.0 | 100.0 |
| oci_Latn_aran1260 | 99.0 | 99.0 |
| pap_Latn | 99.0 | 100.0 |
| quy_Latn | 99.0 | 99.5 |
| snd_Arab | 99.0 | 99.5 |
| srd_Latn | 99.0 | 99.5 |
| sun_Latn | 99.0 | 99.5 |
| ukr_Cyrl | 99.0 | 99.5 |
| ace_Arab | 99.5 | 100.0 |
| ace_Latn | 99.5 | 100.0 |
| als_Latn | 99.5 | 100.0 |
| arg_Latn | 99.5 | 99.5 |
| bem_Latn | 99.5 | 100.0 |
| bjn_Latn | 99.5 | 99.5 |
| chv_Cyrl | 99.5 | 99.5 |
| cjk_Latn | 99.5 | 100.0 |
| dyu_Latn | 99.5 | 100.0 |
| eus_Latn | 99.5 | 100.0 |
| fao_Latn | 99.5 | 100.0 |
| glg_Latn | 99.5 | 99.5 |
| ilo_Latn | 99.5 | 99.5 |
| ind_Latn | 99.5 | 99.5 |
| kbp_Latn | 99.5 | 100.0 |
| knc_Latn | 99.5 | 100.0 |
| lmo_Latn_east2276 | 99.5 | 100.0 |
| lua_Latn | 99.5 | 100.0 |
| lug_Latn | 99.5 | 100.0 |
| luo_Latn | 99.5 | 100.0 |
| mhr_Cyrl | 99.5 | 99.5 |
| min_Latn | 99.5 | 100.0 |
| mos_Latn | 99.5 | 100.0 |
| pag_Latn | 99.5 | 100.0 |
| seh_Latn_MZ | 99.5 | 100.0 |
| sna_Latn | 99.5 | 100.0 |
| srp_Cyrl | 99.5 | 100.0 |
| szl_Latn | 99.5 | 99.5 |
| tat_Cyrl | 99.5 | 100.0 |
| tpi_Latn | 99.5 | 100.0 |
| tsn_Latn | 100.0 | 99.5 |
| tso_Latn | 99.5 | 100.0 |
| tyv_Cyrl | 100.0 | 99.5 |
| xho_Latn | 99.5 | 100.0 |
| yor_Latn | 99.5 | 99.5 |
| zsm_Latn | 99.5 | 100.0 |
| zul_Latn | 99.5 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ayr_Latn | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bam_Latn | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bod_Tibt | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| dik_Latn | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| fij_Latn | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| fon_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hau_Latn | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| ibo_Latn | 100.0 | 100.0 |
| jav_Latn | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kam_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khk_Mong | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| kin_Latn | 100.0 | 100.0 |
| kjh_Cyrl | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| ktu_Latn | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| lus_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| min_Arab | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mri_Latn | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nqo_Nkoo | 100.0 | 100.0 |
| nso_Latn | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| nya_Latn_MZ | 100.0 | 100.0 |
| oci_Latn | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| run_Latn | 100.0 | 100.0 |
| sag_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| scn_Latn | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| smo_Latn | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| sot_Latn | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tuk_Latn | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| twi_Latn_akua1239 | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| umb_Latn | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| vmw_Latn | 100.0 | 100.0 |
| war_Latn | 100.0 | 100.0 |
| wol_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 37,444 | 99.5 | 99.1 | – | – | – | – |
| best label | 37,444 | 99.0 | 98.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 99.6 | 0.011 | 99.7 | 0.006 |
| Croatian (hr) | 98.8 | 0.006 | 80.1 | 0.000 |
| Czech (cs) | 99.9 | 0.008 | 100.0 | 0.003 |
| Danish (da) | 98.5 | 0.071 | 99.0 | 0.047 |
| Dutch (nl) | 99.6 | 0.006 | 99.6 | 0.003 |
| English (en) | 99.6 | 0.022 | 99.9 | 0.000 |
| Estonian (et) | 99.8 | 0.000 | 99.7 | 0.000 |
| Finnish (fi) | 99.5 | 0.000 | 99.4 | 0.000 |
| French (fr) | 99.9 | 0.006 | 99.9 | 0.000 |
| German (de) | 99.7 | 0.000 | 99.7 | 0.000 |
| Greek (el) | 99.7 | 0.000 | 99.7 | 0.000 |
| Hungarian (hu) | 100.0 | 0.003 | 100.0 | 0.000 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 99.9 | 0.006 | 100.0 | 0.000 |
| Latvian (lv) | 100.0 | 0.000 | 99.9 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.003 | 100.0 | 0.000 |
| Portuguese (pt) | 99.9 | 0.000 | 99.9 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 99.9 | 0.000 |
| Slovak (sk) | 99.7 | 0.014 | 99.9 | 0.000 |
| Slovenian (sl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Spanish (es) | 99.5 | 0.003 | 99.5 | 0.000 |
| Swedish (sv) | 99.7 | 0.017 | 99.9 | 0.006 |
| Bokmål (nb) | 97.4 | 0.062 | 97.4 | 0.031 |
| Nynorsk (nn) | 95.3 | 0.247 | 96.0 | 0.203 |
| Russian (ru) | 99.7 | 0.000 | 99.7 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 98.9 | 0.000 | 98.8 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.003 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.003 | 99.9 | 0.000 |
| Catalan (ca) | 99.9 | 0.003 | 99.9 | 0.003 |
| Icelandic (is) | 99.7 | 0.003 | 99.6 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 98.8 | 97.5 | – | – | – | – |
| best label | 2,723 | 78.6 | 64.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 98.8 | 0.000 | 78.6 | 0.000 |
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
| Maltese (mt) | – | 0.037 | – | 0.000 |
| Polish (pl) | – | 0.000 | – | 0.000 |
| Portuguese (pt) | – | 0.000 | – | 0.000 |
| Romanian (ro) | – | 0.000 | – | 0.000 |
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.073 | – | 0.073 |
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
| fixed rule | 2,477 | 2 | 44.5 |
| best label | 2,477 | 2 | 88.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 20.7 | 79.3 |
| SRB | 68.3 | 96.8 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 12,516 | 94.9 | 92.1 | – | – | – | – |
| best label | 12,516 | 94.8 | 93.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.040 | – | 0.008 |
| Czech (cs) | – | 0.008 | – | 0.024 |
| Danish (da) | 94.3 | 0.895 | 94.2 | 0.915 |
| Dutch (nl) | – | 0.032 | – | 0.040 |
| English (en) | – | 0.487 | – | 0.344 |
| Estonian (et) | – | 0.008 | – | 0.008 |
| Finnish (fi) | – | 0.032 | – | 0.024 |
| French (fr) | – | 0.088 | – | 0.032 |
| German (de) | – | 0.096 | – | 0.056 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.016 | – | 0.024 |
| Irish (ga) | – | 0.024 | – | 0.016 |
| Italian (it) | – | 0.056 | – | 0.040 |
| Latvian (lv) | – | 0.008 | – | 0.008 |
| Lithuanian (lt) | – | 0.024 | – | 0.032 |
| Maltese (mt) | – | 0.024 | – | 0.016 |
| Polish (pl) | – | 0.080 | – | 0.032 |
| Portuguese (pt) | – | 0.064 | – | 0.024 |
| Romanian (ro) | – | 0.040 | – | 0.000 |
| Slovak (sk) | – | 0.024 | – | 0.040 |
| Slovenian (sl) | – | 0.008 | – | 0.008 |
| Spanish (es) | – | 0.104 | – | 0.096 |
| Swedish (sv) | 95.0 | 0.349 | 94.9 | 0.280 |
| Bokmål (nb) | 92.6 | 1.519 | 92.6 | 1.539 |
| Nynorsk (nn) | 95.4 | 1.381 | 95.2 | 1.321 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.008 |
| Turkish (tr) | – | 0.000 | – | 0.000 |
| Catalan (ca) | – | 0.024 | – | 0.000 |
| Icelandic (is) | 97.0 | 0.050 | 97.0 | 0.070 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 97.2 |
| best label | 2,444 | 1 | 96.9 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 97.2 | 96.9 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 83.6 | 90.1 | – | – | – | – |
| best label | 10,429 | 82.5 | 90.8 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 86.4 | 0.262 | 87.1 | 0.232 |
| Croatian (hr) | – | 0.201 | – | 0.057 |
| Czech (cs) | 96.0 | 0.040 | 95.5 | 0.101 |
| Danish (da) | – | 0.125 | – | 0.221 |
| Dutch (nl) | 96.2 | 0.030 | 96.1 | 0.071 |
| English (en) | 84.6 | 0.332 | 86.8 | 0.232 |
| Estonian (et) | 88.1 | 0.071 | 87.5 | 0.040 |
| Finnish (fi) | 94.0 | 0.020 | 93.1 | 0.040 |
| French (fr) | 93.2 | 0.101 | 93.5 | 0.050 |
| German (de) | 91.7 | 0.081 | 91.5 | 0.071 |
| Greek (el) | 46.2 | 0.029 | 46.2 | 0.029 |
| Hungarian (hu) | – | 0.029 | – | 0.048 |
| Irish (ga) | 0.0 | 0.010 | 0.0 | 0.029 |
| Italian (it) | 93.9 | 0.060 | 94.0 | 0.060 |
| Latvian (lv) | 97.1 | 0.031 | 97.2 | 0.031 |
| Lithuanian (lt) | – | 0.038 | – | 0.048 |
| Maltese (mt) | – | 0.038 | – | 0.057 |
| Polish (pl) | 50.0 | 0.019 | 40.0 | 0.029 |
| Portuguese (pt) | 92.8 | 0.060 | 92.2 | 0.151 |
| Romanian (ro) | – | 0.019 | – | 0.029 |
| Slovak (sk) | – | 0.163 | – | 0.192 |
| Slovenian (sl) | – | 0.019 | – | 0.019 |
| Spanish (es) | 90.2 | 0.111 | 90.1 | 0.131 |
| Swedish (sv) | – | 0.057 | – | 0.153 |
| Bokmål (nb) | – | 0.096 | – | 0.192 |
| Nynorsk (nn) | – | 0.048 | – | 0.057 |
| Russian (ru) | 93.1 | 0.020 | 93.4 | 0.010 |
| Japanese (ja) | 96.3 | 0.131 | 96.7 | 0.121 |
| Chinese (zh) | 95.4 | 0.042 | 95.4 | 0.064 |
| Korean (ko) | 66.7 | 0.077 | 53.3 | 0.134 |
| Arabic (ar) | 99.0 | 0.012 | 98.6 | 0.035 |
| Turkish (tr) | 96.8 | 0.030 | 96.6 | 0.020 |
| Catalan (ca) | 91.1 | 0.048 | 89.6 | 0.077 |
| Icelandic (is) | – | 0.010 | – | 0.029 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 92.7 |
| best label | 25,407 | 79 | 92.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| fro | 15.4 | 15.4 |
| ltg | 47.4 | 47.4 |
| yue | 61.3 | 58.4 |
| nyn | 60.0 | 60.0 |
| wuu | 66.0 | 65.4 |
| ext | 85.7 | 71.4 |
| vec | 86.2 | 86.6 |
| gcf | 87.5 | 87.5 |
| gug | 89.4 | 91.8 |
| afr | 95.5 | 89.8 |
| bre | 90.8 | 91.8 |
| gcr | 91.0 | 91.0 |
| rcf | 91.0 | 91.3 |
| gla | 91.4 | 91.2 |
| acf | 92.6 | 92.8 |
| kab | 94.8 | 93.1 |
| mlg | 93.4 | 93.8 |
| bak | 93.5 | 93.5 |
| sna | 94.8 | 93.6 |
| uzb | 96.0 | 93.6 |
| lat | 98.0 | 93.9 |
| tat | 96.0 | 94.6 |
| hau | 95.6 | 94.8 |
| jav | 96.4 | 94.8 |
| oci | 96.2 | 94.8 |
| kik | 98.4 | 95.2 |
| arg | 95.6 | 95.2 |
| ind | 96.6 | 95.2 |
| tuk | 95.5 | 95.5 |
| lij | 97.3 | 95.9 |
| orm | 96.0 | 96.8 |
| yor | 98.6 | 96.0 |
| urd | 97.5 | 96.1 |
| fry | 96.2 | 97.2 |
| bik | 97.0 | 96.4 |
| crh | 96.8 | 96.5 |
| aze | 96.5 | 96.5 |
| fil | 100.0 | 96.5 |
| vie | 98.4 | 97.0 |
| ibo | 97.0 | 98.8 |
| amh | 97.4 | 97.2 |
| lug | 97.8 | 97.2 |
| msa | 97.8 | 97.2 |
| fuv | 97.2 | 100.0 |
| heb | 98.2 | 97.6 |
| ory | 97.6 | 97.8 |
| zsm | 98.2 | 97.7 |
| xho | 97.8 | 98.2 |
| nso | 99.0 | 98.0 |
| swa | 98.0 | 98.2 |
| tgl | 98.0 | 98.0 |
| lin | 98.2 | 100.0 |
| azj | 98.2 | 98.4 |
| pan | 99.0 | 98.6 |
| tam | 98.8 | 98.8 |
| guj | 98.8 | 99.4 |
| san | 99.0 | 98.8 |
| swh | 98.8 | 98.8 |
| bcl | 99.3 | 98.9 |
| hin | 99.2 | 99.0 |
| asm | 99.1 | 99.5 |
| gom | 99.7 | 99.1 |
| kan | 99.6 | 99.2 |
| mal | 99.2 | 99.6 |
| sot | 99.4 | 99.2 |
| tha | 99.6 | 99.2 |
| ben | 99.4 | 99.6 |
| hbo | 99.6 | 99.4 |
| mar | 99.4 | 99.8 |
| fas | 99.6 | 100.0 |
| ace | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| guw | 100.0 | 100.0 |
| pcm | 100.0 | 100.0 |
| tel | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
