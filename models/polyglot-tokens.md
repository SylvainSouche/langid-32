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
| best label | 115,429 | 80.9 | 98.6 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 115,429 | 97.0 | 98.4 | 90.4 | 74.7 | 60.5 | 47.9 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 73.5 | 0.002 | 97.7 | 0.005 |
| Croatian (hr) | 71.4 | 0.019 | 85.4 | 0.059 |
| Czech (cs) | 81.0 | 0.038 | 96.6 | 0.088 |
| Danish (da) | 81.3 | 0.035 | 95.2 | 0.087 |
| Dutch (nl) | 80.8 | 0.004 | 98.8 | 0.016 |
| English (en) | 78.7 | 0.063 | 76.8 | 0.085 |
| Estonian (et) | 82.9 | 0.002 | 99.4 | 0.011 |
| Finnish (fi) | 81.8 | 0.019 | 99.2 | 0.054 |
| French (fr) | 82.3 | 0.005 | 98.3 | 0.018 |
| German (de) | 80.1 | 0.012 | 98.2 | 0.037 |
| Greek (el) | 74.2 | 0.004 | 99.6 | 0.015 |
| Hungarian (hu) | 81.1 | 0.017 | 99.4 | 0.030 |
| Irish (ga) | 87.8 | 0.004 | 99.7 | 0.011 |
| Italian (it) | 81.3 | 0.007 | 98.5 | 0.034 |
| Latvian (lv) | 83.9 | 0.001 | 99.6 | 0.004 |
| Lithuanian (lt) | 82.8 | 0.015 | 99.1 | 0.052 |
| Maltese (mt) | 93.9 | 0.003 | 99.3 | 0.012 |
| Polish (pl) | 81.0 | 0.022 | 99.1 | 0.032 |
| Portuguese (pt) | 77.3 | 0.005 | 97.6 | 0.023 |
| Romanian (ro) | 78.0 | 0.028 | 98.9 | 0.068 |
| Slovak (sk) | 80.7 | 0.082 | 93.7 | 0.128 |
| Slovenian (sl) | 81.7 | 0.049 | 97.3 | 0.153 |
| Spanish (es) | 79.9 | 0.026 | 96.9 | 0.062 |
| Swedish (sv) | 79.5 | 0.004 | 98.9 | 0.011 |
| Bokmål (nb) | 78.8 | 0.083 | 83.0 | 0.095 |
| Russian (ru) | 72.3 | 0.018 | 98.9 | 0.091 |
| Japanese (ja) | 86.8 | 0.007 | 99.7 | 0.019 |
| Chinese (zh) | 87.2 | 0.001 | 99.6 | 0.017 |
| Korean (ko) | 82.4 | 0.000 | 99.3 | 0.004 |
| Arabic (ar) | 78.8 | 0.000 | 99.7 | 0.003 |
| Turkish (tr) | 78.1 | 0.007 | 99.3 | 0.026 |
| Catalan (ca) | 83.2 | 0.005 | 98.5 | 0.029 |
| Icelandic (is) | 84.7 | 0.003 | 99.7 | 0.023 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 91.8 |
| thresholds tuned by us | 39,800 | 189 | 89.9 |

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
| fao_Latn | 0.0 | 0.0 |
| ltg_Latn | 0.0 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| yue_Hant | 0.0 | 0.0 |
| azj_Latn | 3.5 | 1.0 |
| crh_Latn | 12.5 | 7.5 |
| bjn_Arab | 14.5 | 10.0 |
| ace_Arab | 27.0 | 16.0 |
| tuk_Latn | 31.0 | 17.0 |
| vec_Latn | 28.0 | 18.5 |
| ast_Latn | 30.5 | 20.0 |
| min_Arab | 34.5 | 23.0 |
| arg_Latn | 46.5 | 38.0 |
| kaa_Latn | 61.0 | 40.5 |
| taq_Latn | 56.0 | 41.0 |
| scn_Latn | 61.5 | 44.5 |
| lim_Latn | 58.0 | 49.0 |
| lij_Latn | 62.0 | 49.5 |
| knc_Arab | 54.0 | 53.0 |
| kab_Latn | 69.0 | 53.5 |
| kea_Latn | 74.0 | 55.0 |
| ayr_Latn | 77.0 | 64.0 |
| bos_Latn | 73.5 | 72.5 |
| arb_Latn | 79.5 | 74.0 |
| myv_Cyrl | 85.5 | 76.0 |
| mfe_Latn | 87.0 | 77.5 |
| pap_Latn | 90.0 | 77.5 |
| fur_Latn | 88.5 | 82.5 |
| tpi_Latn | 93.0 | 82.5 |
| lld_Latn | 92.5 | 83.5 |
| gug_Latn | 93.5 | 85.5 |
| smo_Latn | 94.5 | 87.0 |
| nso_Latn | 97.0 | 89.0 |
| quy_Latn | 96.5 | 89.5 |
| nus_Latn | 96.0 | 92.0 |
| hat_Latn | 99.0 | 92.5 |
| srd_Latn | 96.0 | 93.0 |
| lld_Latn_gard1241 | 98.0 | 94.5 |
| mos_Latn | 98.0 | 94.5 |
| frp_Latn_savo1253 | 96.5 | 95.0 |
| mri_Latn | 99.0 | 95.0 |
| wol_Latn | 96.5 | 95.0 |
| luo_Latn | 98.0 | 95.5 |
| dyu_Latn | 99.5 | 96.0 |
| fuv_Latn | 100.0 | 96.5 |
| kac_Latn | 99.0 | 96.5 |
| fij_Latn | 99.5 | 97.0 |
| kas_Deva | 100.0 | 97.0 |
| knc_Latn | 99.0 | 97.5 |
| lus_Latn | 98.5 | 97.5 |
| tsn_Latn | 99.0 | 97.5 |
| ewe_Latn | 99.0 | 98.0 |
| lao_Laoo | 100.0 | 98.0 |
| lmo_Latn | 99.0 | 98.0 |
| lmo_Latn_east2276 | 99.5 | 98.0 |
| pag_Latn | 98.0 | 98.0 |
| bem_Latn | 100.0 | 98.5 |
| bug_Latn | 99.5 | 98.5 |
| cjk_Latn | 100.0 | 98.5 |
| dik_Latn | 99.0 | 98.5 |
| shn_Mymr | 100.0 | 98.5 |
| umb_Latn | 100.0 | 98.5 |
| chv_Cyrl | 99.5 | 99.0 |
| glg_Latn | 100.0 | 99.0 |
| lua_Latn | 100.0 | 99.0 |
| pbt_Arab | 100.0 | 99.0 |
| run_Latn | 100.0 | 99.0 |
| sag_Latn | 100.0 | 99.0 |
| tso_Latn_MZ | 100.0 | 99.0 |
| twi_Latn_akua1239 | 100.0 | 99.0 |
| ace_Latn | 99.5 | 99.5 |
| azb_Arab | 100.0 | 99.5 |
| bam_Latn | 99.5 | 99.5 |
| bjn_Latn | 100.0 | 99.5 |
| fon_Latn | 100.0 | 99.5 |
| hau_Latn | 100.0 | 99.5 |
| kaz_Cyrl | 100.0 | 99.5 |
| kik_Latn | 100.0 | 99.5 |
| kin_Latn | 100.0 | 99.5 |
| ktu_Latn | 100.0 | 99.5 |
| lin_Latn | 100.0 | 99.5 |
| lug_Latn | 100.0 | 99.5 |
| mhr_Cyrl | 100.0 | 99.5 |
| min_Latn | 100.0 | 99.5 |
| oci_Latn_aran1260 | 99.5 | 99.5 |
| san_Deva | 100.0 | 99.5 |
| sna_Latn | 100.0 | 99.5 |
| sot_Latn | 100.0 | 99.5 |
| tel_Telu | 100.0 | 99.5 |
| tha_Thai | 100.0 | 99.5 |
| tum_Latn | 100.0 | 99.5 |
| war_Latn | 100.0 | 99.5 |
| zgh_Tfng | 100.0 | 99.5 |
| afr_Latn | 100.0 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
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
| gaz_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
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
| kat_Geor | 100.0 | 100.0 |
| kbp_Latn | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khk_Mong | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kjh_Cyrl | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| kmr_Latn | 100.0 | 100.0 |
| ltz_Latn | 100.0 | 100.0 |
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
| pes_Arab | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| srp_Cyrl | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tat_Cyrl | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tso_Latn | 100.0 | 100.0 |
| twi_Latn_asan1239 | 100.0 | 100.0 |
| tyv_Cyrl | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| vmw_Latn | 100.0 | 100.0 |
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
| best label | 36,432 | 99.5 | 99.2 | – | – | – | – |
| thresholds tuned by us | 36,432 | 99.5 | 99.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 100.0 | 0.000 |
| Croatian (hr) | 85.1 | 0.000 | 86.1 | 0.000 |
| Czech (cs) | 100.0 | 0.000 | 99.9 | 0.003 |
| Danish (da) | 99.2 | 0.042 | 99.1 | 0.045 |
| Dutch (nl) | 100.0 | 0.000 | 100.0 | 0.000 |
| English (en) | 100.0 | 0.000 | 100.0 | 0.000 |
| Estonian (et) | 100.0 | 0.000 | 100.0 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 100.0 | 0.003 |
| French (fr) | 100.0 | 0.000 | 100.0 | 0.003 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.003 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.003 |
| Italian (it) | 100.0 | 0.000 | 99.9 | 0.006 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.003 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.003 |
| Portuguese (pt) | 100.0 | 0.000 | 99.9 | 0.006 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 100.0 | 0.003 | 100.0 | 0.003 |
| Slovenian (sl) | 100.0 | 0.000 | 100.0 | 0.003 |
| Spanish (es) | 100.0 | 0.000 | 99.9 | 0.009 |
| Swedish (sv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Bokmål (nb) | 99.6 | 0.006 | 99.6 | 0.009 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 100.0 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.003 |
| Catalan (ca) | 100.0 | 0.000 | 100.0 | 0.000 |
| Icelandic (is) | 100.0 | 0.000 | 100.0 | 0.003 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 2,723 | 90.0 | 81.8 | – | – | – | – |
| thresholds tuned by us | 2,723 | 90.7 | 83.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 90.0 | 0.000 | 90.7 | 0.000 |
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
| best label | 2,477 | 2 | 76.1 |
| thresholds tuned by us | 2,477 | 2 | 75.2 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 68.8 | 68.2 |
| SRB | 83.4 | 82.2 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 9,994 | 96.5 | 95.2 | – | – | – | – |
| thresholds tuned by us | 9,994 | 96.6 | 94.9 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.010 |
| Czech (cs) | – | 0.010 | – | 0.020 |
| Danish (da) | 95.5 | 1.075 | 95.5 | 1.234 |
| Dutch (nl) | – | 0.010 | – | 0.010 |
| English (en) | – | 0.670 | – | 0.680 |
| Estonian (et) | – | 0.000 | – | 0.000 |
| Finnish (fi) | – | 0.090 | – | 0.100 |
| French (fr) | – | 0.130 | – | 0.240 |
| German (de) | – | 0.180 | – | 0.250 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.030 | – | 0.040 |
| Irish (ga) | – | 0.010 | – | 0.010 |
| Italian (it) | – | 0.100 | – | 0.150 |
| Latvian (lv) | – | 0.000 | – | 0.000 |
| Lithuanian (lt) | – | 0.000 | – | 0.010 |
| Maltese (mt) | – | 0.000 | – | 0.000 |
| Polish (pl) | – | 0.020 | – | 0.020 |
| Portuguese (pt) | – | 0.010 | – | 0.050 |
| Romanian (ro) | – | 0.010 | – | 0.010 |
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.070 | – | 0.090 |
| Spanish (es) | – | 0.680 | – | 0.810 |
| Swedish (sv) | 96.6 | 0.187 | 96.7 | 0.214 |
| Bokmål (nb) | 95.9 | 1.416 | 95.9 | 1.496 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.020 | – | 0.020 |
| Catalan (ca) | – | 0.030 | – | 0.080 |
| Icelandic (is) | 98.2 | 0.027 | 98.2 | 0.027 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 0.4 |
| thresholds tuned by us | 2,444 | 1 | 0.3 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 0.4 | 0.3 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 33 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 10,429 | 87.5 | 95.0 | – | – | – | – |
| thresholds tuned by us | 10,429 | 87.8 | 94.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.8 | 0.048 | 94.8 | 0.048 |
| Croatian (hr) | – | 0.019 | – | 0.115 |
| Czech (cs) | 97.2 | 0.030 | 96.9 | 0.101 |
| Danish (da) | – | 0.182 | – | 0.201 |
| Dutch (nl) | 98.3 | 0.091 | 98.0 | 0.131 |
| English (en) | 89.4 | 0.272 | 89.3 | 0.272 |
| Estonian (et) | 92.4 | 0.000 | 92.7 | 0.000 |
| Finnish (fi) | 96.5 | 0.332 | 95.5 | 0.443 |
| French (fr) | 94.6 | 0.111 | 95.2 | 0.151 |
| German (de) | 95.2 | 0.010 | 95.8 | 0.040 |
| Greek (el) | 72.7 | 0.000 | 83.3 | 0.000 |
| Hungarian (hu) | – | 0.038 | – | 0.105 |
| Irish (ga) | 0.0 | 0.010 | 0.0 | 0.019 |
| Italian (it) | 96.2 | 0.151 | 96.3 | 0.191 |
| Latvian (lv) | 98.6 | 0.000 | 98.7 | 0.010 |
| Lithuanian (lt) | – | 0.105 | – | 0.115 |
| Maltese (mt) | – | 0.019 | – | 0.038 |
| Polish (pl) | 25.0 | 0.057 | 22.2 | 0.067 |
| Portuguese (pt) | 96.0 | 0.030 | 95.2 | 0.121 |
| Romanian (ro) | – | 0.288 | – | 0.422 |
| Slovak (sk) | – | 0.153 | – | 0.240 |
| Slovenian (sl) | – | 0.105 | – | 0.192 |
| Spanish (es) | 92.5 | 0.081 | 93.3 | 0.111 |
| Swedish (sv) | – | 0.105 | – | 0.221 |
| Bokmål (nb) | – | 0.115 | – | 0.134 |
| Russian (ru) | 97.5 | 0.030 | 98.0 | 0.030 |
| Japanese (ja) | 97.7 | 0.030 | 97.7 | 0.060 |
| Chinese (zh) | 99.2 | 0.021 | 99.5 | 0.053 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 99.3 | 0.000 | 99.6 | 0.000 |
| Turkish (tr) | 97.6 | 0.141 | 96.8 | 0.242 |
| Catalan (ca) | 94.3 | 0.087 | 92.9 | 0.116 |
| Icelandic (is) | – | 0.029 | – | 0.038 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 82.1 |
| thresholds tuned by us | 25,407 | 79 | 79.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| aze | 0.0 | 0.0 |
| grc | 0.0 | 0.0 |
| ltg | 0.0 | 0.0 |
| wuu | 0.8 | 0.0 |
| yue | 1.9 | 1.4 |
| azj | 6.8 | 5.2 |
| tuk | 18.2 | 9.1 |
| crh | 28.6 | 20.2 |
| ext | 42.9 | 28.6 |
| vec | 37.2 | 29.6 |
| fry | 48.4 | 36.4 |
| kab | 51.7 | 42.2 |
| guw | 75.0 | 50.0 |
| pcm | 50.0 | 50.0 |
| lij | 63.9 | 51.0 |
| fro | 61.5 | 53.8 |
| nyn | 60.0 | 60.0 |
| arg | 72.4 | 65.8 |
| gcf | 83.3 | 70.8 |
| zul | 75.0 | 75.0 |
| rcf | 81.8 | 77.8 |
| sna | 85.4 | 82.0 |
| gcr | 96.4 | 82.9 |
| fuv | 94.4 | 83.3 |
| gug | 89.0 | 84.8 |
| nso | 90.9 | 85.9 |
| afr | 87.5 | 87.5 |
| acf | 92.4 | 88.0 |
| ibo | 90.5 | 89.9 |
| gaz | 90.9 | 90.9 |
| hau | 93.0 | 91.0 |
| sot | 94.8 | 92.4 |
| gla | 94.4 | 92.6 |
| oci | 95.0 | 94.4 |
| bre | 95.4 | 95.0 |
| tat | 95.8 | 95.0 |
| tha | 98.2 | 95.0 |
| urd | 97.1 | 95.1 |
| kik | 96.8 | 95.2 |
| bak | 95.7 | 95.7 |
| uzb | 97.8 | 96.2 |
| mlg | 96.8 | 96.4 |
| bik | 97.6 | 96.6 |
| jav | 97.0 | 96.6 |
| swa | 97.2 | 96.6 |
| lug | 97.8 | 96.8 |
| ory | 97.8 | 96.8 |
| orm | 98.0 | 97.2 |
| xho | 98.4 | 97.6 |
| yor | 98.2 | 97.6 |
| asm | 98.1 | 97.7 |
| bcl | 97.8 | 97.8 |
| amh | 98.4 | 97.8 |
| tgl | 98.0 | 98.0 |
| ben | 99.4 | 98.2 |
| heb | 98.6 | 98.2 |
| fil | 98.3 | 98.3 |
| mal | 98.8 | 98.4 |
| swh | 98.6 | 98.4 |
| ind | 98.8 | 98.6 |
| vie | 98.8 | 98.6 |
| guj | 98.8 | 98.8 |
| pan | 99.0 | 98.8 |
| msa | 99.2 | 99.2 |
| san | 99.4 | 99.2 |
| hin | 99.8 | 99.4 |
| kan | 99.8 | 99.4 |
| mar | 99.6 | 99.6 |
| zsm | 99.7 | 99.7 |
| fas | 99.8 | 99.8 |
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
