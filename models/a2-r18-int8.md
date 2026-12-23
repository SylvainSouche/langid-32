# A2 round 18, int8

[All models](../README.md)

Our published A2: hashed character n-gram embeddings with one hidden layer, 34 languages, 4.5 MB.

Weights: [SylvainSouche/langid-32-a2](https://huggingface.co/SylvainSouche/langid-32-a2/tree/895dba3c2b744a0826e0d3abc962be79bae0809d)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 120,476 | 97.1 | 98.0 | 88.2 | 78.9 | 64.1 | 42.9 |
| best label | 120,476 | 80.3 | 98.3 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 97.6 | 0.047 | 76.1 | 0.003 |
| Croatian (hr) | 93.1 | 0.046 | 67.2 | 0.007 |
| Czech (cs) | 96.3 | 0.121 | 83.0 | 0.027 |
| Danish (da) | 93.9 | 0.175 | 77.3 | 0.017 |
| Dutch (nl) | 98.4 | 0.018 | 81.0 | 0.003 |
| English (en) | 93.1 | 0.358 | 77.2 | 0.060 |
| Estonian (et) | 98.0 | 0.022 | 83.1 | 0.001 |
| Finnish (fi) | 97.8 | 0.014 | 78.7 | 0.002 |
| French (fr) | 98.0 | 0.048 | 82.0 | 0.008 |
| German (de) | 97.8 | 0.054 | 82.3 | 0.009 |
| Greek (el) | 99.4 | 0.009 | 79.5 | 0.003 |
| Hungarian (hu) | 98.7 | 0.023 | 88.2 | 0.005 |
| Irish (ga) | 98.9 | 0.012 | 86.5 | 0.002 |
| Italian (it) | 97.1 | 0.057 | 80.7 | 0.009 |
| Latvian (lv) | 98.7 | 0.017 | 83.1 | 0.003 |
| Lithuanian (lt) | 98.4 | 0.047 | 87.1 | 0.009 |
| Maltese (mt) | 98.8 | 0.013 | 91.2 | 0.003 |
| Polish (pl) | 98.3 | 0.025 | 84.1 | 0.009 |
| Portuguese (pt) | 96.4 | 0.087 | 80.3 | 0.016 |
| Romanian (ro) | 98.1 | 0.041 | 83.6 | 0.011 |
| Slovak (sk) | 93.8 | 0.150 | 76.1 | 0.042 |
| Slovenian (sl) | 96.1 | 0.157 | 82.2 | 0.021 |
| Spanish (es) | 95.0 | 0.123 | 74.6 | 0.017 |
| Swedish (sv) | 97.2 | 0.072 | 84.4 | 0.007 |
| Bokmål (nb) | 91.7 | 0.324 | 69.3 | 0.051 |
| Nynorsk (nn) | 94.8 | 0.241 | 76.8 | 0.042 |
| Russian (ru) | 98.0 | 0.085 | 77.2 | 0.010 |
| Japanese (ja) | 98.3 | 0.030 | 77.9 | 0.004 |
| Chinese (zh) | 95.1 | 0.096 | 70.5 | 0.009 |
| Korean (ko) | 98.3 | 0.008 | 79.7 | 0.001 |
| Arabic (ar) | 99.7 | 0.003 | 79.4 | 0.001 |
| Turkish (tr) | 98.9 | 0.006 | 81.3 | 0.000 |
| Catalan (ca) | 97.9 | 0.058 | 84.0 | 0.005 |
| Icelandic (is) | 99.3 | 0.015 | 83.0 | 0.002 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 95.3 |
| best label | 39,800 | 189 | 95.5 |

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
| knc_Arab | 3.0 | 3.0 |
| ccp_Cakm | 18.5 | 17.5 |
| nqo_Nkoo | 17.5 | 17.5 |
| bjn_Arab | 22.5 | 22.5 |
| mni_Mtei | 22.5 | 22.5 |
| bos_Latn | 27.0 | 71.5 |
| lao_Laoo | 30.0 | 29.5 |
| khk_Mong | 34.5 | 33.0 |
| ace_Arab | 46.5 | 46.5 |
| min_Arab | 70.0 | 70.0 |
| yue_Hant | 84.0 | 84.5 |
| arb_Latn | 89.5 | 89.5 |
| gug_Latn | 90.5 | 90.5 |
| mfe_Latn | 91.0 | 90.5 |
| vec_Latn | 91.5 | 91.5 |
| crh_Latn | 92.0 | 92.0 |
| ltg_Latn | 92.0 | 92.0 |
| szl_Latn | 93.0 | 93.0 |
| nus_Latn | 94.0 | 94.0 |
| fon_Latn | 95.0 | 95.0 |
| ydd_Hebr | 95.0 | 95.0 |
| fur_Latn | 96.5 | 96.0 |
| kbp_Latn | 96.0 | 96.0 |
| kea_Latn | 96.0 | 96.0 |
| lim_Latn | 96.0 | 96.0 |
| afr_Latn | 96.5 | 96.5 |
| yor_Latn | 96.5 | 96.5 |
| arg_Latn | 97.5 | 97.5 |
| ast_Latn | 97.5 | 99.0 |
| epo_Latn | 97.5 | 97.5 |
| kik_Latn | 97.5 | 97.5 |
| lld_Latn | 97.5 | 97.5 |
| mkd_Cyrl | 97.5 | 97.5 |
| azj_Latn | 98.0 | 98.0 |
| chv_Cyrl | 98.0 | 98.0 |
| frp_Latn_savo1253 | 98.0 | 98.0 |
| glg_Latn | 98.0 | 98.5 |
| ibo_Latn | 98.0 | 98.0 |
| lij_Latn | 98.0 | 98.0 |
| ayr_Latn | 98.5 | 98.5 |
| kaa_Latn | 98.5 | 98.5 |
| kam_Latn | 98.5 | 98.5 |
| pag_Latn | 98.5 | 98.5 |
| pap_Latn | 98.5 | 98.5 |
| plt_Latn | 98.5 | 98.5 |
| snd_Arab | 98.5 | 98.5 |
| swh_Latn | 98.5 | 98.5 |
| taq_Latn | 98.5 | 98.5 |
| twi_Latn_akua1239 | 98.5 | 98.5 |
| bam_Latn | 99.0 | 99.0 |
| dik_Latn | 99.5 | 99.0 |
| fao_Latn | 99.0 | 99.5 |
| fij_Latn | 99.0 | 99.0 |
| fuv_Latn | 99.0 | 99.0 |
| hau_Latn | 99.0 | 99.0 |
| ilo_Latn | 99.0 | 99.0 |
| kin_Latn | 99.0 | 99.0 |
| kmr_Latn | 99.0 | 99.0 |
| lld_Latn_gard1241 | 99.0 | 99.0 |
| ltz_Latn | 99.0 | 99.0 |
| luo_Latn | 99.0 | 99.0 |
| nso_Latn | 99.0 | 99.0 |
| scn_Latn | 99.0 | 99.0 |
| srd_Latn | 99.0 | 99.0 |
| tsn_Latn | 99.0 | 99.0 |
| twi_Latn_asan1239 | 99.0 | 99.0 |
| war_Latn | 99.0 | 99.0 |
| xho_Latn | 99.0 | 99.0 |
| ace_Latn | 99.5 | 99.5 |
| amh_Ethi | 99.5 | 99.5 |
| ban_Latn | 99.5 | 99.5 |
| bem_Latn | 99.5 | 99.5 |
| bug_Latn | 99.5 | 99.5 |
| cym_Latn | 99.5 | 99.5 |
| dyu_Latn | 99.5 | 99.5 |
| eus_Latn | 99.5 | 99.5 |
| ewe_Latn | 99.5 | 99.5 |
| hat_Latn | 99.5 | 99.5 |
| heb_Hebr | 99.5 | 99.5 |
| ind_Latn | 99.5 | 99.5 |
| jav_Latn | 99.5 | 99.5 |
| kab_Latn | 99.5 | 99.5 |
| kas_Arab | 99.5 | 99.5 |
| khm_Khmr | 99.5 | 99.5 |
| kmb_Latn | 99.5 | 99.5 |
| lmo_Latn | 99.5 | 99.5 |
| mhr_Cyrl | 99.5 | 99.5 |
| mos_Latn | 99.5 | 99.5 |
| nya_Latn_MZ | 99.5 | 99.5 |
| oci_Latn_aran1260 | 99.5 | 99.5 |
| run_Latn | 99.5 | 99.5 |
| sat_Olck | 99.5 | 99.5 |
| ssw_Latn | 99.5 | 99.5 |
| tha_Thai | 99.5 | 99.5 |
| tpi_Latn | 99.5 | 99.5 |
| tso_Latn_MZ | 99.5 | 99.5 |
| tum_Latn | 99.5 | 99.5 |
| umb_Latn | 99.5 | 99.5 |
| uzn_Latn | 99.5 | 99.5 |
| als_Latn | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| bod_Tibt | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| cjk_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| gaz_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kjh_Cyrl | 100.0 | 100.0 |
| knc_Latn | 100.0 | 100.0 |
| ktu_Latn | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| lmo_Latn_east2276 | 100.0 | 100.0 |
| lua_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
| lus_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| min_Latn | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mri_Latn | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| myv_Cyrl | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| oci_Latn | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| quy_Latn | 100.0 | 100.0 |
| sag_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| smo_Latn | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| sot_Latn | 100.0 | 100.0 |
| srp_Cyrl | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tat_Cyrl | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tso_Latn | 100.0 | 100.0 |
| tuk_Latn | 100.0 | 100.0 |
| tyv_Cyrl | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| vmw_Latn | 100.0 | 100.0 |
| wol_Latn | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 37,444 | 99.4 | 98.7 | – | – | – | – |
| best label | 37,444 | 98.9 | 98.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.003 | 100.0 | 0.003 |
| Croatian (hr) | 97.9 | 0.011 | 79.0 | 0.006 |
| Czech (cs) | 99.9 | 0.003 | 100.0 | 0.000 |
| Danish (da) | 98.1 | 0.085 | 99.0 | 0.033 |
| Dutch (nl) | 99.8 | 0.006 | 99.9 | 0.000 |
| English (en) | 99.5 | 0.025 | 100.0 | 0.000 |
| Estonian (et) | 99.9 | 0.003 | 99.9 | 0.000 |
| Finnish (fi) | 99.9 | 0.000 | 99.9 | 0.000 |
| French (fr) | 99.9 | 0.000 | 99.9 | 0.000 |
| German (de) | 99.9 | 0.008 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.003 | 100.0 | 0.000 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 99.9 | 0.008 | 100.0 | 0.000 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.003 | 100.0 | 0.000 |
| Polish (pl) | 99.9 | 0.000 | 99.9 | 0.000 |
| Portuguese (pt) | 99.8 | 0.006 | 99.9 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 99.7 | 0.011 | 99.9 | 0.003 |
| Slovenian (sl) | 99.8 | 0.011 | 100.0 | 0.000 |
| Spanish (es) | 99.2 | 0.036 | 99.9 | 0.000 |
| Swedish (sv) | 99.6 | 0.017 | 99.9 | 0.003 |
| Bokmål (nb) | 97.1 | 0.090 | 96.5 | 0.048 |
| Nynorsk (nn) | 93.2 | 0.368 | 94.2 | 0.299 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 99.5 | 0.030 | 99.8 | 0.011 |
| Chinese (zh) | 96.3 | 0.000 | 96.3 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 99.9 | 0.003 | 100.0 | 0.000 |
| Catalan (ca) | 99.9 | 0.009 | 99.9 | 0.000 |
| Icelandic (is) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 98.0 | 95.9 | – | – | – | – |
| best label | 2,723 | 79.7 | 66.3 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 98.0 | 0.000 | 79.7 | 0.000 |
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
| Slovenian (sl) | – | 0.294 | – | 0.000 |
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
| fixed rule | 2,477 | 2 | 51.7 |
| best label | 2,477 | 2 | 89.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 29.7 | 81.3 |
| SRB | 73.6 | 96.8 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 12,516 | 95.2 | 91.6 | – | – | – | – |
| best label | 12,516 | 95.3 | 93.1 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.016 | – | 0.000 |
| Czech (cs) | – | 0.024 | – | 0.016 |
| Danish (da) | 93.9 | 0.636 | 94.3 | 0.467 |
| Dutch (nl) | – | 0.008 | – | 0.000 |
| English (en) | – | 0.791 | – | 0.288 |
| Estonian (et) | – | 0.008 | – | 0.000 |
| Finnish (fi) | – | 0.032 | – | 0.016 |
| French (fr) | – | 0.104 | – | 0.024 |
| German (de) | – | 0.056 | – | 0.024 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.024 | – | 0.008 |
| Irish (ga) | – | 0.040 | – | 0.024 |
| Italian (it) | – | 0.056 | – | 0.032 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.016 | – | 0.016 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.000 | – | 0.000 |
| Portuguese (pt) | – | 0.032 | – | 0.008 |
| Romanian (ro) | – | 0.032 | – | 0.024 |
| Slovak (sk) | – | 0.016 | – | 0.008 |
| Slovenian (sl) | – | 0.016 | – | 0.016 |
| Spanish (es) | – | 0.248 | – | 0.160 |
| Swedish (sv) | 96.1 | 0.260 | 96.2 | 0.160 |
| Bokmål (nb) | 92.6 | 1.189 | 92.5 | 1.109 |
| Nynorsk (nn) | 95.4 | 1.131 | 95.4 | 1.131 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.008 | – | 0.000 |
| Korean (ko) | – | 0.008 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.000 | – | 0.000 |
| Catalan (ca) | – | 0.040 | – | 0.008 |
| Icelandic (is) | 98.0 | 0.020 | 98.0 | 0.010 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 96.1 |
| best label | 2,444 | 1 | 96.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 96.1 | 96.7 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 82.4 | 90.2 | – | – | – | – |
| best label | 10,429 | 83.9 | 91.5 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 90.8 | 0.116 | 92.5 | 0.077 |
| Croatian (hr) | – | 0.038 | – | 0.000 |
| Czech (cs) | 96.1 | 0.091 | 96.2 | 0.060 |
| Danish (da) | – | 0.144 | – | 0.057 |
| Dutch (nl) | 96.6 | 0.030 | 96.8 | 0.010 |
| English (en) | 86.2 | 0.363 | 87.7 | 0.161 |
| Estonian (et) | 89.1 | 0.111 | 89.7 | 0.050 |
| Finnish (fi) | 96.5 | 0.030 | 96.7 | 0.010 |
| French (fr) | 92.5 | 0.252 | 94.0 | 0.060 |
| German (de) | 91.3 | 0.151 | 92.0 | 0.060 |
| Greek (el) | 72.7 | 0.000 | 72.7 | 0.000 |
| Hungarian (hu) | – | 0.096 | – | 0.019 |
| Irish (ga) | 0.0 | 0.048 | 0.0 | 0.010 |
| Italian (it) | 94.5 | 0.050 | 94.8 | 0.040 |
| Latvian (lv) | 98.6 | 0.021 | 98.7 | 0.010 |
| Lithuanian (lt) | – | 0.115 | – | 0.077 |
| Maltese (mt) | – | 0.019 | – | 0.029 |
| Polish (pl) | 25.0 | 0.057 | 40.0 | 0.029 |
| Portuguese (pt) | 92.8 | 0.091 | 93.3 | 0.030 |
| Romanian (ro) | – | 0.057 | – | 0.038 |
| Slovak (sk) | – | 0.144 | – | 0.077 |
| Slovenian (sl) | – | 0.115 | – | 0.048 |
| Spanish (es) | 90.9 | 0.151 | 91.5 | 0.071 |
| Swedish (sv) | – | 0.057 | – | 0.038 |
| Bokmål (nb) | – | 0.086 | – | 0.029 |
| Nynorsk (nn) | – | 0.096 | – | 0.048 |
| Russian (ru) | 95.9 | 0.020 | 95.6 | 0.020 |
| Japanese (ja) | 93.8 | 0.232 | 94.4 | 0.151 |
| Chinese (zh) | 93.2 | 0.159 | 93.2 | 0.096 |
| Korean (ko) | 29.6 | 0.144 | 36.4 | 0.096 |
| Arabic (ar) | 99.1 | 0.012 | 99.1 | 0.000 |
| Turkish (tr) | 96.3 | 0.040 | 96.0 | 0.050 |
| Catalan (ca) | 91.8 | 0.116 | 95.1 | 0.039 |
| Icelandic (is) | – | 0.029 | – | 0.010 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 89.8 |
| best label | 25,407 | 79 | 89.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| fro | 7.7 | 7.7 |
| wuu | 23.8 | 23.8 |
| ltg | 39.5 | 39.5 |
| pcm | 50.0 | 50.0 |
| yue | 64.4 | 64.4 |
| lin | 65.5 | 65.5 |
| ext | 71.4 | 71.4 |
| rcf | 75.3 | 75.6 |
| vec | 81.2 | 81.0 |
| lat | 83.7 | 81.6 |
| gug | 87.0 | 86.4 |
| gcf | 87.5 | 87.5 |
| hbo | 88.6 | 88.6 |
| bak | 91.3 | 89.1 |
| gla | 90.0 | 90.0 |
| acf | 90.6 | 90.2 |
| afr | 92.0 | 90.9 |
| bre | 91.8 | 91.6 |
| ory | 92.6 | 92.6 |
| aze | 93.1 | 93.1 |
| jav | 93.6 | 93.6 |
| mlg | 94.0 | 93.6 |
| yor | 93.8 | 93.8 |
| arg | 94.4 | 95.2 |
| sna | 95.0 | 94.4 |
| guj | 95.0 | 94.6 |
| hau | 95.2 | 94.8 |
| tha | 94.8 | 94.8 |
| crh | 94.8 | 94.8 |
| kab | 94.8 | 94.8 |
| zsm | 95.0 | 95.0 |
| pan | 95.2 | 95.2 |
| tat | 95.2 | 95.2 |
| fry | 95.4 | 95.4 |
| tuk | 95.5 | 95.5 |
| tgl | 95.6 | 95.6 |
| uzb | 95.8 | 95.6 |
| bik | 95.8 | 95.8 |
| msa | 95.8 | 95.8 |
| heb | 96.0 | 96.0 |
| kan | 96.0 | 96.0 |
| vie | 96.0 | 96.0 |
| ben | 96.2 | 96.2 |
| asm | 96.2 | 96.7 |
| ind | 96.6 | 96.4 |
| ibo | 96.4 | 96.4 |
| azj | 96.6 | 96.8 |
| lij | 96.6 | 96.6 |
| amh | 97.0 | 97.0 |
| mal | 97.0 | 97.0 |
| sot | 97.2 | 97.2 |
| fuv | 97.2 | 97.2 |
| gcr | 97.3 | 97.3 |
| orm | 97.6 | 97.4 |
| swa | 97.4 | 97.4 |
| swh | 97.4 | 97.4 |
| tel | 97.4 | 97.4 |
| urd | 97.5 | 97.5 |
| lug | 97.8 | 97.6 |
| oci | 97.8 | 98.4 |
| fil | 98.3 | 98.3 |
| kik | 98.4 | 98.4 |
| hin | 98.4 | 98.4 |
| mar | 98.6 | 98.6 |
| xho | 98.6 | 98.6 |
| san | 98.8 | 98.8 |
| bcl | 98.9 | 98.9 |
| nso | 99.0 | 99.0 |
| fas | 99.0 | 99.0 |
| gom | 99.7 | 99.7 |
| ace | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| guw | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
