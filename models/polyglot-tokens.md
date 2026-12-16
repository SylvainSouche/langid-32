# polyglot-tokens

[All models](../README.md)

XLM-RoBERTa-base, 105 languages, one language per token (MIT)

Weights: [polyglot-tagger/language-identification](https://huggingface.co/polyglot-tagger/language-identification/tree/545415c5f7629213e9c7aaec2674614c022e3e5e)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 115,429 | 72.1 | 98.5 | 5.2 | 0.0 | 0.0 | 0.0 |
| best label | 115,429 | 80.9 | 98.6 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 69.5 | 0.001 | 73.5 | 0.002 |
| Croatian (hr) | 62.6 | 0.015 | 71.4 | 0.019 |
| Czech (cs) | 70.8 | 0.034 | 81.0 | 0.038 |
| Danish (da) | 72.0 | 0.030 | 81.3 | 0.035 |
| Dutch (nl) | 71.3 | 0.002 | 80.8 | 0.004 |
| English (en) | 71.5 | 0.033 | 78.7 | 0.063 |
| Estonian (et) | 72.1 | 0.002 | 82.9 | 0.002 |
| Finnish (fi) | 71.3 | 0.014 | 81.8 | 0.019 |
| French (fr) | 72.3 | 0.005 | 82.3 | 0.005 |
| German (de) | 70.7 | 0.012 | 80.1 | 0.012 |
| Greek (el) | 70.7 | 0.002 | 74.2 | 0.004 |
| Hungarian (hu) | 72.1 | 0.015 | 81.1 | 0.017 |
| Irish (ga) | 74.2 | 0.003 | 87.8 | 0.004 |
| Italian (it) | 72.1 | 0.005 | 81.3 | 0.007 |
| Latvian (lv) | 73.4 | 0.001 | 83.9 | 0.001 |
| Lithuanian (lt) | 73.0 | 0.008 | 82.8 | 0.015 |
| Maltese (mt) | 80.8 | 0.002 | 93.9 | 0.003 |
| Polish (pl) | 72.1 | 0.018 | 81.0 | 0.022 |
| Portuguese (pt) | 70.3 | 0.004 | 77.3 | 0.005 |
| Romanian (ro) | 71.7 | 0.022 | 78.0 | 0.028 |
| Slovak (sk) | 72.2 | 0.057 | 80.7 | 0.082 |
| Slovenian (sl) | 72.4 | 0.027 | 81.7 | 0.049 |
| Spanish (es) | 72.5 | 0.022 | 79.9 | 0.026 |
| Swedish (sv) | 72.0 | 0.004 | 79.5 | 0.004 |
| Bokmål (nb) | 71.1 | 0.054 | 78.8 | 0.083 |
| Russian (ru) | 70.6 | 0.015 | 72.3 | 0.018 |
| Japanese (ja) | 74.5 | 0.004 | 86.8 | 0.007 |
| Chinese (zh) | 74.9 | 0.001 | 87.2 | 0.001 |
| Korean (ko) | 72.4 | 0.000 | 82.4 | 0.000 |
| Arabic (ar) | 73.1 | 0.000 | 78.8 | 0.000 |
| Turkish (tr) | 71.5 | 0.007 | 78.1 | 0.007 |
| Catalan (ca) | 74.9 | 0.004 | 83.2 | 0.005 |
| Icelandic (is) | 74.3 | 0.003 | 84.7 | 0.003 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 92.1 |
| best label | 39,800 | 189 | 91.8 |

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
| fao_Latn | 0.0 | 0.0 |
| ltg_Latn | 2.0 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| yue_Hant | 0.0 | 0.0 |
| azj_Latn | 4.0 | 3.5 |
| crh_Latn | 12.5 | 12.5 |
| bjn_Arab | 16.0 | 14.5 |
| ace_Arab | 29.0 | 27.0 |
| vec_Latn | 31.5 | 28.0 |
| ast_Latn | 33.5 | 30.5 |
| tuk_Latn | 33.0 | 31.0 |
| min_Arab | 35.5 | 34.5 |
| arg_Latn | 47.0 | 46.5 |
| knc_Arab | 55.0 | 54.0 |
| taq_Latn | 57.0 | 56.0 |
| lim_Latn | 59.0 | 58.0 |
| kaa_Latn | 63.0 | 61.0 |
| scn_Latn | 63.5 | 61.5 |
| lij_Latn | 67.0 | 62.0 |
| kab_Latn | 70.5 | 69.0 |
| bos_Latn | 73.5 | 73.5 |
| kea_Latn | 76.5 | 74.0 |
| ayr_Latn | 79.5 | 77.0 |
| arb_Latn | 80.5 | 79.5 |
| myv_Cyrl | 86.5 | 85.5 |
| mfe_Latn | 88.5 | 87.0 |
| fur_Latn | 89.5 | 88.5 |
| pap_Latn | 90.5 | 90.0 |
| lld_Latn | 94.0 | 92.5 |
| tpi_Latn | 93.5 | 93.0 |
| gug_Latn | 95.0 | 93.5 |
| smo_Latn | 95.0 | 94.5 |
| nus_Latn | 96.5 | 96.0 |
| srd_Latn | 96.5 | 96.0 |
| frp_Latn_savo1253 | 97.5 | 96.5 |
| quy_Latn | 97.0 | 96.5 |
| wol_Latn | 97.5 | 96.5 |
| nso_Latn | 97.5 | 97.0 |
| lld_Latn_gard1241 | 98.0 | 98.0 |
| luo_Latn | 98.5 | 98.0 |
| mos_Latn | 98.0 | 98.0 |
| pag_Latn | 98.5 | 98.0 |
| lus_Latn | 99.0 | 98.5 |
| dik_Latn | 99.5 | 99.0 |
| ewe_Latn | 99.0 | 99.0 |
| hat_Latn | 99.5 | 99.0 |
| kac_Latn | 99.0 | 99.0 |
| knc_Latn | 99.5 | 99.0 |
| lmo_Latn | 99.0 | 99.0 |
| mri_Latn | 99.5 | 99.0 |
| tsn_Latn | 99.5 | 99.0 |
| ace_Latn | 100.0 | 99.5 |
| bam_Latn | 100.0 | 99.5 |
| bug_Latn | 99.5 | 99.5 |
| chv_Cyrl | 99.5 | 99.5 |
| dyu_Latn | 100.0 | 99.5 |
| fij_Latn | 99.5 | 99.5 |
| lmo_Latn_east2276 | 99.5 | 99.5 |
| oci_Latn_aran1260 | 99.5 | 99.5 |
| afr_Latn | 100.0 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| bem_Latn | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| bod_Tibt | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ccp_Cakm | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| cjk_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| epo_Latn | 100.0 | 100.0 |
| eus_Latn | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| fon_Latn | 100.0 | 100.0 |
| fuv_Latn | 100.0 | 100.0 |
| gaz_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| glg_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hau_Latn | 100.0 | 100.0 |
| heb_Hebr | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| hye_Armn | 100.0 | 100.0 |
| ibo_Latn | 100.0 | 100.0 |
| ilo_Latn | 100.0 | 100.0 |
| ind_Latn | 100.0 | 100.0 |
| jav_Latn | 100.0 | 100.0 |
| kam_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| kbp_Latn | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khk_Mong | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| kik_Latn | 100.0 | 100.0 |
| kin_Latn | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kjh_Cyrl | 100.0 | 100.0 |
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
| mhr_Cyrl | 100.0 | 100.0 |
| min_Latn | 100.0 | 100.0 |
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
| run_Latn | 100.0 | 100.0 |
| sag_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| sot_Latn | 100.0 | 100.0 |
| srp_Cyrl | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tat_Cyrl | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tso_Latn | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| twi_Latn_akua1239 | 100.0 | 100.0 |
| twi_Latn_asan1239 | 100.0 | 100.0 |
| tyv_Cyrl | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| umb_Latn | 100.0 | 100.0 |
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
| fixed rule | 36,432 | 99.5 | 99.2 | – | – | – | – |
| best label | 36,432 | 99.5 | 99.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 100.0 | 0.000 |
| Croatian (hr) | 84.9 | 0.000 | 85.1 | 0.000 |
| Czech (cs) | 100.0 | 0.000 | 100.0 | 0.000 |
| Danish (da) | 99.1 | 0.042 | 99.2 | 0.042 |
| Dutch (nl) | 100.0 | 0.000 | 100.0 | 0.000 |
| English (en) | 100.0 | 0.000 | 100.0 | 0.000 |
| Estonian (et) | 100.0 | 0.000 | 100.0 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 100.0 | 0.000 |
| French (fr) | 100.0 | 0.000 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.000 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 100.0 | 0.003 | 100.0 | 0.003 |
| Slovenian (sl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Spanish (es) | 100.0 | 0.000 | 100.0 | 0.000 |
| Swedish (sv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Bokmål (nb) | 99.6 | 0.006 | 99.6 | 0.006 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 100.0 | 0.000 | 100.0 | 0.000 |
| Icelandic (is) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 89.9 | 81.7 | – | – | – | – |
| best label | 2,723 | 90.0 | 81.8 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 89.9 | 0.000 | 90.0 | 0.000 |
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
| Slovenian (sl) | – | 0.037 | – | 0.037 |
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
| fixed rule | 2,477 | 2 | 76.3 |
| best label | 2,477 | 2 | 76.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 69.1 | 68.8 |
| SRB | 83.5 | 83.4 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 9,994 | 96.5 | 95.1 | – | – | – | – |
| best label | 9,994 | 96.5 | 95.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.000 |
| Czech (cs) | – | 0.010 | – | 0.010 |
| Danish (da) | 95.5 | 1.035 | 95.5 | 1.075 |
| Dutch (nl) | – | 0.010 | – | 0.010 |
| English (en) | – | 0.650 | – | 0.670 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.090 | – | 0.090 |
| French (fr) | – | 0.120 | – | 0.130 |
| German (de) | – | 0.170 | – | 0.180 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.030 | – | 0.030 |
| Irish (ga) | – | 0.010 | – | 0.010 |
| Italian (it) | – | 0.100 | – | 0.100 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.000 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.020 | – | 0.020 |
| Portuguese (pt) | – | 0.010 | – | 0.010 |
| Romanian (ro) | – | 0.010 | – | 0.010 |
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.080 | – | 0.070 |
| Spanish (es) | – | 0.650 | – | 0.680 |
| Swedish (sv) | 96.5 | 0.187 | 96.6 | 0.187 |
| Bokmål (nb) | 95.9 | 1.416 | 95.9 | 1.416 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.010 | – | 0.020 |
| Catalan (ca) | – | 0.030 | – | 0.030 |
| Icelandic (is) | 98.2 | 0.027 | 98.2 | 0.027 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 1.5 |
| best label | 2,444 | 1 | 0.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 1.5 | 0.4 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 87.0 | 94.7 | – | – | – | – |
| best label | 10,429 | 87.5 | 95.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.8 | 0.048 | 93.8 | 0.048 |
| Croatian (hr) | – | 0.019 | – | 0.019 |
| Czech (cs) | 97.3 | 0.020 | 97.2 | 0.030 |
| Danish (da) | – | 0.173 | – | 0.182 |
| Dutch (nl) | 98.5 | 0.071 | 98.3 | 0.091 |
| English (en) | 89.8 | 0.201 | 89.4 | 0.272 |
| Estonian (et) | 92.4 | 0.000 | 92.4 | 0.000 |
| Finnish (fi) | 96.5 | 0.332 | 96.5 | 0.332 |
| French (fr) | 94.8 | 0.091 | 94.6 | 0.111 |
| German (de) | 95.2 | 0.000 | 95.2 | 0.010 |
| Greek (el) | 60.0 | 0.000 | 72.7 | 0.000 |
| Hungarian (hu) | – | 0.038 | – | 0.038 |
| Irish (ga) | 0.0 | 0.010 | 0.0 | 0.010 |
| Italian (it) | 96.2 | 0.141 | 96.2 | 0.151 |
| Latvian (lv) | 98.7 | 0.000 | 98.6 | 0.000 |
| Lithuanian (lt) | – | 0.105 | – | 0.105 |
| Maltese (mt) | – | 0.019 | – | 0.019 |
| Polish (pl) | 28.6 | 0.048 | 25.0 | 0.057 |
| Portuguese (pt) | 95.9 | 0.030 | 96.0 | 0.030 |
| Romanian (ro) | – | 0.259 | – | 0.288 |
| Slovak (sk) | – | 0.153 | – | 0.153 |
| Slovenian (sl) | – | 0.086 | – | 0.105 |
| Spanish (es) | 91.8 | 0.081 | 92.5 | 0.081 |
| Swedish (sv) | – | 0.115 | – | 0.105 |
| Bokmål (nb) | – | 0.125 | – | 0.115 |
| Russian (ru) | 97.4 | 0.030 | 97.5 | 0.030 |
| Japanese (ja) | 97.3 | 0.020 | 97.7 | 0.030 |
| Chinese (zh) | 99.1 | 0.032 | 99.2 | 0.021 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.0 | 0.000 | 99.3 | 0.000 |
| Turkish (tr) | 97.6 | 0.141 | 97.6 | 0.141 |
| Catalan (ca) | 94.3 | 0.087 | 94.3 | 0.087 |
| Icelandic (is) | – | 0.019 | – | 0.029 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 82.5 |
| best label | 25,407 | 79 | 82.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| aze | 0.0 | 0.0 |
| grc | 0.0 | 0.0 |
| ltg | 0.0 | 0.0 |
| wuu | 0.8 | 0.8 |
| yue | 4.0 | 1.9 |
| azj | 7.2 | 6.8 |
| tuk | 18.2 | 18.2 |
| crh | 30.4 | 28.6 |
| vec | 40.4 | 37.2 |
| ext | 42.9 | 42.9 |
| fry | 50.2 | 48.4 |
| pcm | 50.0 | 50.0 |
| kab | 52.6 | 51.7 |
| nyn | 60.0 | 60.0 |
| fro | 64.1 | 61.5 |
| lij | 67.3 | 63.9 |
| arg | 73.0 | 72.4 |
| guw | 75.0 | 75.0 |
| zul | 75.0 | 75.0 |
| rcf | 82.8 | 81.8 |
| gcf | 83.3 | 83.3 |
| sna | 85.8 | 85.4 |
| afr | 87.5 | 87.5 |
| gug | 91.4 | 89.0 |
| ibo | 91.7 | 90.5 |
| gaz | 90.9 | 90.9 |
| nso | 90.9 | 90.9 |
| acf | 92.8 | 92.4 |
| hau | 93.4 | 93.0 |
| gla | 94.6 | 94.4 |
| fuv | 97.2 | 94.4 |
| sot | 95.6 | 94.8 |
| oci | 95.0 | 95.0 |
| bre | 96.2 | 95.4 |
| bak | 95.7 | 95.7 |
| tat | 96.0 | 95.8 |
| gcr | 97.3 | 96.4 |
| kik | 96.8 | 96.8 |
| mlg | 96.8 | 96.8 |
| jav | 97.0 | 97.0 |
| urd | 97.1 | 97.1 |
| swa | 97.4 | 97.2 |
| bik | 97.6 | 97.6 |
| bcl | 97.8 | 97.8 |
| lug | 97.8 | 97.8 |
| ory | 98.0 | 97.8 |
| uzb | 97.8 | 97.8 |
| orm | 98.2 | 98.0 |
| tgl | 98.0 | 98.0 |
| asm | 98.6 | 98.1 |
| tha | 98.4 | 98.2 |
| yor | 98.4 | 98.2 |
| fil | 98.3 | 98.3 |
| amh | 98.4 | 98.4 |
| xho | 98.4 | 98.4 |
| heb | 98.8 | 98.6 |
| swh | 98.6 | 98.6 |
| guj | 99.2 | 98.8 |
| ind | 98.8 | 98.8 |
| mal | 98.8 | 98.8 |
| vie | 99.2 | 98.8 |
| pan | 99.2 | 99.0 |
| msa | 99.2 | 99.2 |
| ben | 99.8 | 99.4 |
| san | 99.4 | 99.4 |
| mar | 99.6 | 99.6 |
| zsm | 99.7 | 99.7 |
| fas | 99.8 | 99.8 |
| hin | 100.0 | 99.8 |
| kan | 99.8 | 99.8 |
| tel | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| lat | 100.0 | 100.0 |
| lin | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |

</details>
