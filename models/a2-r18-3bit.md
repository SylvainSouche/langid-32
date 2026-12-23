# A2 round 18, 3-bit

[All models](../README.md)

Our published A2: hashed character n-gram embeddings with one hidden layer, 34 languages, 1.9 MB.

Weights: [SylvainSouche/langid-32-a2](https://huggingface.co/SylvainSouche/langid-32-a2/tree/895dba3c2b744a0826e0d3abc962be79bae0809d)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 120,476 | 96.9 | 97.8 | 87.6 | 77.9 | 62.3 | 41.5 |
| best label | 120,476 | 80.2 | 98.1 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 97.6 | 0.043 | 75.9 | 0.005 |
| Croatian (hr) | 92.6 | 0.043 | 65.6 | 0.006 |
| Czech (cs) | 96.2 | 0.136 | 83.1 | 0.025 |
| Danish (da) | 93.6 | 0.176 | 77.0 | 0.020 |
| Dutch (nl) | 98.2 | 0.021 | 80.6 | 0.003 |
| English (en) | 92.8 | 0.349 | 76.9 | 0.058 |
| Estonian (et) | 97.9 | 0.038 | 83.5 | 0.001 |
| Finnish (fi) | 97.7 | 0.028 | 79.6 | 0.003 |
| French (fr) | 97.9 | 0.042 | 81.5 | 0.009 |
| German (de) | 97.7 | 0.068 | 82.3 | 0.009 |
| Greek (el) | 99.2 | 0.009 | 79.4 | 0.003 |
| Hungarian (hu) | 98.7 | 0.031 | 88.5 | 0.003 |
| Irish (ga) | 98.8 | 0.009 | 86.4 | 0.001 |
| Italian (it) | 96.9 | 0.099 | 81.3 | 0.009 |
| Latvian (lv) | 98.6 | 0.017 | 82.8 | 0.003 |
| Lithuanian (lt) | 98.4 | 0.055 | 86.9 | 0.009 |
| Maltese (mt) | 98.7 | 0.015 | 90.9 | 0.003 |
| Polish (pl) | 98.4 | 0.030 | 84.5 | 0.009 |
| Portuguese (pt) | 96.2 | 0.088 | 79.9 | 0.010 |
| Romanian (ro) | 98.1 | 0.042 | 83.4 | 0.009 |
| Slovak (sk) | 93.7 | 0.152 | 75.8 | 0.042 |
| Slovenian (sl) | 95.6 | 0.226 | 82.8 | 0.022 |
| Spanish (es) | 94.5 | 0.105 | 73.8 | 0.016 |
| Swedish (sv) | 96.8 | 0.116 | 85.5 | 0.007 |
| Bokmål (nb) | 91.6 | 0.328 | 69.3 | 0.053 |
| Nynorsk (nn) | 94.8 | 0.258 | 76.6 | 0.043 |
| Russian (ru) | 98.0 | 0.087 | 77.5 | 0.006 |
| Japanese (ja) | 98.2 | 0.032 | 77.8 | 0.005 |
| Chinese (zh) | 94.2 | 0.091 | 69.7 | 0.012 |
| Korean (ko) | 98.2 | 0.013 | 79.7 | 0.002 |
| Arabic (ar) | 99.6 | 0.004 | 79.2 | 0.002 |
| Turkish (tr) | 98.8 | 0.009 | 81.6 | 0.000 |
| Catalan (ca) | 97.9 | 0.064 | 84.2 | 0.004 |
| Icelandic (is) | 99.2 | 0.013 | 82.6 | 0.002 |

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
| knc_Arab | 2.5 | 2.5 |
| nqo_Nkoo | 14.0 | 14.0 |
| mni_Mtei | 20.0 | 20.0 |
| ccp_Cakm | 21.5 | 21.0 |
| bjn_Arab | 25.0 | 25.0 |
| lao_Laoo | 27.5 | 27.5 |
| bos_Latn | 29.5 | 73.5 |
| khk_Mong | 36.0 | 34.0 |
| ace_Arab | 48.0 | 48.0 |
| min_Arab | 74.0 | 74.0 |
| yue_Hant | 85.0 | 86.5 |
| mfe_Latn | 88.0 | 88.0 |
| szl_Latn | 91.0 | 91.0 |
| vec_Latn | 91.0 | 91.0 |
| nus_Latn | 91.5 | 91.5 |
| gug_Latn | 92.5 | 92.0 |
| arb_Latn | 92.5 | 92.5 |
| ltg_Latn | 92.5 | 92.5 |
| crh_Latn | 93.0 | 93.0 |
| fur_Latn | 95.0 | 95.0 |
| kea_Latn | 95.0 | 95.0 |
| fon_Latn | 96.0 | 96.0 |
| lim_Latn | 96.0 | 96.0 |
| ydd_Hebr | 96.0 | 96.0 |
| yor_Latn | 96.0 | 96.0 |
| fuv_Latn | 96.5 | 96.5 |
| afr_Latn | 97.0 | 97.0 |
| epo_Latn | 97.0 | 97.0 |
| kbp_Latn | 97.0 | 97.0 |
| mkd_Cyrl | 97.0 | 97.0 |
| arg_Latn | 97.5 | 97.5 |
| ast_Latn | 97.5 | 99.0 |
| glg_Latn | 97.5 | 97.5 |
| lij_Latn | 97.5 | 97.5 |
| lld_Latn | 97.5 | 97.5 |
| azj_Latn | 98.0 | 98.0 |
| chv_Cyrl | 98.0 | 98.0 |
| frp_Latn_savo1253 | 98.0 | 98.0 |
| kam_Latn | 98.0 | 98.0 |
| ayr_Latn | 98.5 | 98.5 |
| eus_Latn | 99.0 | 98.5 |
| ibo_Latn | 98.5 | 98.5 |
| ilo_Latn | 98.5 | 98.5 |
| kik_Latn | 99.0 | 98.5 |
| kin_Latn | 98.5 | 98.5 |
| lmo_Latn | 98.5 | 98.5 |
| ltz_Latn | 99.0 | 98.5 |
| luo_Latn | 98.5 | 98.5 |
| pap_Latn | 98.5 | 98.5 |
| plt_Latn | 98.5 | 98.5 |
| snd_Arab | 98.5 | 98.5 |
| swh_Latn | 98.5 | 98.5 |
| taq_Latn | 98.5 | 98.5 |
| umb_Latn | 98.5 | 98.5 |
| amh_Ethi | 99.0 | 99.0 |
| bam_Latn | 99.0 | 99.0 |
| fao_Latn | 99.0 | 99.5 |
| kaa_Latn | 99.0 | 99.0 |
| kab_Latn | 99.0 | 99.0 |
| lld_Latn_gard1241 | 99.0 | 99.0 |
| nso_Latn | 99.0 | 99.0 |
| oci_Latn_aran1260 | 99.0 | 99.5 |
| pag_Latn | 99.0 | 99.0 |
| scn_Latn | 99.0 | 99.0 |
| srd_Latn | 99.0 | 99.0 |
| tha_Thai | 99.0 | 99.0 |
| tsn_Latn | 99.0 | 99.0 |
| tso_Latn_MZ | 99.0 | 99.0 |
| twi_Latn_akua1239 | 99.0 | 99.0 |
| twi_Latn_asan1239 | 99.0 | 99.0 |
| uzn_Latn | 99.0 | 99.0 |
| als_Latn | 99.5 | 99.5 |
| ban_Latn | 99.5 | 99.5 |
| bem_Latn | 99.5 | 99.5 |
| bug_Latn | 99.5 | 99.5 |
| cym_Latn | 99.5 | 99.5 |
| dik_Latn | 99.5 | 99.5 |
| ewe_Latn | 99.5 | 99.5 |
| fij_Latn | 99.5 | 99.5 |
| heb_Hebr | 99.5 | 99.5 |
| ind_Latn | 99.5 | 99.5 |
| jav_Latn | 99.5 | 99.5 |
| kac_Latn | 99.5 | 99.5 |
| kas_Arab | 99.5 | 99.5 |
| khm_Khmr | 99.5 | 99.5 |
| kmr_Latn | 99.5 | 99.5 |
| mhr_Cyrl | 99.5 | 99.5 |
| nya_Latn_MZ | 99.5 | 99.5 |
| pan_Guru | 99.5 | 99.5 |
| run_Latn | 99.5 | 99.5 |
| seh_Latn_MZ | 99.5 | 99.5 |
| sna_Latn | 99.5 | 99.5 |
| ssw_Latn | 99.5 | 99.5 |
| tpi_Latn | 99.5 | 99.5 |
| tuk_Latn | 99.5 | 99.5 |
| tum_Latn | 99.5 | 99.5 |
| war_Latn | 99.5 | 99.5 |
| xho_Latn | 99.5 | 99.5 |
| ace_Latn | 100.0 | 100.0 |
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
| dyu_Latn | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| gaz_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hat_Latn | 100.0 | 100.0 |
| hau_Latn | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kjh_Cyrl | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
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
| mos_Latn | 100.0 | 100.0 |
| mri_Latn | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| myv_Cyrl | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| oci_Latn | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| quy_Latn | 100.0 | 100.0 |
| sag_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| smo_Latn | 100.0 | 100.0 |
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
| fixed rule | 37,444 | 99.3 | 98.5 | – | – | – | – |
| best label | 37,444 | 98.8 | 98.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.003 | 100.0 | 0.003 |
| Croatian (hr) | 97.1 | 0.008 | 76.1 | 0.006 |
| Czech (cs) | 99.6 | 0.019 | 99.9 | 0.003 |
| Danish (da) | 97.7 | 0.110 | 99.0 | 0.033 |
| Dutch (nl) | 99.7 | 0.008 | 99.9 | 0.000 |
| English (en) | 99.7 | 0.014 | 100.0 | 0.000 |
| Estonian (et) | 99.7 | 0.008 | 99.8 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 100.0 | 0.000 |
| French (fr) | 99.8 | 0.006 | 99.9 | 0.000 |
| German (de) | 99.8 | 0.011 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.003 | 100.0 | 0.000 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 99.9 | 0.006 | 100.0 | 0.000 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 99.9 | 0.000 | 99.9 | 0.000 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 99.9 | 0.000 | 99.9 | 0.000 |
| Portuguese (pt) | 99.7 | 0.008 | 99.9 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 99.7 | 0.014 | 99.8 | 0.003 |
| Slovenian (sl) | 99.8 | 0.014 | 100.0 | 0.000 |
| Spanish (es) | 99.3 | 0.025 | 99.8 | 0.000 |
| Swedish (sv) | 99.2 | 0.041 | 99.8 | 0.008 |
| Bokmål (nb) | 97.0 | 0.082 | 96.3 | 0.048 |
| Nynorsk (nn) | 92.8 | 0.392 | 94.2 | 0.302 |
| Russian (ru) | 99.9 | 0.000 | 99.9 | 0.000 |
| Japanese (ja) | 99.3 | 0.041 | 99.6 | 0.022 |
| Chinese (zh) | 95.8 | 0.003 | 95.8 | 0.000 |
| Korean (ko) | 100.0 | 0.003 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 99.9 | 0.003 | 100.0 | 0.000 |
| Catalan (ca) | 99.9 | 0.006 | 99.9 | 0.000 |
| Icelandic (is) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 97.3 | 94.3 | – | – | – | – |
| best label | 2,723 | 77.7 | 63.5 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 97.3 | 0.000 | 77.7 | 0.000 |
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
| Slovenian (sl) | – | 0.441 | – | 0.000 |
| Spanish (es) | – | 0.000 | – | 0.000 |
| Swedish (sv) | – | 0.037 | – | 0.000 |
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
| fixed rule | 2,477 | 2 | 54.6 |
| best label | 2,477 | 2 | 89.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 33.5 | 81.6 |
| SRB | 75.7 | 96.5 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 12,516 | 95.2 | 91.3 | – | – | – | – |
| best label | 12,516 | 95.3 | 93.1 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.040 | – | 0.000 |
| Czech (cs) | – | 0.032 | – | 0.024 |
| Danish (da) | 94.0 | 0.696 | 94.3 | 0.497 |
| Dutch (nl) | – | 0.016 | – | 0.008 |
| English (en) | – | 0.815 | – | 0.280 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.024 | – | 0.008 |
| French (fr) | – | 0.104 | – | 0.016 |
| German (de) | – | 0.056 | – | 0.024 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.016 | – | 0.008 |
| Irish (ga) | – | 0.032 | – | 0.016 |
| Italian (it) | – | 0.072 | – | 0.032 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.016 | – | 0.016 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.016 | – | 0.008 |
| Portuguese (pt) | – | 0.056 | – | 0.032 |
| Romanian (ro) | – | 0.032 | – | 0.024 |
| Slovak (sk) | – | 0.040 | – | 0.032 |
| Slovenian (sl) | – | 0.024 | – | 0.024 |
| Spanish (es) | – | 0.272 | – | 0.168 |
| Swedish (sv) | 96.0 | 0.349 | 96.2 | 0.170 |
| Bokmål (nb) | 92.8 | 0.949 | 92.8 | 0.749 |
| Nynorsk (nn) | 95.1 | 1.341 | 95.2 | 1.241 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.016 | – | 0.000 |
| Korean (ko) | – | 0.008 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.000 | – | 0.000 |
| Catalan (ca) | – | 0.040 | – | 0.000 |
| Icelandic (is) | 98.0 | 0.030 | 98.0 | 0.020 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 96.2 |
| best label | 2,444 | 1 | 96.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 96.2 | 96.7 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 81.4 | 89.9 | – | – | – | – |
| best label | 10,429 | 83.4 | 91.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 89.6 | 0.145 | 91.7 | 0.097 |
| Croatian (hr) | – | 0.048 | – | 0.010 |
| Czech (cs) | 95.5 | 0.111 | 96.1 | 0.050 |
| Danish (da) | – | 0.125 | – | 0.048 |
| Dutch (nl) | 96.4 | 0.060 | 96.6 | 0.030 |
| English (en) | 85.4 | 0.342 | 87.4 | 0.141 |
| Estonian (et) | 88.4 | 0.161 | 89.5 | 0.060 |
| Finnish (fi) | 96.4 | 0.040 | 96.7 | 0.010 |
| French (fr) | 92.0 | 0.252 | 93.4 | 0.060 |
| German (de) | 91.9 | 0.121 | 92.2 | 0.050 |
| Greek (el) | 54.5 | 0.010 | 60.0 | 0.000 |
| Hungarian (hu) | – | 0.077 | – | 0.019 |
| Irish (ga) | 0.0 | 0.019 | 0.0 | 0.000 |
| Italian (it) | 94.8 | 0.111 | 95.3 | 0.030 |
| Latvian (lv) | 98.5 | 0.021 | 98.6 | 0.010 |
| Lithuanian (lt) | – | 0.125 | – | 0.067 |
| Maltese (mt) | – | 0.029 | – | 0.038 |
| Polish (pl) | 25.0 | 0.057 | 40.0 | 0.029 |
| Portuguese (pt) | 93.2 | 0.071 | 93.5 | 0.030 |
| Romanian (ro) | – | 0.077 | – | 0.019 |
| Slovak (sk) | – | 0.153 | – | 0.105 |
| Slovenian (sl) | – | 0.134 | – | 0.038 |
| Spanish (es) | 90.8 | 0.131 | 91.2 | 0.081 |
| Swedish (sv) | – | 0.048 | – | 0.038 |
| Bokmål (nb) | – | 0.125 | – | 0.057 |
| Nynorsk (nn) | – | 0.086 | – | 0.057 |
| Russian (ru) | 95.7 | 0.020 | 95.7 | 0.020 |
| Japanese (ja) | 93.2 | 0.302 | 93.9 | 0.201 |
| Chinese (zh) | 92.4 | 0.201 | 92.7 | 0.106 |
| Korean (ko) | 28.6 | 0.153 | 40.0 | 0.077 |
| Arabic (ar) | 99.2 | 0.012 | 99.2 | 0.000 |
| Turkish (tr) | 96.1 | 0.040 | 96.0 | 0.030 |
| Catalan (ca) | 92.2 | 0.097 | 95.7 | 0.029 |
| Icelandic (is) | – | 0.029 | – | 0.019 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 89.6 |
| best label | 25,407 | 79 | 89.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| fro | 7.7 | 7.7 |
| wuu | 24.0 | 23.8 |
| ltg | 42.1 | 42.1 |
| pcm | 50.0 | 50.0 |
| ext | 57.1 | 57.1 |
| yue | 63.9 | 65.1 |
| lin | 67.3 | 65.5 |
| rcf | 78.8 | 78.5 |
| vec | 79.6 | 79.2 |
| lat | 81.6 | 79.6 |
| gcf | 83.3 | 83.3 |
| gug | 88.2 | 87.6 |
| bak | 89.1 | 89.1 |
| acf | 90.8 | 90.6 |
| hbo | 91.0 | 91.0 |
| gla | 91.2 | 91.2 |
| bre | 92.0 | 92.0 |
| ory | 92.2 | 92.0 |
| afr | 92.0 | 92.0 |
| jav | 93.4 | 92.8 |
| aze | 93.1 | 93.1 |
| mlg | 93.6 | 93.8 |
| pan | 94.0 | 94.0 |
| guj | 94.4 | 94.4 |
| sna | 94.4 | 94.4 |
| zsm | 94.7 | 94.4 |
| yor | 94.6 | 94.6 |
| arg | 94.8 | 95.8 |
| tha | 94.8 | 94.8 |
| crh | 94.8 | 94.8 |
| heb | 96.0 | 95.2 |
| tat | 95.2 | 95.2 |
| uzb | 95.2 | 95.2 |
| fry | 95.6 | 95.4 |
| tuk | 95.5 | 95.5 |
| hau | 95.6 | 95.6 |
| msa | 95.6 | 95.6 |
| kab | 95.7 | 95.7 |
| bik | 95.8 | 95.8 |
| vie | 96.2 | 96.0 |
| orm | 96.6 | 96.2 |
| gcr | 96.4 | 96.4 |
| ind | 96.8 | 96.4 |
| kan | 96.6 | 96.4 |
| tgl | 96.6 | 96.4 |
| amh | 96.8 | 96.6 |
| ben | 96.6 | 96.6 |
| lij | 96.6 | 96.6 |
| asm | 97.2 | 96.7 |
| kik | 96.8 | 96.8 |
| azj | 97.0 | 96.8 |
| lug | 96.8 | 96.8 |
| sot | 97.0 | 97.0 |
| mal | 97.2 | 97.2 |
| fuv | 97.2 | 97.2 |
| tel | 97.4 | 97.4 |
| xho | 97.6 | 97.4 |
| urd | 97.5 | 97.5 |
| hin | 97.6 | 97.6 |
| swa | 97.8 | 97.6 |
| ibo | 97.6 | 97.6 |
| oci | 97.8 | 97.8 |
| swh | 97.8 | 97.8 |
| fil | 98.3 | 98.3 |
| san | 98.6 | 98.6 |
| nso | 99.0 | 99.0 |
| mar | 99.2 | 99.0 |
| fas | 99.2 | 99.2 |
| bcl | 99.3 | 99.3 |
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
