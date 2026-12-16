# dinalzein-xlmr

[All models](../README.md)

XLM-RoBERTa-base, the same 20 languages as papluca (MIT)

Weights: [dinalzein/xlm-roberta-base-finetuned-language-identification](https://huggingface.co/dinalzein/xlm-roberta-base-finetuned-language-identification/tree/c369439fa6258c051d624f2da8903481a4830033)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 43,303 | 93.5 | 98.7 | 0.0 | 0.0 | 0.0 | 0.0 |
| best label | 43,303 | 93.5 | 98.8 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 92.6 | 0.005 | 92.6 | 0.005 |
| Dutch (nl) | 94.8 | 0.205 | 94.8 | 0.210 |
| English (en) | 86.0 | 0.013 | 86.2 | 0.013 |
| French (fr) | 92.3 | 0.013 | 92.3 | 0.015 |
| German (de) | 93.5 | 0.015 | 93.5 | 0.015 |
| Greek (el) | 94.8 | 0.005 | 94.8 | 0.007 |
| Italian (it) | 94.1 | 0.097 | 94.2 | 0.100 |
| Polish (pl) | 95.0 | 0.323 | 94.6 | 0.405 |
| Portuguese (pt) | 93.4 | 0.107 | 93.4 | 0.112 |
| Spanish (es) | 92.8 | 0.077 | 92.9 | 0.080 |
| Russian (ru) | 93.3 | 0.118 | 93.3 | 0.118 |
| Japanese (ja) | 95.2 | 0.007 | 95.2 | 0.007 |
| Chinese (zh) | 93.5 | 0.000 | 93.5 | 0.000 |
| Arabic (ar) | 93.7 | 0.042 | 93.7 | 0.045 |
| Turkish (tr) | 96.9 | 0.040 | 96.8 | 0.065 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 65.4 |
| best label | 39,800 | 189 | 63.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 0.0 | 0.0 |
| als_Latn | 1.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arg_Latn | 0.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| ast_Latn | 0.0 | 0.0 |
| azj_Latn | 0.0 | 0.0 |
| bak_Cyrl | 0.0 | 0.0 |
| bel_Cyrl | 0.0 | 0.0 |
| chv_Cyrl | 0.5 | 0.0 |
| crh_Latn | 0.0 | 0.0 |
| eus_Latn | 0.0 | 0.0 |
| fur_Latn | 0.0 | 0.0 |
| glg_Latn | 0.5 | 0.0 |
| heb_Hebr | 8.0 | 0.0 |
| hye_Armn | 0.0 | 0.0 |
| ind_Latn | 9.0 | 0.0 |
| kaa_Latn | 0.0 | 0.0 |
| kat_Geor | 0.0 | 0.0 |
| kaz_Cyrl | 0.0 | 0.0 |
| kir_Cyrl | 0.0 | 0.0 |
| kjh_Cyrl | 1.5 | 0.0 |
| lmo_Latn_east2276 | 0.5 | 0.0 |
| ltz_Latn | 1.5 | 0.0 |
| mhr_Cyrl | 2.0 | 0.0 |
| mkd_Cyrl | 0.0 | 0.0 |
| myv_Cyrl | 0.0 | 0.0 |
| oci_Latn | 0.0 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| tat_Cyrl | 0.5 | 0.0 |
| tgk_Cyrl | 3.5 | 0.0 |
| tyv_Cyrl | 2.0 | 0.0 |
| ukr_Cyrl | 0.0 | 0.0 |
| vec_Latn | 1.0 | 0.0 |
| yue_Hant | 0.5 | 0.0 |
| dzo_Tibt | 1.0 | 0.5 |
| frp_Latn_savo1253 | 1.0 | 0.5 |
| lij_Latn | 1.5 | 0.5 |
| lim_Latn | 1.0 | 0.5 |
| oci_Latn_aran1260 | 2.5 | 0.5 |
| tig_Ethi | 0.5 | 0.5 |
| tir_Ethi | 0.5 | 0.5 |
| tuk_Latn | 1.0 | 0.5 |
| uzn_Latn | 1.0 | 1.0 |
| lmo_Latn | 4.5 | 1.5 |
| min_Arab | 1.5 | 1.5 |
| srd_Latn | 4.0 | 1.5 |
| ace_Arab | 2.0 | 2.0 |
| kmr_Latn | 2.0 | 2.0 |
| bos_Latn | 49.5 | 2.5 |
| scn_Latn | 3.0 | 2.5 |
| amh_Ethi | 4.0 | 3.0 |
| bod_Tibt | 4.5 | 3.5 |
| bjn_Arab | 4.0 | 4.0 |
| lld_Latn | 9.0 | 4.0 |
| ltg_Latn | 49.0 | 6.0 |
| epo_Latn | 19.5 | 7.0 |
| lld_Latn_gard1241 | 10.5 | 8.0 |
| zsm_Latn | 15.5 | 10.0 |
| kea_Latn | 17.0 | 15.5 |
| mfe_Latn | 28.0 | 19.5 |
| khk_Cyrl | 47.0 | 24.5 |
| pap_Latn | 32.5 | 32.5 |
| gla_Latn | 47.0 | 36.0 |
| uig_Arab | 38.5 | 37.0 |
| gug_Latn | 40.0 | 38.0 |
| knc_Arab | 45.5 | 45.0 |
| srp_Cyrl | 83.0 | 46.5 |
| asm_Beng | 51.0 | 48.0 |
| sin_Sinh | 65.5 | 60.5 |
| knc_Latn | 61.0 | 61.0 |
| hat_Latn | 65.0 | 62.5 |
| ydd_Hebr | 69.0 | 68.0 |
| khk_Mong | 79.5 | 73.0 |
| smo_Latn | 75.0 | 73.5 |
| tpi_Latn | 76.0 | 74.5 |
| mni_Beng | 80.0 | 79.0 |
| bug_Latn | 83.5 | 82.0 |
| bjn_Latn | 87.5 | 82.5 |
| fao_Latn | 86.5 | 83.0 |
| dyu_Latn | 83.5 | 83.5 |
| ban_Latn | 90.5 | 84.5 |
| quy_Latn | 85.5 | 85.5 |
| yor_Latn | 86.0 | 85.5 |
| min_Latn | 92.0 | 86.5 |
| ace_Latn | 89.5 | 87.0 |
| mri_Latn | 92.5 | 87.0 |
| tel_Telu | 90.0 | 88.5 |
| sun_Latn | 94.0 | 89.0 |
| pag_Latn | 89.5 | 89.5 |
| wol_Latn | 92.0 | 91.0 |
| taq_Latn | 93.0 | 92.0 |
| luo_Latn | 93.5 | 93.0 |
| dik_Latn | 93.5 | 93.5 |
| ceb_Latn | 95.5 | 94.0 |
| fil_Latn | 97.5 | 94.0 |
| fuv_Latn | 94.5 | 94.0 |
| nso_Latn | 95.5 | 94.5 |
| ilo_Latn | 96.0 | 95.0 |
| ayr_Latn | 97.0 | 96.0 |
| jav_Latn | 98.0 | 96.0 |
| arb_Latn | 96.5 | 96.5 |
| cym_Latn | 97.0 | 96.5 |
| sot_Latn | 96.5 | 96.5 |
| tsn_Latn | 96.5 | 96.5 |
| war_Latn | 97.5 | 96.5 |
| mos_Latn | 97.5 | 97.0 |
| sna_Latn | 97.5 | 97.0 |
| taq_Tfng | 98.0 | 97.0 |
| twi_Latn_asan1239 | 97.0 | 97.0 |
| kab_Latn | 98.0 | 97.5 |
| kin_Latn | 98.0 | 97.5 |
| lug_Latn | 97.5 | 97.5 |
| mya_Mymr | 97.5 | 97.5 |
| sag_Latn | 97.5 | 97.5 |
| tam_Taml | 98.5 | 97.5 |
| ewe_Latn | 98.0 | 98.0 |
| khm_Khmr | 98.0 | 98.0 |
| lin_Latn | 98.0 | 98.0 |
| umb_Latn | 98.0 | 98.0 |
| azb_Arab | 98.5 | 98.5 |
| bem_Latn | 98.5 | 98.5 |
| tso_Latn_MZ | 98.5 | 98.5 |
| bam_Latn | 99.0 | 99.0 |
| kik_Latn | 99.0 | 99.0 |
| ktu_Latn | 99.0 | 99.0 |
| lus_Latn | 99.0 | 99.0 |
| mal_Mlym | 99.5 | 99.0 |
| nya_Latn | 99.0 | 99.0 |
| run_Latn | 99.0 | 99.0 |
| ssw_Latn | 99.0 | 99.0 |
| twi_Latn_akua1239 | 99.0 | 99.0 |
| vmw_Latn | 99.0 | 99.0 |
| cjk_Latn | 99.5 | 99.5 |
| fij_Latn | 99.5 | 99.5 |
| gaz_Latn | 99.5 | 99.5 |
| ibo_Latn | 99.5 | 99.5 |
| kam_Latn | 99.5 | 99.5 |
| lua_Latn | 99.5 | 99.5 |
| npi_Deva | 99.5 | 99.5 |
| seh_Latn_MZ | 99.5 | 99.5 |
| tso_Latn | 99.5 | 99.5 |
| awa_Deva | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ccp_Cakm | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| fon_Latn | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hau_Latn | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Arab | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kbp_Latn | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mni_Mtei | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| nqo_Nkoo | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| nya_Latn_MZ | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| pes_Arab | 100.0 | 100.0 |
| plt_Latn | 100.0 | 100.0 |
| prs_Arab | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| som_Latn | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 16,192 | 99.4 | 99.3 | – | – | – | – |
| best label | 16,192 | 99.4 | 99.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.007 | 100.0 | 0.007 |
| Dutch (nl) | 99.9 | 0.020 | 99.9 | 0.020 |
| English (en) | 96.8 | 0.000 | 97.2 | 0.000 |
| French (fr) | 100.0 | 0.000 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 98.3 | 0.231 | 97.9 | 0.283 |
| Portuguese (pt) | 100.0 | 0.007 | 100.0 | 0.007 |
| Spanish (es) | 100.0 | 0.007 | 100.0 | 0.007 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 98.8 | 0.000 | 98.9 | 0.000 |
| Arabic (ar) | 98.2 | 0.244 | 97.9 | 0.290 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,477 | 2 | 39.1 |
| best label | 2,477 | 2 | 1.6 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 40.2 | 1.5 |
| SRB | 38.0 | 1.7 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 83.6 |
| best label | 2,444 | 1 | 80.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 83.6 | 80.1 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 7,995 | 87.4 | 95.2 | – | – | – | – |
| best label | 7,995 | 87.2 | 95.3 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 94.7 | 0.025 | 94.7 | 0.025 |
| Dutch (nl) | 90.6 | 1.348 | 89.9 | 1.468 |
| English (en) | 83.5 | 0.067 | 83.9 | 0.067 |
| French (fr) | 96.3 | 0.080 | 96.3 | 0.080 |
| German (de) | 95.1 | 0.053 | 95.1 | 0.067 |
| Greek (el) | 71.4 | 0.025 | 71.4 | 0.025 |
| Italian (it) | 95.9 | 0.227 | 95.9 | 0.227 |
| Polish (pl) | 2.8 | 0.876 | 2.5 | 0.976 |
| Portuguese (pt) | 95.5 | 0.374 | 95.2 | 0.427 |
| Spanish (es) | 94.5 | 0.120 | 94.3 | 0.147 |
| Russian (ru) | 98.3 | 0.147 | 98.2 | 0.160 |
| Japanese (ja) | 97.2 | 0.013 | 97.3 | 0.013 |
| Chinese (zh) | 98.8 | 0.072 | 98.8 | 0.072 |
| Arabic (ar) | 99.4 | 0.065 | 99.4 | 0.065 |
| Turkish (tr) | 96.8 | 0.414 | 95.1 | 0.654 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 57.8 |
| best label | 25,407 | 79 | 55.3 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| aze | 0.0 | 0.0 |
| bak | 0.0 | 0.0 |
| ext | 0.0 | 0.0 |
| fro | 2.6 | 0.0 |
| grc | 0.0 | 0.0 |
| tat | 1.8 | 0.0 |
| tuk | 0.0 | 0.0 |
| ukr | 0.0 | 0.0 |
| wuu | 0.0 | 0.0 |
| azj | 0.2 | 0.2 |
| fry | 0.4 | 0.4 |
| oci | 2.4 | 0.6 |
| crh | 0.7 | 0.7 |
| arg | 1.4 | 0.8 |
| yue | 3.1 | 0.9 |
| vec | 2.4 | 1.0 |
| uzb | 2.4 | 2.0 |
| lat | 22.4 | 2.0 |
| heb | 13.6 | 2.2 |
| amh | 2.6 | 2.6 |
| lij | 3.4 | 2.7 |
| ind | 17.0 | 3.0 |
| afr | 5.7 | 3.4 |
| ltg | 23.7 | 5.3 |
| gcr | 12.6 | 5.4 |
| gcf | 29.2 | 12.5 |
| bre | 20.6 | 13.2 |
| hbo | 24.8 | 14.2 |
| rcf | 21.4 | 15.2 |
| msa | 24.6 | 15.6 |
| gla | 40.0 | 29.2 |
| zsm | 34.9 | 29.9 |
| acf | 55.8 | 49.4 |
| guw | 50.0 | 50.0 |
| pcm | 50.0 | 50.0 |
| gug | 58.8 | 55.2 |
| ibo | 76.8 | 75.6 |
| asm | 77.5 | 76.5 |
| lin | 81.8 | 80.0 |
| fil | 86.2 | 81.0 |
| nso | 85.9 | 83.8 |
| yor | 84.6 | 84.0 |
| bik | 85.6 | 84.6 |
| tgl | 88.4 | 84.6 |
| tel | 86.4 | 85.2 |
| mlg | 87.8 | 86.4 |
| sna | 88.2 | 87.6 |
| tam | 88.9 | 87.6 |
| jav | 89.8 | 88.6 |
| kab | 90.5 | 88.8 |
| hau | 91.8 | 90.4 |
| lug | 91.6 | 90.6 |
| bcl | 92.2 | 91.5 |
| mal | 94.8 | 93.2 |
| orm | 93.8 | 93.4 |
| sot | 94.2 | 93.8 |
| fuv | 97.2 | 94.4 |
| kan | 96.6 | 95.8 |
| urd | 98.0 | 97.1 |
| xho | 97.4 | 97.4 |
| swh | 98.0 | 97.8 |
| vie | 98.2 | 97.8 |
| swa | 98.4 | 98.0 |
| ory | 99.2 | 98.4 |
| tha | 98.4 | 98.4 |
| ben | 99.2 | 98.8 |
| pan | 99.4 | 98.8 |
| guj | 99.6 | 99.2 |
| fas | 99.4 | 99.4 |
| gom | 99.7 | 99.4 |
| mar | 99.8 | 99.6 |
| san | 99.8 | 99.6 |
| ace | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| kik | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
