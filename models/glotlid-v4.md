# GlotLID v4

[All models](../README.md)

fastText identifier covering about 2,000 languages.

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 120,476 | 79.8 | 98.4 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 120,476 | 85.9 | 98.4 | 28.7 | 8.2 | 1.2 | 0.0 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 71.9 | 0.002 | 78.0 | 0.017 |
| Croatian (hr) | 64.4 | 0.005 | 80.8 | 0.051 |
| Czech (cs) | 84.5 | 0.019 | 89.0 | 0.125 |
| Danish (da) | 80.8 | 0.083 | 81.7 | 0.099 |
| Dutch (nl) | 84.3 | 0.026 | 90.6 | 0.076 |
| English (en) | 73.5 | 0.059 | 76.4 | 0.089 |
| Estonian (et) | 84.8 | 0.003 | 93.0 | 0.091 |
| Finnish (fi) | 86.5 | 0.005 | 93.8 | 0.068 |
| French (fr) | 78.5 | 0.007 | 87.7 | 0.030 |
| German (de) | 78.0 | 0.007 | 88.5 | 0.031 |
| Greek (el) | 74.0 | 0.004 | 82.7 | 0.004 |
| Hungarian (hu) | 89.8 | 0.019 | 95.5 | 0.080 |
| Irish (ga) | 79.7 | 0.000 | 89.0 | 0.001 |
| Italian (it) | 76.0 | 0.005 | 85.1 | 0.031 |
| Latvian (lv) | 84.6 | 0.003 | 93.2 | 0.077 |
| Lithuanian (lt) | 85.5 | 0.018 | 92.7 | 0.108 |
| Maltese (mt) | 88.1 | 0.017 | 94.1 | 0.079 |
| Polish (pl) | 89.3 | 0.020 | 94.8 | 0.080 |
| Portuguese (pt) | 78.3 | 0.029 | 84.7 | 0.103 |
| Romanian (ro) | 80.9 | 0.003 | 89.5 | 0.028 |
| Slovak (sk) | 81.9 | 0.098 | 83.8 | 0.116 |
| Slovenian (sl) | 79.8 | 0.152 | 79.8 | 0.119 |
| Spanish (es) | 77.9 | 0.010 | 86.1 | 0.091 |
| Swedish (sv) | 83.9 | 0.049 | 88.0 | 0.110 |
| Bokmål (nb) | 75.8 | 0.308 | 71.2 | 0.114 |
| Nynorsk (nn) | 73.6 | 0.027 | 78.1 | 0.104 |
| Russian (ru) | 74.1 | 0.032 | 76.9 | 0.082 |
| Japanese (ja) | 79.1 | 0.002 | 83.5 | 0.027 |
| Chinese (zh) | 69.3 | 0.002 | 73.3 | 0.008 |
| Korean (ko) | 81.8 | 0.000 | 88.0 | 0.000 |
| Arabic (ar) | 70.2 | 0.001 | 74.5 | 0.002 |
| Turkish (tr) | 86.1 | 0.001 | 94.2 | 0.004 |
| Catalan (ca) | 82.6 | 0.006 | 90.1 | 0.098 |
| Icelandic (is) | 84.7 | 0.002 | 92.4 | 0.012 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 99.6 |
| thresholds tuned by us | 39,800 | 189 | 98.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arb_Latn | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| bos_Latn | 65.5 | 10.5 |
| knc_Arab | 97.0 | 76.0 |
| arg_Latn | 97.5 | 77.5 |
| oci_Latn_aran1260 | 97.0 | 81.0 |
| yue_Hant | 95.5 | 83.5 |
| glg_Latn | 99.0 | 89.0 |
| crh_Latn | 97.0 | 93.0 |
| vec_Latn | 99.5 | 93.5 |
| szl_Latn | 99.0 | 94.0 |
| ast_Latn | 99.5 | 94.5 |
| lmo_Latn | 99.5 | 94.5 |
| lld_Latn | 98.5 | 95.0 |
| pag_Latn | 98.0 | 95.5 |
| oci_Latn | 100.0 | 96.5 |
| fao_Latn | 100.0 | 97.0 |
| frp_Latn_savo1253 | 100.0 | 97.0 |
| lld_Latn_gard1241 | 99.5 | 97.0 |
| ltg_Latn | 100.0 | 97.5 |
| afr_Latn | 100.0 | 98.0 |
| kea_Latn | 99.5 | 98.0 |
| lij_Latn | 100.0 | 98.0 |
| lim_Latn | 99.0 | 98.0 |
| mkd_Cyrl | 100.0 | 98.0 |
| mfe_Latn | 99.0 | 98.5 |
| bjn_Arab | 100.0 | 99.0 |
| cjk_Latn | 99.0 | 99.0 |
| fuv_Latn | 99.0 | 99.0 |
| gla_Latn | 100.0 | 99.0 |
| kam_Latn | 99.5 | 99.0 |
| lus_Latn | 99.5 | 99.0 |
| srd_Latn | 100.0 | 99.0 |
| war_Latn | 99.0 | 99.0 |
| ayr_Latn | 100.0 | 99.5 |
| azj_Latn | 100.0 | 99.5 |
| bam_Latn | 99.5 | 99.5 |
| bug_Latn | 99.5 | 99.5 |
| chv_Cyrl | 99.5 | 99.5 |
| fur_Latn | 100.0 | 99.5 |
| gug_Latn | 100.0 | 99.5 |
| jav_Latn | 100.0 | 99.5 |
| lua_Latn | 99.5 | 99.5 |
| luo_Latn | 99.5 | 99.5 |
| mos_Latn | 99.5 | 99.5 |
| scn_Latn | 100.0 | 99.5 |
| tpi_Latn | 99.5 | 99.5 |
| tsn_Latn | 99.5 | 99.5 |
| tuk_Latn | 100.0 | 99.5 |
| twi_Latn_asan1239 | 99.5 | 99.5 |
| umb_Latn | 99.5 | 100.0 |
| wol_Latn | 100.0 | 99.5 |
| ace_Arab | 100.0 | 100.0 |
| ace_Latn | 100.0 | 100.0 |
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
| ckb_Arab | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| dik_Latn | 100.0 | 100.0 |
| dyu_Latn | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| epo_Latn | 100.0 | 100.0 |
| eus_Latn | 100.0 | 100.0 |
| ewe_Latn | 100.0 | 100.0 |
| fij_Latn | 100.0 | 100.0 |
| fil_Latn | 100.0 | 100.0 |
| fon_Latn | 100.0 | 100.0 |
| gaz_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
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
| kaa_Latn | 100.0 | 100.0 |
| kab_Latn | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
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
| knc_Latn | 100.0 | 100.0 |
| ktu_Latn | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
| lin_Latn | 100.0 | 100.0 |
| lmo_Latn_east2276 | 100.0 | 100.0 |
| ltz_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mhr_Cyrl | 100.0 | 100.0 |
| min_Arab | 100.0 | 100.0 |
| min_Latn | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mni_Mtei | 100.0 | 100.0 |
| mri_Latn | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| mya_Mymr | 100.0 | 100.0 |
| myv_Cyrl | 100.0 | 100.0 |
| npi_Deva | 100.0 | 100.0 |
| nqo_Nkoo | 100.0 | 100.0 |
| nso_Latn | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| nya_Latn | 100.0 | 100.0 |
| nya_Latn_MZ | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pap_Latn | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| quy_Latn | 100.0 | 100.0 |
| run_Latn | 100.0 | 100.0 |
| sag_Latn | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| smo_Latn | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| sot_Latn | 100.0 | 100.0 |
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
| tso_Latn | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| twi_Latn_akua1239 | 100.0 | 100.0 |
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
| zgh_Tfng | 100.0 | 100.0 |
| zsm_Latn | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 37,444 | 99.4 | 99.1 | – | – | – | – |
| thresholds tuned by us | 37,444 | 99.7 | 99.5 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 99.9 | 0.006 |
| Croatian (hr) | 86.8 | 0.000 | 99.6 | 0.006 |
| Czech (cs) | 100.0 | 0.000 | 99.8 | 0.014 |
| Danish (da) | 99.3 | 0.022 | 98.9 | 0.049 |
| Dutch (nl) | 100.0 | 0.000 | 100.0 | 0.000 |
| English (en) | 100.0 | 0.000 | 100.0 | 0.003 |
| Estonian (et) | 100.0 | 0.000 | 100.0 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 100.0 | 0.003 |
| French (fr) | 100.0 | 0.000 | 99.9 | 0.006 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.000 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 99.9 | 0.003 | 99.9 | 0.006 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 99.9 | 0.006 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 100.0 | 0.000 | 99.9 | 0.006 |
| Slovenian (sl) | 99.9 | 0.006 | 99.8 | 0.011 |
| Spanish (es) | 100.0 | 0.000 | 99.7 | 0.017 |
| Swedish (sv) | 100.0 | 0.000 | 99.8 | 0.011 |
| Bokmål (nb) | 98.0 | 0.133 | 97.4 | 0.059 |
| Nynorsk (nn) | 96.5 | 0.077 | 95.3 | 0.233 |
| Russian (ru) | 100.0 | 0.000 | 99.9 | 0.008 |
| Japanese (ja) | 100.0 | 0.000 | 99.9 | 0.008 |
| Chinese (zh) | 99.3 | 0.000 | 100.0 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 100.0 | 0.000 | 100.0 | 0.000 |
| Icelandic (is) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 2,723 | 81.9 | 69.4 | – | – | – | – |
| thresholds tuned by us | 2,723 | 99.4 | 98.3 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 81.9 | 0.000 | 99.4 | 0.000 |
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
| Polish (pl) | – | 0.000 | – | 0.037 |
| Portuguese (pt) | – | 0.000 | – | 0.000 |
| Romanian (ro) | – | 0.000 | – | 0.000 |
| Slovak (sk) | – | 0.000 | – | 0.000 |
| Slovenian (sl) | – | 0.367 | – | 0.331 |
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
| best label | 2,477 | 2 | 82.2 |
| thresholds tuned by us | 2,477 | 2 | 25.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 74.1 | 14.3 |
| SRB | 90.2 | 36.7 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 12,516 | 96.1 | 94.7 | – | – | – | – |
| thresholds tuned by us | 12,516 | 96.2 | 94.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.024 |
| Czech (cs) | – | 0.008 | – | 0.016 |
| Danish (da) | 95.1 | 0.408 | 95.8 | 0.636 |
| Dutch (nl) | – | 0.032 | – | 0.112 |
| English (en) | – | 0.296 | – | 0.455 |
| Estonian (et) | – | 0.016 | – | 0.112 |
| Finnish (fi) | – | 0.032 | – | 0.192 |
| French (fr) | – | 0.056 | – | 0.248 |
| German (de) | – | 0.032 | – | 0.128 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.008 | – | 0.064 |
| Irish (ga) | – | 0.016 | – | 0.024 |
| Italian (it) | – | 0.040 | – | 0.176 |
| Latvian (lv) | – | 0.008 | – | 0.032 |
| Lithuanian (lt) | – | 0.016 | – | 0.016 |
| Maltese (mt) | – | 0.008 | – | 0.048 |
| Polish (pl) | – | 0.032 | – | 0.096 |
| Portuguese (pt) | – | 0.008 | – | 0.024 |
| Romanian (ro) | – | 0.008 | – | 0.016 |
| Slovak (sk) | – | 0.024 | – | 0.016 |
| Slovenian (sl) | – | 0.016 | – | 0.000 |
| Spanish (es) | – | 0.192 | – | 0.503 |
| Swedish (sv) | 96.1 | 0.320 | 96.1 | 0.739 |
| Bokmål (nb) | 94.3 | 1.949 | 94.2 | 0.969 |
| Nynorsk (nn) | 97.0 | 0.280 | 96.4 | 1.061 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.008 | – | 0.016 |
| Turkish (tr) | – | 0.008 | – | 0.008 |
| Catalan (ca) | – | 0.016 | – | 0.104 |
| Icelandic (is) | 98.1 | 0.020 | 98.5 | 0.080 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 97.9 |
| thresholds tuned by us | 2,444 | 1 | 92.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 97.9 | 92.6 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 10,429 | 86.5 | 94.6 | – | – | – | – |
| thresholds tuned by us | 10,429 | 83.4 | 93.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.8 | 0.039 | 89.3 | 0.213 |
| Croatian (hr) | – | 0.010 | – | 0.048 |
| Czech (cs) | 96.5 | 0.020 | 97.2 | 0.020 |
| Danish (da) | – | 0.144 | – | 0.048 |
| Dutch (nl) | 98.0 | 0.161 | 96.6 | 0.322 |
| English (en) | 90.2 | 0.443 | 89.8 | 0.534 |
| Estonian (et) | 95.0 | 0.050 | 94.2 | 0.342 |
| Finnish (fi) | 98.6 | 0.040 | 95.8 | 0.373 |
| French (fr) | 94.9 | 0.091 | 95.3 | 0.222 |
| German (de) | 92.8 | 0.040 | 93.8 | 0.161 |
| Greek (el) | 60.0 | 0.000 | 53.3 | 0.038 |
| Hungarian (hu) | – | 0.019 | – | 0.077 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.029 |
| Italian (it) | 95.5 | 0.050 | 96.1 | 0.201 |
| Latvian (lv) | 98.7 | 0.052 | 97.8 | 0.261 |
| Lithuanian (lt) | – | 0.105 | – | 0.326 |
| Maltese (mt) | – | 0.019 | – | 0.278 |
| Polish (pl) | 20.0 | 0.077 | 6.9 | 0.259 |
| Portuguese (pt) | 95.4 | 0.141 | 93.8 | 0.413 |
| Romanian (ro) | – | 0.038 | – | 0.105 |
| Slovak (sk) | – | 0.201 | – | 0.182 |
| Slovenian (sl) | – | 0.173 | – | 0.038 |
| Spanish (es) | 94.5 | 0.040 | 94.8 | 0.242 |
| Swedish (sv) | – | 0.077 | – | 0.096 |
| Bokmål (nb) | – | 0.019 | – | 0.000 |
| Nynorsk (nn) | – | 0.038 | – | 0.010 |
| Russian (ru) | 97.1 | 0.071 | 97.3 | 0.101 |
| Japanese (ja) | 96.9 | 0.040 | 94.3 | 0.332 |
| Chinese (zh) | 96.7 | 0.021 | 97.5 | 0.117 |
| Korean (ko) | 93.3 | 0.000 | 66.7 | 0.058 |
| Arabic (ar) | 99.0 | 0.012 | 99.2 | 0.035 |
| Turkish (tr) | 98.2 | 0.010 | 98.2 | 0.091 |
| Catalan (ca) | 97.4 | 0.039 | 86.5 | 0.281 |
| Icelandic (is) | – | 0.000 | – | 0.019 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 94.7 |
| thresholds tuned by us | 25,407 | 79 | 92.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| fro | 87.2 | 35.9 |
| ltg | 47.4 | 42.1 |
| yue | 56.5 | 43.2 |
| pcm | 50.0 | 50.0 |
| wuu | 75.2 | 58.2 |
| vec | 87.2 | 75.0 |
| arg | 88.8 | 75.2 |
| afr | 87.5 | 81.8 |
| gla | 93.2 | 84.2 |
| oci | 97.4 | 89.4 |
| rcf | 95.5 | 90.0 |
| bre | 93.8 | 91.4 |
| lat | 95.9 | 91.8 |
| bak | 93.5 | 93.5 |
| fuv | 94.4 | 97.2 |
| acf | 96.0 | 94.6 |
| gug | 97.2 | 95.2 |
| mlg | 96.4 | 95.2 |
| crh | 98.0 | 95.3 |
| tuk | 95.5 | 95.5 |
| gcf | 95.8 | 95.8 |
| tat | 98.0 | 96.4 |
| aze | 96.5 | 96.5 |
| fil | 98.3 | 96.5 |
| lij | 99.3 | 96.6 |
| uzb | 97.6 | 96.6 |
| hau | 97.0 | 97.6 |
| jav | 97.4 | 98.2 |
| tgl | 97.4 | 97.6 |
| bik | 98.4 | 97.6 |
| tha | 98.8 | 97.6 |
| fry | 99.0 | 97.8 |
| ory | 98.0 | 97.8 |
| ind | 98.4 | 98.0 |
| urd | 98.5 | 98.0 |
| vie | 98.2 | 98.2 |
| kik | 100.0 | 98.4 |
| lug | 99.0 | 98.4 |
| msa | 98.8 | 98.4 |
| orm | 99.0 | 98.4 |
| ibo | 98.8 | 98.8 |
| nso | 99.0 | 99.0 |
| guj | 99.0 | 99.2 |
| pan | 99.0 | 99.0 |
| swa | 99.4 | 99.0 |
| asm | 99.1 | 99.1 |
| kab | 100.0 | 99.1 |
| ben | 99.6 | 99.2 |
| mal | 99.4 | 99.2 |
| swh | 99.2 | 99.2 |
| xho | 99.6 | 99.2 |
| amh | 99.4 | 99.4 |
| azj | 99.6 | 99.4 |
| mar | 99.4 | 99.6 |
| san | 99.4 | 99.6 |
| tel | 99.8 | 99.4 |
| yor | 99.4 | 99.4 |
| zsm | 100.0 | 99.4 |
| heb | 99.6 | 99.6 |
| fas | 99.8 | 99.8 |
| hin | 100.0 | 99.8 |
| sna | 100.0 | 99.8 |
| sot | 100.0 | 99.8 |
| ace | 100.0 | 100.0 |
| bcl | 100.0 | 100.0 |
| ext | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| gcr | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| guw | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| kan | 100.0 | 100.0 |
| lin | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
