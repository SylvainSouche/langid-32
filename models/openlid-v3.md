# OpenLID v3

[All models](../README.md)

fastText identifier covering about 200 languages.

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 120,476 | 78.9 | 96.9 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 120,476 | 85.0 | 97.5 | 27.3 | 6.5 | 0.9 | 0.0 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 74.0 | 0.003 | 83.1 | 0.030 |
| Croatian (hr) | 67.1 | 0.021 | 81.0 | 0.077 |
| Czech (cs) | 79.7 | 0.025 | 86.0 | 0.116 |
| Danish (da) | 81.7 | 0.218 | 80.4 | 0.099 |
| Dutch (nl) | 81.2 | 0.030 | 87.8 | 0.076 |
| English (en) | 66.4 | 0.020 | 72.3 | 0.048 |
| Estonian (et) | 84.2 | 0.009 | 91.3 | 0.106 |
| Finnish (fi) | 85.2 | 0.019 | 91.8 | 0.094 |
| French (fr) | 68.6 | 0.003 | 77.8 | 0.011 |
| German (de) | 71.3 | 0.007 | 79.0 | 0.020 |
| Greek (el) | 85.5 | 0.004 | 93.6 | 0.012 |
| Hungarian (hu) | 87.8 | 0.024 | 93.5 | 0.091 |
| Irish (ga) | 88.4 | 0.002 | 94.8 | 0.049 |
| Italian (it) | 70.2 | 0.008 | 80.0 | 0.024 |
| Latvian (lv) | 85.2 | 0.010 | 92.7 | 0.082 |
| Lithuanian (lt) | 85.3 | 0.024 | 92.6 | 0.103 |
| Maltese (mt) | 87.0 | 0.022 | 92.8 | 0.086 |
| Polish (pl) | 87.0 | 0.008 | 93.7 | 0.089 |
| Portuguese (pt) | 76.7 | 0.023 | 84.8 | 0.101 |
| Romanian (ro) | 77.7 | 0.003 | 85.4 | 0.017 |
| Slovak (sk) | 81.0 | 0.138 | 80.5 | 0.108 |
| Slovenian (sl) | 79.7 | 0.037 | 84.9 | 0.149 |
| Spanish (es) | 70.9 | 0.009 | 79.8 | 0.045 |
| Swedish (sv) | 84.3 | 0.063 | 88.3 | 0.106 |
| Bokmål (nb) | 71.8 | 0.101 | 71.7 | 0.126 |
| Nynorsk (nn) | 77.5 | 0.179 | 75.1 | 0.110 |
| Russian (ru) | 76.7 | 0.032 | 82.3 | 0.105 |
| Japanese (ja) | 74.4 | 0.003 | 78.9 | 0.013 |
| Chinese (zh) | 67.3 | 0.027 | 69.7 | 0.099 |
| Korean (ko) | 78.6 | 0.000 | 84.7 | 0.004 |
| Arabic (ar) | 75.9 | 0.001 | 84.1 | 0.004 |
| Turkish (tr) | 82.4 | 0.000 | 91.1 | 0.005 |
| Catalan (ca) | 83.8 | 0.027 | 88.3 | 0.106 |
| Icelandic (is) | 88.6 | 0.003 | 94.4 | 0.023 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 98.2 |
| thresholds tuned by us | 39,800 | 189 | 96.5 |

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
| myv_Cyrl | 5.0 | 0.5 |
| chv_Cyrl | 39.5 | 2.0 |
| arg_Latn | 65.5 | 25.0 |
| bos_Latn | 64.0 | 27.5 |
| knc_Arab | 53.5 | 52.0 |
| mhr_Cyrl | 85.0 | 58.0 |
| arb_Latn | 87.0 | 64.0 |
| kaa_Latn | 93.5 | 73.0 |
| khk_Mong | 99.5 | 73.0 |
| nqo_Nkoo | 99.0 | 75.0 |
| yue_Hant | 85.0 | 77.0 |
| ccp_Cakm | 99.5 | 80.0 |
| lld_Latn | 96.0 | 86.5 |
| mfe_Latn | 98.5 | 90.5 |
| lld_Latn_gard1241 | 99.0 | 91.0 |
| mni_Mtei | 99.5 | 92.0 |
| oci_Latn_aran1260 | 97.0 | 93.5 |
| crh_Latn | 99.0 | 95.0 |
| vmw_Latn | 98.0 | 95.5 |
| kea_Latn | 100.0 | 96.0 |
| bod_Tibt | 99.5 | 97.0 |
| glg_Latn | 99.5 | 97.5 |
| tyv_Cyrl | 100.0 | 97.5 |
| ace_Arab | 99.5 | 98.0 |
| afr_Latn | 100.0 | 98.5 |
| bjn_Arab | 100.0 | 98.5 |
| kjh_Cyrl | 99.5 | 98.5 |
| min_Arab | 99.5 | 98.5 |
| pag_Latn | 100.0 | 98.5 |
| szl_Latn | 100.0 | 98.5 |
| wol_Latn | 99.5 | 98.5 |
| ast_Latn | 99.5 | 99.0 |
| cjk_Latn | 99.5 | 99.0 |
| kam_Latn | 99.5 | 99.0 |
| lim_Latn | 99.5 | 99.0 |
| lus_Latn | 99.0 | 99.0 |
| tpi_Latn | 100.0 | 99.0 |
| twi_Latn_asan1239 | 100.0 | 99.0 |
| ace_Latn | 99.5 | 99.5 |
| azj_Latn | 100.0 | 99.5 |
| bam_Latn | 100.0 | 99.5 |
| dzo_Tibt | 100.0 | 99.5 |
| fao_Latn | 100.0 | 99.5 |
| fuv_Latn | 99.5 | 99.5 |
| khm_Khmr | 100.0 | 99.5 |
| lmo_Latn | 100.0 | 99.5 |
| lua_Latn | 100.0 | 99.5 |
| luo_Latn | 100.0 | 99.5 |
| mkd_Cyrl | 100.0 | 99.5 |
| mos_Latn | 99.5 | 99.5 |
| pap_Latn | 100.0 | 99.5 |
| snd_Arab | 100.0 | 99.5 |
| sot_Latn | 100.0 | 99.5 |
| vec_Latn | 100.0 | 99.5 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ayr_Latn | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| bem_Latn | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| bug_Latn | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| dik_Latn | 100.0 | 100.0 |
| dyu_Latn | 100.0 | 100.0 |
| epo_Latn | 100.0 | 100.0 |
| eus_Latn | 100.0 | 100.0 |
| ewe_Latn | 100.0 | 100.0 |
| fij_Latn | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| fon_Latn | 100.0 | 100.0 |
| frp_Latn_savo1253 | 100.0 | 100.0 |
| fur_Latn | 100.0 | 100.0 |
| gaz_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gla_Latn | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| gug_Latn | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hat_Latn | 100.0 | 100.0 |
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
| kab_Latn | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kat_Geor | 100.0 | 100.0 |
| kaz_Cyrl | 100.0 | 100.0 |
| kbp_Latn | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| kik_Latn | 100.0 | 100.0 |
| kin_Latn | 100.0 | 100.0 |
| kir_Cyrl | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| kmr_Latn | 100.0 | 100.0 |
| knc_Latn | 100.0 | 100.0 |
| ktu_Latn | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
| lij_Latn | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| lmo_Latn_east2276 | 100.0 | 100.0 |
| ltg_Latn | 100.0 | 100.0 |
| ltz_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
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
| npi_Deva | 100.0 | 100.0 |
| nso_Latn | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| nya_Latn_MZ | 100.0 | 100.0 |
| oci_Latn | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| quy_Latn | 100.0 | 100.0 |
| run_Latn | 100.0 | 100.0 |
| sag_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| scn_Latn | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| smo_Latn | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| srd_Latn | 100.0 | 100.0 |
| srp_Cyrl | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Latn | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tat_Cyrl | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tsn_Latn | 100.0 | 100.0 |
| tso_Latn | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tuk_Latn | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| twi_Latn_akua1239 | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| umb_Latn | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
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

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 37,444 | 99.1 | 98.6 | – | – | – | – |
| thresholds tuned by us | 37,444 | 99.5 | 99.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 99.9 | 0.008 |
| Croatian (hr) | 85.5 | 0.000 | 98.2 | 0.011 |
| Czech (cs) | 99.9 | 0.006 | 99.5 | 0.027 |
| Danish (da) | 98.3 | 0.077 | 98.5 | 0.066 |
| Dutch (nl) | 99.7 | 0.000 | 99.9 | 0.003 |
| English (en) | 99.9 | 0.000 | 99.9 | 0.006 |
| Estonian (et) | 99.9 | 0.000 | 99.8 | 0.011 |
| Finnish (fi) | 100.0 | 0.000 | 99.9 | 0.008 |
| French (fr) | 99.2 | 0.000 | 99.8 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.003 |
| Irish (ga) | 100.0 | 0.000 | 99.9 | 0.006 |
| Italian (it) | 99.6 | 0.000 | 99.9 | 0.003 |
| Latvian (lv) | 99.9 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 99.8 | 0.008 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.003 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.003 |
| Portuguese (pt) | 99.8 | 0.000 | 100.0 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 99.9 | 0.003 | 99.9 | 0.003 |
| Slovenian (sl) | 100.0 | 0.000 | 99.9 | 0.006 |
| Spanish (es) | 99.4 | 0.003 | 99.8 | 0.011 |
| Swedish (sv) | 100.0 | 0.000 | 99.7 | 0.014 |
| Bokmål (nb) | 95.2 | 0.062 | 96.0 | 0.085 |
| Nynorsk (nn) | 92.8 | 0.373 | 93.5 | 0.316 |
| Russian (ru) | 100.0 | 0.000 | 99.9 | 0.006 |
| Japanese (ja) | 100.0 | 0.000 | 99.9 | 0.006 |
| Chinese (zh) | 99.5 | 0.000 | 99.5 | 0.025 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 99.9 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 100.0 | 0.000 | 100.0 | 0.006 |
| Icelandic (is) | 100.0 | 0.000 | 99.9 | 0.008 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 2,723 | 84.1 | 72.5 | – | – | – | – |
| thresholds tuned by us | 2,723 | 97.2 | 94.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 84.0 | 0.000 | 97.2 | 0.000 |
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
| Slovenian (sl) | – | 0.000 | – | 0.073 |
| Spanish (es) | – | 0.000 | – | 0.000 |
| Swedish (sv) | – | 0.000 | – | 0.000 |
| Bokmål (nb) | – | 0.000 | – | 0.000 |
| Nynorsk (nn) | – | 0.000 | – | 0.000 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.037 | – | 0.037 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.000 | – | 0.000 |
| Catalan (ca) | – | 0.000 | – | 0.000 |
| Icelandic (is) | – | 0.000 | – | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,477 | 2 | 80.4 |
| thresholds tuned by us | 2,477 | 2 | 55.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 70.5 | 40.5 |
| SRB | 90.2 | 71.1 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 12,516 | 94.2 | 92.6 | – | – | – | – |
| thresholds tuned by us | 12,516 | 94.7 | 92.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.184 | – | 0.184 |
| Czech (cs) | – | 0.000 | – | 0.008 |
| Danish (da) | 93.8 | 1.471 | 93.9 | 1.292 |
| Dutch (nl) | – | 0.048 | – | 0.088 |
| English (en) | – | 0.096 | – | 0.224 |
| Estonian (et) | – | 0.008 | – | 0.104 |
| Finnish (fi) | – | 0.008 | – | 0.048 |
| French (fr) | – | 0.008 | – | 0.072 |
| German (de) | – | 0.024 | – | 0.064 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.008 | – | 0.032 |
| Irish (ga) | – | 0.008 | – | 0.040 |
| Italian (it) | – | 0.016 | – | 0.080 |
| Latvian (lv) | – | 0.016 | – | 0.032 |
| Lithuanian (lt) | – | 0.008 | – | 0.040 |
| Maltese (mt) | – | 0.032 | – | 0.096 |
| Polish (pl) | – | 0.016 | – | 0.072 |
| Portuguese (pt) | – | 0.008 | – | 0.008 |
| Romanian (ro) | – | 0.008 | – | 0.032 |
| Slovak (sk) | – | 0.040 | – | 0.032 |
| Slovenian (sl) | – | 0.008 | – | 0.040 |
| Spanish (es) | – | 0.032 | – | 0.128 |
| Swedish (sv) | 95.1 | 0.220 | 95.9 | 0.409 |
| Bokmål (nb) | 89.6 | 0.839 | 90.5 | 0.999 |
| Nynorsk (nn) | 94.2 | 2.301 | 94.6 | 1.951 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.016 | – | 0.048 |
| Catalan (ca) | – | 0.168 | – | 0.288 |
| Icelandic (is) | 98.2 | 0.030 | 98.4 | 0.070 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 98.9 |
| thresholds tuned by us | 2,444 | 1 | 97.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 98.9 | 97.8 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 10,429 | 84.6 | 89.7 | – | – | – | – |
| thresholds tuned by us | 10,429 | 81.9 | 91.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.3 | 0.039 | 90.4 | 0.184 |
| Croatian (hr) | – | 0.067 | – | 0.105 |
| Czech (cs) | 95.0 | 0.000 | 96.1 | 0.020 |
| Danish (da) | – | 0.182 | – | 0.038 |
| Dutch (nl) | 95.9 | 0.171 | 95.3 | 0.292 |
| English (en) | 85.0 | 0.131 | 87.6 | 0.262 |
| Estonian (et) | 92.7 | 0.020 | 93.0 | 0.131 |
| Finnish (fi) | 95.2 | 0.081 | 93.1 | 0.373 |
| French (fr) | 89.7 | 0.030 | 93.7 | 0.071 |
| German (de) | 88.3 | 0.010 | 92.1 | 0.071 |
| Greek (el) | 44.4 | 0.000 | 33.3 | 0.029 |
| Hungarian (hu) | – | 0.057 | – | 0.144 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.067 |
| Italian (it) | 87.6 | 0.020 | 92.8 | 0.091 |
| Latvian (lv) | 97.8 | 0.031 | 97.4 | 0.198 |
| Lithuanian (lt) | – | 0.038 | – | 0.144 |
| Maltese (mt) | – | 0.096 | – | 0.259 |
| Polish (pl) | 66.7 | 0.010 | 18.2 | 0.086 |
| Portuguese (pt) | 91.9 | 0.071 | 94.2 | 0.212 |
| Romanian (ro) | – | 0.019 | – | 0.067 |
| Slovak (sk) | – | 0.173 | – | 0.144 |
| Slovenian (sl) | – | 0.019 | – | 0.067 |
| Spanish (es) | 84.7 | 0.050 | 91.6 | 0.111 |
| Swedish (sv) | – | 0.105 | – | 0.115 |
| Bokmål (nb) | – | 0.019 | – | 0.000 |
| Nynorsk (nn) | – | 0.057 | – | 0.010 |
| Russian (ru) | 94.2 | 0.050 | 95.5 | 0.081 |
| Japanese (ja) | 95.5 | 0.050 | 96.1 | 0.151 |
| Chinese (zh) | 94.9 | 0.583 | 92.2 | 1.389 |
| Korean (ko) | 80.0 | 0.010 | 63.2 | 0.048 |
| Arabic (ar) | 99.0 | 0.012 | 99.3 | 0.059 |
| Turkish (tr) | 94.9 | 0.010 | 96.4 | 0.020 |
| Catalan (ca) | 94.6 | 0.048 | 90.9 | 0.145 |
| Icelandic (is) | – | 0.000 | – | 0.057 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 92.6 |
| thresholds tuned by us | 25,407 | 79 | 88.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| pcm | 50.0 | 0.0 |
| wuu | 17.0 | 9.6 |
| fro | 20.5 | 10.3 |
| arg | 79.0 | 37.6 |
| yue | 45.4 | 38.0 |
| ltg | 47.4 | 47.4 |
| ext | 100.0 | 57.1 |
| fry | 77.2 | 59.8 |
| bre | 74.8 | 63.8 |
| guw | 100.0 | 75.0 |
| afr | 90.9 | 83.0 |
| lat | 93.9 | 87.8 |
| rcf | 94.8 | 88.8 |
| tuk | 90.9 | 90.9 |
| gla | 95.4 | 91.0 |
| crh | 97.3 | 91.4 |
| vec | 97.4 | 91.6 |
| gcf | 95.8 | 91.7 |
| ory | 97.8 | 92.8 |
| mlg | 97.0 | 93.0 |
| acf | 97.2 | 93.2 |
| ibo | 98.8 | 93.5 |
| bik | 98.0 | 94.4 |
| lin | 96.4 | 94.5 |
| oci | 96.4 | 94.8 |
| pan | 98.8 | 95.6 |
| bak | 95.7 | 95.7 |
| hau | 97.8 | 96.0 |
| tat | 97.6 | 96.0 |
| yor | 98.6 | 96.2 |
| guj | 98.8 | 96.4 |
| uzb | 99.0 | 96.4 |
| aze | 100.0 | 96.5 |
| urd | 97.5 | 96.6 |
| swh | 98.8 | 97.0 |
| vie | 99.0 | 97.0 |
| fuv | 100.0 | 97.2 |
| tha | 98.6 | 97.4 |
| ben | 99.2 | 97.6 |
| ind | 99.2 | 97.6 |
| bcl | 98.5 | 97.8 |
| jav | 98.8 | 97.8 |
| swa | 99.0 | 97.8 |
| orm | 99.4 | 98.0 |
| tgl | 99.0 | 98.0 |
| amh | 99.8 | 98.2 |
| kan | 99.8 | 98.2 |
| fil | 98.3 | 98.3 |
| kab | 99.1 | 98.3 |
| kik | 100.0 | 98.4 |
| gug | 99.0 | 98.4 |
| msa | 99.6 | 98.4 |
| asm | 99.1 | 98.6 |
| azj | 99.4 | 98.6 |
| heb | 99.6 | 98.6 |
| lug | 99.8 | 98.8 |
| nso | 99.0 | 99.0 |
| zsm | 99.7 | 99.1 |
| mal | 99.4 | 99.4 |
| san | 99.6 | 99.4 |
| sna | 99.6 | 99.4 |
| tel | 99.6 | 99.4 |
| fas | 100.0 | 99.6 |
| xho | 99.6 | 99.6 |
| hbo | 99.8 | 99.8 |
| mar | 100.0 | 99.8 |
| ace | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| gcr | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| lij | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| sot | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
