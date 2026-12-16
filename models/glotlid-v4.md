# GlotLID v4

[All models](../README.md)

fastText identifier covering about 2,000 languages.

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 120,476 | 76.9 | 97.6 | 0.0 | 0.0 | 0.0 | 0.0 |
| best label | 120,476 | 79.8 | 98.4 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 69.8 | 0.002 | 71.9 | 0.002 |
| Croatian (hr) | 55.0 | 0.001 | 64.4 | 0.005 |
| Czech (cs) | 81.4 | 0.009 | 84.5 | 0.019 |
| Danish (da) | 77.7 | 0.027 | 80.8 | 0.083 |
| Dutch (nl) | 80.8 | 0.004 | 84.3 | 0.026 |
| English (en) | 70.8 | 0.030 | 73.5 | 0.059 |
| Estonian (et) | 81.4 | 0.000 | 84.8 | 0.003 |
| Finnish (fi) | 83.2 | 0.002 | 86.5 | 0.005 |
| French (fr) | 75.3 | 0.003 | 78.5 | 0.007 |
| German (de) | 74.4 | 0.005 | 78.0 | 0.007 |
| Greek (el) | 72.6 | 0.004 | 74.0 | 0.004 |
| Hungarian (hu) | 87.7 | 0.003 | 89.8 | 0.019 |
| Irish (ga) | 76.5 | 0.000 | 79.7 | 0.000 |
| Italian (it) | 72.6 | 0.003 | 76.0 | 0.005 |
| Latvian (lv) | 81.1 | 0.000 | 84.6 | 0.003 |
| Lithuanian (lt) | 82.5 | 0.009 | 85.5 | 0.018 |
| Maltese (mt) | 85.6 | 0.007 | 88.1 | 0.017 |
| Polish (pl) | 86.6 | 0.009 | 89.3 | 0.020 |
| Portuguese (pt) | 75.1 | 0.010 | 78.3 | 0.029 |
| Romanian (ro) | 78.4 | 0.002 | 80.9 | 0.003 |
| Slovak (sk) | 78.5 | 0.061 | 81.9 | 0.098 |
| Slovenian (sl) | 77.4 | 0.074 | 79.8 | 0.152 |
| Spanish (es) | 74.2 | 0.007 | 77.9 | 0.010 |
| Swedish (sv) | 81.4 | 0.017 | 83.9 | 0.049 |
| Bokmål (nb) | 73.4 | 0.165 | 75.8 | 0.308 |
| Nynorsk (nn) | 69.2 | 0.010 | 73.6 | 0.027 |
| Russian (ru) | 72.6 | 0.017 | 74.1 | 0.032 |
| Japanese (ja) | 78.0 | 0.002 | 79.1 | 0.002 |
| Chinese (zh) | 68.1 | 0.001 | 69.3 | 0.002 |
| Korean (ko) | 80.5 | 0.000 | 81.8 | 0.000 |
| Arabic (ar) | 69.5 | 0.000 | 70.2 | 0.001 |
| Turkish (tr) | 82.9 | 0.000 | 86.1 | 0.001 |
| Catalan (ca) | 79.5 | 0.003 | 82.6 | 0.006 |
| Icelandic (is) | 81.7 | 0.002 | 84.7 | 0.002 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 99.8 |
| best label | 39,800 | 189 | 99.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arb_Latn | 0.5 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| bos_Latn | 80.0 | 65.5 |
| yue_Hant | 96.5 | 95.5 |
| crh_Latn | 98.0 | 97.0 |
| knc_Arab | 97.0 | 97.0 |
| oci_Latn_aran1260 | 98.5 | 97.0 |
| arg_Latn | 97.5 | 97.5 |
| pag_Latn | 98.0 | 98.0 |
| lld_Latn | 100.0 | 98.5 |
| cjk_Latn | 99.5 | 99.0 |
| fuv_Latn | 100.0 | 99.0 |
| glg_Latn | 99.0 | 99.0 |
| lim_Latn | 99.5 | 99.0 |
| mfe_Latn | 99.5 | 99.0 |
| szl_Latn | 99.0 | 99.0 |
| war_Latn | 100.0 | 99.0 |
| ast_Latn | 99.5 | 99.5 |
| bam_Latn | 100.0 | 99.5 |
| bug_Latn | 100.0 | 99.5 |
| chv_Cyrl | 99.5 | 99.5 |
| kam_Latn | 100.0 | 99.5 |
| kea_Latn | 100.0 | 99.5 |
| lld_Latn_gard1241 | 100.0 | 99.5 |
| lmo_Latn | 100.0 | 99.5 |
| lua_Latn | 100.0 | 99.5 |
| luo_Latn | 100.0 | 99.5 |
| lus_Latn | 99.5 | 99.5 |
| mos_Latn | 100.0 | 99.5 |
| tpi_Latn | 99.5 | 99.5 |
| tsn_Latn | 100.0 | 99.5 |
| twi_Latn_asan1239 | 100.0 | 99.5 |
| umb_Latn | 100.0 | 99.5 |
| vec_Latn | 100.0 | 99.5 |
| ace_Arab | 100.0 | 100.0 |
| ace_Latn | 100.0 | 100.0 |
| afr_Latn | 100.0 | 100.0 |
| als_Latn | 100.0 | 100.0 |
| amh_Ethi | 100.0 | 100.0 |
| asm_Beng | 100.0 | 100.0 |
| awa_Deva | 100.0 | 100.0 |
| ayr_Latn | 100.0 | 100.0 |
| azb_Arab | 100.0 | 100.0 |
| azj_Latn | 100.0 | 100.0 |
| bak_Cyrl | 100.0 | 100.0 |
| ban_Latn | 100.0 | 100.0 |
| bel_Cyrl | 100.0 | 100.0 |
| bem_Latn | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| bjn_Arab | 100.0 | 100.0 |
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
| mhr_Cyrl | 100.0 | 100.0 |
| min_Arab | 100.0 | 100.0 |
| min_Latn | 100.0 | 100.0 |
| mkd_Cyrl | 100.0 | 100.0 |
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
| oci_Latn | 100.0 | 100.0 |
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
| tuk_Latn | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| twi_Latn_akua1239 | 100.0 | 100.0 |
| tyv_Cyrl | 100.0 | 100.0 |
| uig_Arab | 100.0 | 100.0 |
| ukr_Cyrl | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| uzn_Latn | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| vmw_Latn | 100.0 | 100.0 |
| wol_Latn | 100.0 | 100.0 |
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
| fixed rule | 37,444 | 99.1 | 98.5 | – | – | – | – |
| best label | 37,444 | 99.4 | 99.1 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.000 | 100.0 | 0.000 |
| Croatian (hr) | 77.0 | 0.000 | 86.8 | 0.000 |
| Czech (cs) | 99.9 | 0.000 | 100.0 | 0.000 |
| Danish (da) | 99.3 | 0.014 | 99.3 | 0.022 |
| Dutch (nl) | 99.9 | 0.000 | 100.0 | 0.000 |
| English (en) | 100.0 | 0.000 | 100.0 | 0.000 |
| Estonian (et) | 100.0 | 0.000 | 100.0 | 0.000 |
| Finnish (fi) | 100.0 | 0.000 | 100.0 | 0.000 |
| French (fr) | 100.0 | 0.000 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Hungarian (hu) | 100.0 | 0.000 | 100.0 | 0.000 |
| Irish (ga) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 99.9 | 0.003 |
| Latvian (lv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Lithuanian (lt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Maltese (mt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 100.0 | 0.000 | 100.0 | 0.000 |
| Romanian (ro) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovak (sk) | 100.0 | 0.000 | 100.0 | 0.000 |
| Slovenian (sl) | 99.9 | 0.003 | 99.9 | 0.006 |
| Spanish (es) | 100.0 | 0.000 | 100.0 | 0.000 |
| Swedish (sv) | 100.0 | 0.000 | 100.0 | 0.000 |
| Bokmål (nb) | 97.9 | 0.088 | 98.0 | 0.133 |
| Nynorsk (nn) | 96.3 | 0.049 | 96.5 | 0.077 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 99.0 | 0.000 | 99.3 | 0.000 |
| Korean (ko) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |
| Catalan (ca) | 100.0 | 0.000 | 100.0 | 0.000 |
| Icelandic (is) | 99.9 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 2,723 | 69.1 | 52.8 | – | – | – | – |
| best label | 2,723 | 81.9 | 69.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | 69.2 | 0.000 | 81.9 | 0.000 |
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
| Slovenian (sl) | – | 0.110 | – | 0.367 |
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
| fixed rule | 2,477 | 2 | 92.1 |
| best label | 2,477 | 2 | 82.2 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 87.8 | 74.1 |
| SRB | 96.5 | 90.2 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 12,516 | 95.8 | 93.2 | – | – | – | – |
| best label | 12,516 | 96.1 | 94.7 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | – | 0.000 | – | 0.000 |
| Croatian (hr) | – | 0.000 | – | 0.000 |
| Czech (cs) | – | 0.000 | – | 0.008 |
| Danish (da) | 94.3 | 0.209 | 95.1 | 0.408 |
| Dutch (nl) | – | 0.000 | – | 0.032 |
| English (en) | – | 0.128 | – | 0.296 |
| Estonian (et) | – | 0.000 | – | 0.016 |
| Finnish (fi) | – | 0.008 | – | 0.032 |
| French (fr) | – | 0.008 | – | 0.056 |
| German (de) | – | 0.024 | – | 0.032 |
| Greek (el) | – | 0.000 | – | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.008 |
| Irish (ga) | – | 0.000 | – | 0.016 |
| Italian (it) | – | 0.024 | – | 0.040 |
| Latvian (lv) | – | 0.000 | – | 0.008 |
| Lithuanian (lt) | – | 0.000 | – | 0.016 |
| Maltese (mt) | – | 0.000 | – | 0.008 |
| Polish (pl) | – | 0.000 | – | 0.032 |
| Portuguese (pt) | – | 0.000 | – | 0.008 |
| Romanian (ro) | – | 0.008 | – | 0.008 |
| Slovak (sk) | – | 0.008 | – | 0.024 |
| Slovenian (sl) | – | 0.000 | – | 0.016 |
| Spanish (es) | – | 0.088 | – | 0.192 |
| Swedish (sv) | 95.5 | 0.180 | 96.1 | 0.320 |
| Bokmål (nb) | 94.7 | 1.249 | 94.3 | 1.949 |
| Nynorsk (nn) | 96.6 | 0.110 | 97.0 | 0.280 |
| Russian (ru) | – | 0.000 | – | 0.000 |
| Japanese (ja) | – | 0.000 | – | 0.000 |
| Chinese (zh) | – | 0.000 | – | 0.000 |
| Korean (ko) | – | 0.000 | – | 0.000 |
| Arabic (ar) | – | 0.000 | – | 0.008 |
| Turkish (tr) | – | 0.000 | – | 0.008 |
| Catalan (ca) | – | 0.008 | – | 0.016 |
| Icelandic (is) | 97.7 | 0.010 | 98.1 | 0.020 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 98.9 |
| best label | 2,444 | 1 | 97.9 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 98.9 | 97.9 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 34 languages among ours: bg, hr, cs, da, nl, en, et, fi, fr, de, el, hu, ga, it, lv, lt, mt, pl, pt, ro, sk, sl, es, sv, nb, nn, ru, ja, zh, ko, ar, tr, ca, is.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 10,429 | 88.4 | 91.7 | – | – | – | – |
| best label | 10,429 | 86.5 | 94.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 94.1 | 0.010 | 93.8 | 0.039 |
| Croatian (hr) | – | 0.000 | – | 0.010 |
| Czech (cs) | 96.3 | 0.010 | 96.5 | 0.020 |
| Danish (da) | – | 0.019 | – | 0.144 |
| Dutch (nl) | 98.3 | 0.020 | 98.0 | 0.161 |
| English (en) | 88.2 | 0.151 | 90.2 | 0.443 |
| Estonian (et) | 92.7 | 0.000 | 95.0 | 0.050 |
| Finnish (fi) | 98.6 | 0.000 | 98.6 | 0.040 |
| French (fr) | 93.0 | 0.030 | 94.9 | 0.091 |
| German (de) | 91.2 | 0.000 | 92.8 | 0.040 |
| Greek (el) | 44.4 | 0.000 | 60.0 | 0.000 |
| Hungarian (hu) | – | 0.000 | – | 0.019 |
| Irish (ga) | 0.0 | 0.000 | 0.0 | 0.000 |
| Italian (it) | 91.8 | 0.020 | 95.5 | 0.050 |
| Latvian (lv) | 98.8 | 0.000 | 98.7 | 0.052 |
| Lithuanian (lt) | – | 0.019 | – | 0.105 |
| Maltese (mt) | – | 0.000 | – | 0.019 |
| Polish (pl) | 100.0 | 0.000 | 20.0 | 0.077 |
| Portuguese (pt) | 93.5 | 0.040 | 95.4 | 0.141 |
| Romanian (ro) | – | 0.010 | – | 0.038 |
| Slovak (sk) | – | 0.125 | – | 0.201 |
| Slovenian (sl) | – | 0.029 | – | 0.173 |
| Spanish (es) | 90.6 | 0.030 | 94.5 | 0.040 |
| Swedish (sv) | – | 0.019 | – | 0.077 |
| Bokmål (nb) | – | 0.000 | – | 0.019 |
| Nynorsk (nn) | – | 0.000 | – | 0.038 |
| Russian (ru) | 96.4 | 0.030 | 97.1 | 0.071 |
| Japanese (ja) | 96.6 | 0.010 | 96.9 | 0.040 |
| Chinese (zh) | 95.0 | 0.021 | 96.7 | 0.021 |
| Korean (ko) | 93.3 | 0.000 | 93.3 | 0.000 |
| Arabic (ar) | 98.5 | 0.000 | 99.0 | 0.012 |
| Turkish (tr) | 96.8 | 0.010 | 98.2 | 0.010 |
| Catalan (ca) | 97.8 | 0.010 | 97.4 | 0.039 |
| Icelandic (is) | – | 0.000 | – | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 96.1 |
| best label | 25,407 | 79 | 94.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| grc | 0.0 | 0.0 |
| ltg | 47.4 | 47.4 |
| pcm | 50.0 | 50.0 |
| yue | 69.4 | 56.5 |
| wuu | 79.4 | 75.2 |
| fro | 94.9 | 87.2 |
| vec | 94.8 | 87.2 |
| afr | 97.7 | 87.5 |
| arg | 93.8 | 88.8 |
| gla | 98.2 | 93.2 |
| bak | 93.5 | 93.5 |
| bre | 98.2 | 93.8 |
| fuv | 100.0 | 94.4 |
| tuk | 95.5 | 95.5 |
| rcf | 98.5 | 95.5 |
| gcf | 100.0 | 95.8 |
| lat | 100.0 | 95.9 |
| acf | 97.4 | 96.0 |
| mlg | 99.0 | 96.4 |
| aze | 96.5 | 96.5 |
| hau | 100.0 | 97.0 |
| gug | 98.2 | 97.2 |
| jav | 99.6 | 97.4 |
| oci | 98.8 | 97.4 |
| tgl | 100.0 | 97.4 |
| uzb | 99.6 | 97.6 |
| ory | 99.6 | 98.0 |
| tat | 99.2 | 98.0 |
| crh | 99.3 | 98.0 |
| vie | 99.8 | 98.2 |
| fil | 100.0 | 98.3 |
| bik | 99.4 | 98.4 |
| ind | 99.8 | 98.4 |
| urd | 99.0 | 98.5 |
| msa | 99.2 | 98.8 |
| tha | 99.8 | 98.8 |
| ibo | 99.4 | 98.8 |
| nso | 100.0 | 99.0 |
| fry | 99.8 | 99.0 |
| guj | 99.6 | 99.0 |
| lug | 99.8 | 99.0 |
| orm | 99.8 | 99.0 |
| pan | 99.4 | 99.0 |
| asm | 100.0 | 99.1 |
| swh | 99.8 | 99.2 |
| lij | 100.0 | 99.3 |
| amh | 99.8 | 99.4 |
| mal | 99.6 | 99.4 |
| mar | 99.8 | 99.4 |
| san | 99.8 | 99.4 |
| swa | 100.0 | 99.4 |
| yor | 99.8 | 99.4 |
| azj | 99.6 | 99.6 |
| ben | 99.8 | 99.6 |
| heb | 99.8 | 99.6 |
| xho | 99.6 | 99.6 |
| fas | 100.0 | 99.8 |
| tel | 100.0 | 99.8 |
| ace | 100.0 | 100.0 |
| bcl | 100.0 | 100.0 |
| ext | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| gcr | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| guw | 100.0 | 100.0 |
| hbo | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| kab | 100.0 | 100.0 |
| kan | 100.0 | 100.0 |
| kik | 100.0 | 100.0 |
| lin | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| sna | 100.0 | 100.0 |
| sot | 100.0 | 100.0 |
| tam | 100.0 | 100.0 |
| ukr | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zsm | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
