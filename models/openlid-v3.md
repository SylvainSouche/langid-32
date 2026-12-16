# OpenLID v3

[All models](../README.md)

fastText identifier covering about 200 languages.

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 120,476 | 75.8 | 95.7 | 0.0 | 0.0 | 0.0 | 0.0 |
| best label | 120,476 | 78.9 | 96.9 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 71.5 | 0.003 | 74.0 | 0.003 |
| Croatian (hr) | 58.5 | 0.008 | 67.1 | 0.021 |
| Czech (cs) | 76.9 | 0.015 | 79.7 | 0.025 |
| Danish (da) | 79.7 | 0.083 | 81.7 | 0.218 |
| Dutch (nl) | 77.3 | 0.000 | 81.2 | 0.030 |
| English (en) | 61.8 | 0.010 | 66.4 | 0.020 |
| Estonian (et) | 80.7 | 0.001 | 84.2 | 0.009 |
| Finnish (fi) | 81.5 | 0.001 | 85.2 | 0.019 |
| French (fr) | 64.5 | 0.000 | 68.6 | 0.003 |
| German (de) | 68.2 | 0.002 | 71.3 | 0.007 |
| Greek (el) | 83.2 | 0.003 | 85.5 | 0.004 |
| Hungarian (hu) | 84.7 | 0.003 | 87.8 | 0.024 |
| Irish (ga) | 85.5 | 0.001 | 88.4 | 0.002 |
| Italian (it) | 66.2 | 0.003 | 70.2 | 0.008 |
| Latvian (lv) | 81.6 | 0.000 | 85.2 | 0.010 |
| Lithuanian (lt) | 81.9 | 0.013 | 85.3 | 0.024 |
| Maltese (mt) | 84.0 | 0.003 | 87.0 | 0.022 |
| Polish (pl) | 83.1 | 0.007 | 87.0 | 0.008 |
| Portuguese (pt) | 73.2 | 0.003 | 76.7 | 0.023 |
| Romanian (ro) | 75.3 | 0.001 | 77.7 | 0.003 |
| Slovak (sk) | 77.3 | 0.078 | 81.0 | 0.138 |
| Slovenian (sl) | 76.0 | 0.007 | 79.7 | 0.037 |
| Spanish (es) | 67.1 | 0.009 | 70.9 | 0.009 |
| Swedish (sv) | 81.4 | 0.013 | 84.3 | 0.063 |
| Bokmål (nb) | 68.5 | 0.055 | 71.8 | 0.101 |
| Nynorsk (nn) | 75.3 | 0.103 | 77.5 | 0.179 |
| Russian (ru) | 74.2 | 0.013 | 76.7 | 0.032 |
| Japanese (ja) | 73.3 | 0.002 | 74.4 | 0.003 |
| Chinese (zh) | 66.5 | 0.017 | 67.3 | 0.027 |
| Korean (ko) | 76.9 | 0.000 | 78.6 | 0.000 |
| Arabic (ar) | 73.5 | 0.001 | 75.9 | 0.001 |
| Turkish (tr) | 79.5 | 0.000 | 82.4 | 0.000 |
| Catalan (ca) | 81.1 | 0.015 | 83.8 | 0.027 |
| Icelandic (is) | 86.3 | 0.002 | 88.6 | 0.003 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 98.9 |
| best label | 39,800 | 189 | 98.2 |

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
| myv_Cyrl | 19.0 | 5.0 |
| chv_Cyrl | 85.5 | 39.5 |
| knc_Arab | 55.5 | 53.5 |
| bos_Latn | 74.0 | 64.0 |
| arg_Latn | 81.5 | 65.5 |
| mhr_Cyrl | 93.5 | 85.0 |
| yue_Hant | 87.0 | 85.0 |
| arb_Latn | 99.5 | 87.0 |
| kaa_Latn | 98.0 | 93.5 |
| lld_Latn | 100.0 | 96.0 |
| oci_Latn_aran1260 | 97.5 | 97.0 |
| vmw_Latn | 100.0 | 98.0 |
| mfe_Latn | 100.0 | 98.5 |
| crh_Latn | 99.5 | 99.0 |
| lld_Latn_gard1241 | 100.0 | 99.0 |
| lus_Latn | 100.0 | 99.0 |
| nqo_Nkoo | 99.0 | 99.0 |
| ace_Arab | 100.0 | 99.5 |
| ace_Latn | 100.0 | 99.5 |
| ast_Latn | 100.0 | 99.5 |
| bod_Tibt | 99.5 | 99.5 |
| ccp_Cakm | 100.0 | 99.5 |
| cjk_Latn | 100.0 | 99.5 |
| fuv_Latn | 100.0 | 99.5 |
| glg_Latn | 99.5 | 99.5 |
| kam_Latn | 100.0 | 99.5 |
| khk_Mong | 99.5 | 99.5 |
| kjh_Cyrl | 100.0 | 99.5 |
| lim_Latn | 100.0 | 99.5 |
| min_Arab | 100.0 | 99.5 |
| mni_Mtei | 99.5 | 99.5 |
| mos_Latn | 100.0 | 99.5 |
| wol_Latn | 100.0 | 99.5 |
| afr_Latn | 100.0 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ayr_Latn | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| azj_Latn | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| bam_Latn | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| bem_Latn | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Arab | 100.0 | 100.0 |
| bjn_Latn | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| bug_Latn | 100.0 | 100.0 |
| ceb_Latn | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| cym_Latn | 100.0 | 100.0 |
| dik_Latn | 100.0 | 100.0 |
| dyu_Latn | 100.0 | 100.0 |
| dzo_Tibt | 100.0 | 100.0 |
| epo_Latn | 100.0 | 100.0 |
| eus_Latn | 100.0 | 100.0 |
| ewe_Latn | 100.0 | 100.0 |
| fao_Latn | 100.0 | 100.0 |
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
| kea_Latn | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khm_Khmr | 100.0 | 100.0 |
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
| lmo_Latn | 100.0 | 100.0 |
| lmo_Latn_east2276 | 100.0 | 100.0 |
| ltg_Latn | 100.0 | 100.0 |
| ltz_Latn | 100.0 | 100.0 |
| lua_Latn | 100.0 | 100.0 |
| lug_Latn | 100.0 | 100.0 |
| luo_Latn | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| min_Latn | 100.0 | 100.0 |
| mkd_Cyrl | 100.0 | 100.0 |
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
| pag_Latn | 100.0 | 100.0 |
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
| scn_Latn | 100.0 | 100.0 |
| seh_Latn_MZ | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| sin_Sinh | 100.0 | 100.0 |
| smo_Latn | 100.0 | 100.0 |
| sna_Latn | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| sot_Latn | 100.0 | 100.0 |
| srd_Latn | 100.0 | 100.0 |
| srp_Cyrl | 100.0 | 100.0 |
| ssw_Latn | 100.0 | 100.0 |
| sun_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| szl_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Latn | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tat_Cyrl | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tgk_Cyrl | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tig_Ethi | 100.0 | 100.0 |
| tir_Ethi | 100.0 | 100.0 |
| tpi_Latn | 100.0 | 100.0 |
| tsn_Latn | 100.0 | 100.0 |
| tso_Latn | 100.0 | 100.0 |
| tso_Latn_MZ | 100.0 | 100.0 |
| tuk_Latn | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| twi_Latn_akua1239 | 100.0 | 100.0 |
| twi_Latn_asan1239 | 100.0 | 100.0 |
| tyv_Cyrl | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| umb_Latn | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vec_Latn | 100.0 | 100.0 |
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
| fixed rule | 37,444 | 98.8 | 98.0 | – | – | – | – |
| best label | 37,444 | 99.1 | 98.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 100.0 | 0.000 |
| Croatian (hr) | 79.5 | 0.000 | 85.5 | 0.000 |
| Czech (cs) | 99.9 | 0.003 | 99.9 | 0.006 |
| Danish (da) | 98.7 | 0.047 | 98.3 | 0.077 |
| Dutch (nl) | 99.6 | 0.000 | 99.7 | 0.000 |
| English (en) | 98.6 | 0.000 | 99.9 | 0.000 |
| Estonian (et) | 99.9 | 0.000 | 99.9 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 100.0 | 0.000 |
| French (fr) | 98.9 | 0.000 | 99.2 | 0.000 |
| German (de) | 99.7 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.000 |
| Irish (ga) | 99.9 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 99.0 | 0.000 | 99.6 | 0.000 |
| Latvian (lv) | 99.8 | 0.000 | 99.9 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 99.6 | 0.000 | 99.8 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 99.8 | 0.003 | 99.9 | 0.003 |
| Slovenian (sl) | 99.9 | 0.000 | 100.0 | 0.000 |
| Spanish (es) | 98.5 | 0.000 | 99.4 | 0.003 |
| Swedish (sv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Bokmål (nb) | 94.4 | 0.040 | 95.2 | 0.062 |
| Nynorsk (nn) | 94.0 | 0.285 | 92.8 | 0.373 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 99.5 | 0.000 | 99.5 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 99.8 | 0.000 | 99.9 | 0.000 |
| Catalan (ca) | 99.9 | 0.000 | 100.0 | 0.000 |
| Icelandic (is) | 99.9 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 78.8 | 65.0 | – | – | – | – |
| best label | 2,723 | 84.1 | 72.5 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 78.8 | 0.000 | 84.0 | 0.000 |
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
| Slovenian (sl) | – | 0.000 | – | 0.000 |
| Spanish (es) | – | 0.000 | – | 0.000 |
| Swedish (sv) | – | 0.000 | – | 0.000 |
| Bokmål (nb) | – | 0.000 | – | 0.000 |
| Nynorsk (nn) | – | 0.000 | – | 0.000 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.037 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.000 | – | 0.000 |
| Catalan (ca) | – | 0.000 | – | 0.000 |
| Icelandic (is) | – | 0.000 | – | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,477 | 2 | 86.3 |
| best label | 2,477 | 2 | 80.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 78.1 | 70.5 |
| SRB | 94.5 | 90.2 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 12,516 | 94.0 | 91.4 | – | – | – | – |
| best label | 12,516 | 94.2 | 92.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.184 |
| Czech (cs) | – | 0.000 | – | 0.000 |
| Danish (da) | 94.2 | 1.044 | 93.8 | 1.471 |
| Dutch (nl) | – | 0.000 | – | 0.048 |
| English (en) | – | 0.064 | – | 0.096 |
| Estonian (et) | – | 0.000 | – | 0.008 |
| Finnish (fi) | – | 0.008 | – | 0.008 |
| French (fr) | – | 0.000 | – | 0.008 |
| German (de) | – | 0.008 | – | 0.024 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.008 |
| Irish (ga) | – | 0.008 | – | 0.008 |
| Italian (it) | – | 0.016 | – | 0.016 |
| Latvian (lv) | – | 0.000 | – | 0.016 |
| Lithuanian (lt) | – | 0.008 | – | 0.008 |
| Maltese (mt) | – | 0.008 | – | 0.032 |
| Polish (pl) | – | 0.000 | – | 0.016 |
| Portuguese (pt) | – | 0.000 | – | 0.008 |
| Romanian (ro) | – | 0.008 | – | 0.008 |
| Slovak (sk) | – | 0.024 | – | 0.040 |
| Slovenian (sl) | – | 0.008 | – | 0.008 |
| Spanish (es) | – | 0.024 | – | 0.032 |
| Swedish (sv) | 94.5 | 0.120 | 95.1 | 0.220 |
| Bokmål (nb) | 88.2 | 0.630 | 89.6 | 0.839 |
| Nynorsk (nn) | 94.8 | 1.831 | 94.2 | 2.301 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.000 |
| Turkish (tr) | – | 0.000 | – | 0.016 |
| Catalan (ca) | – | 0.096 | – | 0.168 |
| Icelandic (is) | 98.2 | 0.020 | 98.2 | 0.030 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 99.1 |
| best label | 2,444 | 1 | 98.9 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 99.1 | 98.9 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 84.8 | 86.8 | – | – | – | – |
| best label | 10,429 | 84.6 | 89.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 93.1 | 0.019 | 93.3 | 0.039 |
| Croatian (hr) | – | 0.029 | – | 0.067 |
| Czech (cs) | 93.8 | 0.000 | 95.0 | 0.000 |
| Danish (da) | – | 0.038 | – | 0.182 |
| Dutch (nl) | 96.3 | 0.020 | 95.9 | 0.171 |
| English (en) | 80.3 | 0.020 | 85.0 | 0.131 |
| Estonian (et) | 89.8 | 0.010 | 92.7 | 0.020 |
| Finnish (fi) | 94.7 | 0.000 | 95.2 | 0.081 |
| French (fr) | 85.5 | 0.030 | 89.7 | 0.030 |
| German (de) | 84.2 | 0.010 | 88.3 | 0.010 |
| Greek (el) | 44.4 | 0.000 | 44.4 | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.057 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.000 |
| Italian (it) | 83.9 | 0.010 | 87.6 | 0.020 |
| Latvian (lv) | 97.5 | 0.000 | 97.8 | 0.031 |
| Lithuanian (lt) | – | 0.019 | – | 0.038 |
| Maltese (mt) | – | 0.029 | – | 0.096 |
| Polish (pl) | 100.0 | 0.000 | 66.7 | 0.010 |
| Portuguese (pt) | 89.5 | 0.030 | 91.9 | 0.071 |
| Romanian (ro) | – | 0.000 | – | 0.019 |
| Slovak (sk) | – | 0.086 | – | 0.173 |
| Slovenian (sl) | – | 0.000 | – | 0.019 |
| Spanish (es) | 82.6 | 0.020 | 84.7 | 0.050 |
| Swedish (sv) | – | 0.029 | – | 0.105 |
| Bokmål (nb) | – | 0.000 | – | 0.019 |
| Nynorsk (nn) | – | 0.010 | – | 0.057 |
| Russian (ru) | 93.6 | 0.020 | 94.2 | 0.050 |
| Japanese (ja) | 94.5 | 0.050 | 95.5 | 0.050 |
| Chinese (zh) | 95.6 | 0.361 | 94.9 | 0.583 |
| Korean (ko) | 80.0 | 0.010 | 80.0 | 0.010 |
| Arabic (ar) | 98.5 | 0.000 | 99.0 | 0.012 |
| Turkish (tr) | 93.4 | 0.010 | 94.9 | 0.010 |
| Catalan (ca) | 94.0 | 0.039 | 94.6 | 0.048 |
| Icelandic (is) | – | 0.000 | – | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 94.2 |
| best label | 25,407 | 79 | 92.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| wuu | 19.6 | 17.0 |
| fro | 33.3 | 20.5 |
| yue | 49.2 | 45.4 |
| ltg | 47.4 | 47.4 |
| pcm | 50.0 | 50.0 |
| bre | 98.2 | 74.8 |
| fry | 94.6 | 77.2 |
| arg | 91.0 | 79.0 |
| afr | 96.6 | 90.9 |
| tuk | 95.5 | 90.9 |
| lat | 98.0 | 93.9 |
| rcf | 98.5 | 94.8 |
| gla | 98.2 | 95.4 |
| bak | 97.8 | 95.7 |
| gcf | 95.8 | 95.8 |
| lin | 98.2 | 96.4 |
| oci | 97.6 | 96.4 |
| mlg | 99.4 | 97.0 |
| acf | 99.0 | 97.2 |
| crh | 99.0 | 97.3 |
| vec | 98.6 | 97.4 |
| urd | 97.5 | 97.5 |
| tat | 98.8 | 97.6 |
| hau | 99.6 | 97.8 |
| ory | 99.6 | 97.8 |
| bik | 99.8 | 98.0 |
| fil | 100.0 | 98.3 |
| bcl | 99.6 | 98.5 |
| tha | 99.6 | 98.6 |
| yor | 99.2 | 98.6 |
| guj | 99.2 | 98.8 |
| jav | 99.8 | 98.8 |
| pan | 99.4 | 98.8 |
| swh | 99.4 | 98.8 |
| ibo | 100.0 | 98.8 |
| nso | 100.0 | 99.0 |
| gug | 99.4 | 99.0 |
| swa | 99.2 | 99.0 |
| tgl | 100.0 | 99.0 |
| uzb | 99.8 | 99.0 |
| vie | 99.6 | 99.0 |
| asm | 100.0 | 99.1 |
| kab | 99.1 | 99.1 |
| ben | 99.8 | 99.2 |
| ind | 99.8 | 99.2 |
| azj | 99.6 | 99.4 |
| mal | 99.8 | 99.4 |
| orm | 100.0 | 99.4 |
| heb | 99.6 | 99.6 |
| msa | 100.0 | 99.6 |
| san | 100.0 | 99.6 |
| sna | 99.8 | 99.6 |
| tel | 99.8 | 99.6 |
| xho | 99.8 | 99.6 |
| zsm | 100.0 | 99.7 |
| amh | 100.0 | 99.8 |
| hbo | 100.0 | 99.8 |
| kan | 100.0 | 99.8 |
| lug | 99.8 | 99.8 |
| ace | 100.0 | 100.0 |
| aze | 100.0 | 100.0 |
| ext | 100.0 | 100.0 |
| fas | 100.0 | 100.0 |
| fuv | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| gcr | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| guw | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| kik | 100.0 | 100.0 |
| lij | 100.0 | 100.0 |
| mar | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| sot | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
