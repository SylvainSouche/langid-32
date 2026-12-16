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
| best label | 43,303 | 93.5 | 98.8 | 0.0 | 0.0 | 0.0 | 0.0 |
| thresholds tuned by us | 43,303 | 93.8 | 98.9 | 2.0 | 0.1 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 92.6 | 0.005 | 92.8 | 0.010 |
| Dutch (nl) | 94.8 | 0.210 | 94.9 | 0.175 |
| English (en) | 86.2 | 0.013 | 87.8 | 0.022 |
| French (fr) | 92.3 | 0.015 | 92.4 | 0.017 |
| German (de) | 93.5 | 0.015 | 93.8 | 0.022 |
| Greek (el) | 94.8 | 0.007 | 95.1 | 0.007 |
| Italian (it) | 94.2 | 0.100 | 94.1 | 0.095 |
| Polish (pl) | 94.6 | 0.405 | 96.5 | 0.077 |
| Portuguese (pt) | 93.4 | 0.112 | 93.4 | 0.117 |
| Spanish (es) | 92.9 | 0.080 | 93.0 | 0.095 |
| Russian (ru) | 93.3 | 0.118 | 93.3 | 0.118 |
| Japanese (ja) | 95.2 | 0.007 | 95.4 | 0.007 |
| Chinese (zh) | 93.5 | 0.000 | 93.9 | 0.000 |
| Arabic (ar) | 93.7 | 0.045 | 93.8 | 0.055 |
| Turkish (tr) | 96.8 | 0.065 | 96.6 | 0.107 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 63.7 |
| thresholds tuned by us | 39,800 | 189 | 62.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 0.0 | 0.0 |
| als_Latn | 0.0 | 0.0 |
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
| bod_Tibt | 3.5 | 0.0 |
| chv_Cyrl | 0.0 | 0.0 |
| crh_Latn | 0.0 | 0.0 |
| eus_Latn | 0.0 | 0.0 |
| fur_Latn | 0.0 | 0.5 |
| glg_Latn | 0.0 | 0.0 |
| heb_Hebr | 0.0 | 0.0 |
| hye_Armn | 0.0 | 0.0 |
| ind_Latn | 0.0 | 59.5 |
| kaa_Latn | 0.0 | 0.0 |
| kat_Geor | 0.0 | 0.0 |
| kaz_Cyrl | 0.0 | 0.0 |
| khk_Mong | 73.0 | 0.0 |
| kir_Cyrl | 0.0 | 0.0 |
| kjh_Cyrl | 0.0 | 0.0 |
| lmo_Latn_east2276 | 0.0 | 0.0 |
| ltz_Latn | 0.0 | 0.0 |
| mhr_Cyrl | 0.0 | 0.0 |
| mkd_Cyrl | 0.0 | 0.0 |
| myv_Cyrl | 0.0 | 0.0 |
| oci_Latn | 0.0 | 0.0 |
| szl_Latn | 0.0 | 0.5 |
| tat_Cyrl | 0.0 | 0.0 |
| tgk_Cyrl | 0.0 | 0.0 |
| tig_Ethi | 0.5 | 0.0 |
| tyv_Cyrl | 0.0 | 0.0 |
| ukr_Cyrl | 0.0 | 0.0 |
| vec_Latn | 0.0 | 2.5 |
| yue_Hant | 0.0 | 0.0 |
| dzo_Tibt | 0.5 | 0.5 |
| frp_Latn_savo1253 | 0.5 | 0.5 |
| kmr_Latn | 2.0 | 0.5 |
| lij_Latn | 0.5 | 1.0 |
| lim_Latn | 0.5 | 0.5 |
| oci_Latn_aran1260 | 0.5 | 0.5 |
| tir_Ethi | 0.5 | 0.5 |
| tuk_Latn | 0.5 | 0.5 |
| srd_Latn | 1.5 | 1.0 |
| uzn_Latn | 1.0 | 1.0 |
| lmo_Latn | 1.5 | 2.0 |
| min_Arab | 1.5 | 1.5 |
| ace_Arab | 2.0 | 2.0 |
| amh_Ethi | 3.0 | 2.0 |
| bos_Latn | 2.5 | 4.5 |
| epo_Latn | 7.0 | 2.5 |
| scn_Latn | 2.5 | 2.5 |
| bjn_Arab | 4.0 | 3.0 |
| lld_Latn | 4.0 | 3.0 |
| ltg_Latn | 6.0 | 4.0 |
| srp_Cyrl | 46.5 | 4.0 |
| lld_Latn_gard1241 | 8.0 | 7.0 |
| khk_Cyrl | 24.5 | 8.5 |
| zsm_Latn | 10.0 | 27.0 |
| gla_Latn | 36.0 | 14.0 |
| kea_Latn | 15.5 | 16.0 |
| mfe_Latn | 19.5 | 21.0 |
| pap_Latn | 32.5 | 31.0 |
| uig_Arab | 37.0 | 32.5 |
| gug_Latn | 38.0 | 34.0 |
| asm_Beng | 48.0 | 36.5 |
| knc_Arab | 45.0 | 45.0 |
| sin_Sinh | 60.5 | 53.5 |
| knc_Latn | 61.0 | 59.5 |
| hat_Latn | 62.5 | 62.5 |
| ydd_Hebr | 68.0 | 70.5 |
| smo_Latn | 73.5 | 71.5 |
| sun_Latn | 89.0 | 73.0 |
| tpi_Latn | 74.5 | 74.5 |
| fao_Latn | 83.0 | 75.5 |
| mri_Latn | 87.0 | 75.5 |
| mni_Beng | 79.0 | 76.0 |
| bug_Latn | 82.0 | 81.0 |
| fil_Latn | 94.0 | 81.5 |
| tel_Telu | 88.5 | 81.5 |
| min_Latn | 86.5 | 82.0 |
| bjn_Latn | 82.5 | 86.0 |
| dyu_Latn | 83.5 | 82.5 |
| quy_Latn | 85.5 | 84.0 |
| ban_Latn | 84.5 | 84.5 |
| yor_Latn | 85.5 | 86.0 |
| ace_Latn | 87.0 | 87.0 |
| ceb_Latn | 94.0 | 87.5 |
| taq_Latn | 92.0 | 88.0 |
| taq_Tfng | 97.0 | 88.5 |
| pag_Latn | 89.5 | 89.5 |
| dik_Latn | 93.5 | 90.0 |
| wol_Latn | 91.0 | 90.0 |
| tam_Taml | 97.5 | 91.5 |
| ayr_Latn | 96.0 | 92.0 |
| cym_Latn | 96.5 | 92.0 |
| luo_Latn | 93.0 | 93.5 |
| nso_Latn | 94.5 | 93.0 |
| fuv_Latn | 94.0 | 94.0 |
| ilo_Latn | 95.0 | 94.5 |
| war_Latn | 96.5 | 95.0 |
| jav_Latn | 96.0 | 95.5 |
| arb_Latn | 96.5 | 96.0 |
| npi_Deva | 99.5 | 96.0 |
| mya_Mymr | 97.5 | 96.5 |
| sot_Latn | 96.5 | 96.5 |
| tsn_Latn | 96.5 | 97.0 |
| ewe_Latn | 98.0 | 97.0 |
| kab_Latn | 97.5 | 97.0 |
| mos_Latn | 97.0 | 97.5 |
| sna_Latn | 97.0 | 97.5 |
| twi_Latn_asan1239 | 97.0 | 97.0 |
| kin_Latn | 97.5 | 97.5 |
| lug_Latn | 97.5 | 98.0 |
| sag_Latn | 97.5 | 97.5 |
| umb_Latn | 98.0 | 97.5 |
| khm_Khmr | 98.0 | 98.0 |
| lin_Latn | 98.0 | 98.0 |
| lus_Latn | 99.0 | 98.0 |
| azb_Arab | 98.5 | 98.5 |
| bam_Latn | 99.0 | 98.5 |
| bem_Latn | 98.5 | 98.5 |
| kik_Latn | 99.0 | 98.5 |
| tso_Latn_MZ | 98.5 | 98.5 |
| ktu_Latn | 99.0 | 99.0 |
| mal_Mlym | 99.0 | 99.5 |
| nya_Latn | 99.0 | 99.0 |
| run_Latn | 99.0 | 99.0 |
| ssw_Latn | 99.0 | 99.0 |
| twi_Latn_akua1239 | 99.0 | 99.0 |
| vmw_Latn | 99.0 | 99.0 |
| cjk_Latn | 99.5 | 99.5 |
| fij_Latn | 99.5 | 99.5 |
| fon_Latn | 100.0 | 99.5 |
| gaz_Latn | 99.5 | 99.5 |
| ibo_Latn | 99.5 | 99.5 |
| kam_Latn | 99.5 | 99.5 |
| kan_Knda | 100.0 | 99.5 |
| lua_Latn | 99.5 | 99.5 |
| seh_Latn_MZ | 99.5 | 99.5 |
| som_Latn | 100.0 | 99.5 |
| tso_Latn | 99.5 | 100.0 |
| tum_Latn | 100.0 | 99.5 |
| awa_Deva | 100.0 | 100.0 |
| ben_Beng | 100.0 | 100.0 |
| bgc_Deva | 100.0 | 100.0 |
| bho_Deva | 100.0 | 100.0 |
| brx_Deva | 100.0 | 100.0 |
| ccp_Cakm | 100.0 | 100.0 |
| ckb_Arab | 100.0 | 100.0 |
| gbm_Deva | 100.0 | 100.0 |
| gom_Deva | 100.0 | 100.0 |
| guj_Gujr | 100.0 | 100.0 |
| hau_Latn | 100.0 | 100.0 |
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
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
| swh_Latn | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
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
| best label | 16,192 | 99.4 | 99.4 | – | – | – | – |
| thresholds tuned by us | 16,192 | 99.6 | 99.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.007 | 100.0 | 0.007 |
| Dutch (nl) | 99.9 | 0.020 | 99.9 | 0.020 |
| English (en) | 97.2 | 0.000 | 98.6 | 0.000 |
| French (fr) | 100.0 | 0.000 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 97.9 | 0.283 | 99.9 | 0.020 |
| Portuguese (pt) | 100.0 | 0.007 | 100.0 | 0.007 |
| Spanish (es) | 100.0 | 0.007 | 100.0 | 0.007 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 98.9 | 0.000 | 99.5 | 0.000 |
| Arabic (ar) | 97.9 | 0.290 | 96.6 | 0.474 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.007 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,477 | 2 | 1.6 |
| thresholds tuned by us | 2,477 | 2 | 4.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 1.5 | 3.8 |
| SRB | 1.7 | 4.5 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 80.1 |
| thresholds tuned by us | 2,444 | 1 | 75.8 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 80.1 | 75.8 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 7,995 | 87.2 | 95.3 | – | – | – | – |
| thresholds tuned by us | 7,995 | 87.6 | 95.4 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 94.7 | 0.025 | 94.2 | 0.038 |
| Dutch (nl) | 89.9 | 1.468 | 92.6 | 1.041 |
| English (en) | 83.9 | 0.067 | 85.3 | 0.080 |
| French (fr) | 96.3 | 0.080 | 96.3 | 0.120 |
| German (de) | 95.1 | 0.067 | 95.1 | 0.133 |
| Greek (el) | 71.4 | 0.025 | 71.4 | 0.025 |
| Italian (it) | 95.9 | 0.227 | 95.9 | 0.227 |
| Polish (pl) | 2.5 | 0.976 | 7.4 | 0.313 |
| Portuguese (pt) | 95.2 | 0.427 | 95.4 | 0.400 |
| Spanish (es) | 94.3 | 0.147 | 94.2 | 0.187 |
| Russian (ru) | 98.2 | 0.160 | 98.4 | 0.133 |
| Japanese (ja) | 97.3 | 0.013 | 97.5 | 0.013 |
| Chinese (zh) | 98.8 | 0.072 | 99.1 | 0.072 |
| Arabic (ar) | 99.4 | 0.065 | 99.3 | 0.147 |
| Turkish (tr) | 95.1 | 0.654 | 92.6 | 1.041 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 55.3 |
| thresholds tuned by us | 25,407 | 79 | 55.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| aze | 0.0 | 0.0 |
| bak | 0.0 | 0.0 |
| ext | 0.0 | 0.0 |
| fro | 0.0 | 0.0 |
| grc | 0.0 | 0.0 |
| tat | 0.0 | 0.0 |
| tuk | 0.0 | 0.0 |
| ukr | 0.0 | 0.0 |
| wuu | 0.0 | 0.4 |
| azj | 0.2 | 0.2 |
| fry | 0.4 | 0.4 |
| oci | 0.6 | 0.4 |
| crh | 0.7 | 1.0 |
| arg | 0.8 | 1.6 |
| yue | 0.9 | 1.2 |
| vec | 1.0 | 3.2 |
| heb | 2.2 | 1.4 |
| hbo | 14.2 | 2.0 |
| uzb | 2.0 | 2.2 |
| lat | 2.0 | 12.2 |
| amh | 2.6 | 2.2 |
| afr | 3.4 | 2.3 |
| ltg | 5.3 | 2.6 |
| lij | 2.7 | 2.7 |
| ind | 3.0 | 44.2 |
| gcr | 5.4 | 6.3 |
| bre | 13.2 | 7.0 |
| gcf | 12.5 | 16.7 |
| rcf | 15.2 | 16.0 |
| msa | 15.6 | 23.6 |
| gla | 29.2 | 16.4 |
| zsm | 29.9 | 34.0 |
| acf | 49.4 | 48.8 |
| guw | 50.0 | 50.0 |
| pcm | 50.0 | 100.0 |
| gug | 55.2 | 51.6 |
| asm | 76.5 | 69.0 |
| ibo | 75.6 | 76.8 |
| fil | 81.0 | 75.9 |
| tgl | 84.6 | 76.8 |
| fuv | 94.4 | 77.8 |
| tel | 85.2 | 79.0 |
| lin | 80.0 | 80.0 |
| yor | 84.0 | 81.8 |
| tam | 87.6 | 82.7 |
| nso | 83.8 | 82.8 |
| bik | 84.6 | 83.6 |
| kab | 88.8 | 86.2 |
| mlg | 86.4 | 86.8 |
| sna | 87.6 | 87.0 |
| jav | 88.6 | 87.6 |
| bcl | 91.5 | 89.3 |
| hau | 90.4 | 90.0 |
| lug | 90.6 | 91.2 |
| sot | 93.8 | 91.8 |
| mal | 93.2 | 92.2 |
| orm | 93.4 | 93.4 |
| kan | 95.8 | 94.2 |
| urd | 97.1 | 98.0 |
| xho | 97.4 | 97.4 |
| swh | 97.8 | 98.0 |
| vie | 97.8 | 98.2 |
| swa | 98.0 | 98.0 |
| tha | 98.4 | 98.2 |
| kik | 100.0 | 98.4 |
| ory | 98.4 | 99.0 |
| ben | 98.8 | 98.6 |
| pan | 98.8 | 98.6 |
| fas | 99.4 | 98.8 |
| guj | 99.2 | 99.4 |
| gom | 99.4 | 99.4 |
| mar | 99.6 | 99.6 |
| san | 99.6 | 99.8 |
| ace | 100.0 | 100.0 |
| gaz | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| nyn | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
