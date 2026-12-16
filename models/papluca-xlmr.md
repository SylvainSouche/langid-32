# papluca-xlmr

[All models](../README.md)

XLM-RoBERTa-base, 20 languages (MIT)

Weights: [papluca/xlm-roberta-base-language-detection](https://huggingface.co/papluca/xlm-roberta-base-language-detection/tree/9865598389ca9d95637462f743f683b51d75b87b)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 43,303 | 93.4 | 98.8 | 0.0 | 0.0 | 0.0 | 0.0 |
| best label | 43,303 | 93.6 | 99.0 | 0.0 | 0.0 | 0.0 | 0.0 |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 92.4 | 0.017 | 92.7 | 0.030 |
| Dutch (nl) | 96.2 | 0.052 | 96.2 | 0.060 |
| English (en) | 88.9 | 0.040 | 89.1 | 0.048 |
| French (fr) | 91.8 | 0.005 | 92.2 | 0.010 |
| German (de) | 94.6 | 0.017 | 94.8 | 0.017 |
| Greek (el) | 94.5 | 0.010 | 94.7 | 0.010 |
| Italian (it) | 94.5 | 0.187 | 94.3 | 0.252 |
| Polish (pl) | 96.3 | 0.012 | 96.4 | 0.017 |
| Portuguese (pt) | 92.7 | 0.239 | 92.7 | 0.259 |
| Spanish (es) | 90.7 | 0.015 | 91.0 | 0.022 |
| Russian (ru) | 91.5 | 0.035 | 91.7 | 0.040 |
| Japanese (ja) | 94.8 | 0.007 | 95.4 | 0.010 |
| Chinese (zh) | 92.4 | 0.000 | 93.4 | 0.000 |
| Arabic (ar) | 93.6 | 0.062 | 93.5 | 0.130 |
| Turkish (tr) | 96.5 | 0.017 | 96.6 | 0.032 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 75.3 |
| best label | 39,800 | 189 | 64.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arg_Latn | 1.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| azj_Latn | 9.5 | 0.0 |
| bak_Cyrl | 3.5 | 0.0 |
| bel_Cyrl | 2.0 | 0.0 |
| crh_Latn | 0.0 | 0.0 |
| cym_Latn | 90.0 | 0.0 |
| eus_Latn | 95.0 | 0.0 |
| fur_Latn | 5.5 | 0.0 |
| glg_Latn | 3.5 | 0.0 |
| kaa_Latn | 1.5 | 0.0 |
| kaz_Cyrl | 1.0 | 0.0 |
| kir_Cyrl | 0.0 | 0.0 |
| lmo_Latn_east2276 | 10.5 | 0.0 |
| mkd_Cyrl | 0.5 | 0.0 |
| myv_Cyrl | 1.0 | 0.0 |
| oci_Latn | 5.0 | 0.0 |
| szl_Latn | 0.0 | 0.0 |
| tat_Cyrl | 6.5 | 0.0 |
| uzn_Latn | 58.0 | 0.0 |
| vec_Latn | 7.5 | 0.0 |
| ast_Latn | 2.0 | 0.5 |
| frp_Latn_savo1253 | 14.0 | 0.5 |
| kjh_Cyrl | 4.5 | 0.5 |
| lij_Latn | 9.0 | 0.5 |
| mhr_Cyrl | 17.5 | 0.5 |
| scn_Latn | 1.0 | 0.5 |
| yue_Hant | 14.5 | 0.5 |
| kmr_Latn | 2.5 | 1.0 |
| lim_Latn | 2.5 | 1.0 |
| ltz_Latn | 5.5 | 1.0 |
| oci_Latn_aran1260 | 15.0 | 1.0 |
| tyv_Cyrl | 13.5 | 1.0 |
| ukr_Cyrl | 82.5 | 1.0 |
| lmo_Latn | 10.5 | 1.5 |
| srd_Latn | 12.5 | 1.5 |
| tuk_Latn | 4.5 | 1.5 |
| hye_Armn | 92.5 | 2.0 |
| chv_Cyrl | 12.0 | 3.0 |
| ace_Arab | 4.5 | 3.5 |
| gla_Latn | 100.0 | 4.0 |
| heb_Hebr | 100.0 | 4.0 |
| lld_Latn | 31.5 | 4.0 |
| lld_Latn_gard1241 | 23.0 | 4.5 |
| min_Arab | 5.0 | 4.5 |
| bjn_Arab | 6.0 | 5.5 |
| zsm_Latn | 98.0 | 6.5 |
| kea_Latn | 14.0 | 7.5 |
| ind_Latn | 100.0 | 9.0 |
| tgk_Cyrl | 62.0 | 10.0 |
| tig_Ethi | 53.5 | 14.0 |
| ltg_Latn | 58.0 | 17.0 |
| als_Latn | 100.0 | 17.5 |
| kat_Geor | 99.0 | 18.0 |
| smo_Latn | 24.5 | 18.5 |
| pap_Latn | 23.5 | 19.5 |
| knc_Arab | 25.5 | 21.0 |
| som_Latn | 99.0 | 23.5 |
| bjn_Latn | 100.0 | 30.5 |
| tir_Ethi | 68.0 | 32.0 |
| bod_Tibt | 100.0 | 32.5 |
| bos_Latn | 100.0 | 35.5 |
| amh_Ethi | 68.5 | 40.0 |
| knc_Latn | 47.5 | 41.5 |
| gug_Latn | 51.0 | 45.0 |
| min_Latn | 99.0 | 45.0 |
| sun_Latn | 99.5 | 49.5 |
| mri_Latn | 64.0 | 52.5 |
| mfe_Latn | 78.0 | 57.5 |
| hat_Latn | 71.0 | 59.0 |
| tpi_Latn | 63.0 | 59.0 |
| quy_Latn | 83.0 | 66.5 |
| uig_Arab | 91.5 | 69.5 |
| taq_Latn | 88.0 | 73.0 |
| epo_Latn | 95.0 | 79.5 |
| ban_Latn | 99.5 | 80.0 |
| plt_Latn | 99.5 | 81.5 |
| yor_Latn | 87.0 | 81.5 |
| dyu_Latn | 95.0 | 84.5 |
| nso_Latn | 88.0 | 84.5 |
| bug_Latn | 88.5 | 85.0 |
| ace_Latn | 94.5 | 86.5 |
| azb_Arab | 90.5 | 87.0 |
| wol_Latn | 93.0 | 88.0 |
| npi_Deva | 100.0 | 88.5 |
| ayr_Latn | 94.5 | 89.0 |
| arb_Latn | 93.0 | 90.0 |
| ilo_Latn | 92.0 | 90.0 |
| tsn_Latn | 92.5 | 92.0 |
| luo_Latn | 94.0 | 92.5 |
| sna_Latn | 94.5 | 93.0 |
| jav_Latn | 99.5 | 93.5 |
| kab_Latn | 95.5 | 93.5 |
| pag_Latn | 94.0 | 93.5 |
| fuv_Latn | 94.0 | 94.0 |
| lus_Latn | 95.0 | 94.0 |
| srp_Cyrl | 97.5 | 94.0 |
| kin_Latn | 95.0 | 94.5 |
| lua_Latn | 97.5 | 94.5 |
| sag_Latn | 96.5 | 94.5 |
| sot_Latn | 96.5 | 95.0 |
| dik_Latn | 96.5 | 95.5 |
| war_Latn | 99.0 | 95.5 |
| ewe_Latn | 99.0 | 96.0 |
| mos_Latn | 97.5 | 96.0 |
| gaz_Latn | 99.0 | 96.5 |
| run_Latn | 97.5 | 96.5 |
| umb_Latn | 97.5 | 96.5 |
| tso_Latn_MZ | 98.5 | 97.0 |
| bam_Latn | 97.5 | 97.5 |
| fil_Latn | 100.0 | 97.5 |
| khm_Khmr | 100.0 | 97.5 |
| twi_Latn_asan1239 | 98.5 | 97.5 |
| ceb_Latn | 99.0 | 98.0 |
| cjk_Latn | 98.0 | 98.0 |
| fao_Latn | 99.0 | 98.0 |
| fij_Latn | 98.5 | 98.0 |
| lin_Latn | 99.0 | 98.0 |
| lug_Latn | 98.0 | 98.0 |
| nya_Latn | 98.0 | 98.0 |
| kam_Latn | 99.0 | 98.5 |
| nya_Latn_MZ | 98.5 | 98.5 |
| twi_Latn_akua1239 | 98.5 | 98.5 |
| bem_Latn | 99.0 | 99.0 |
| fon_Latn | 99.5 | 99.0 |
| kas_Arab | 99.0 | 99.0 |
| ktu_Latn | 99.0 | 99.0 |
| mya_Mymr | 100.0 | 99.0 |
| tso_Latn | 99.0 | 99.0 |
| vmw_Latn | 99.0 | 99.0 |
| dzo_Tibt | 100.0 | 99.5 |
| hau_Latn | 100.0 | 99.5 |
| ibo_Latn | 99.5 | 99.5 |
| kik_Latn | 99.5 | 99.5 |
| pes_Arab | 100.0 | 99.5 |
| prs_Arab | 100.0 | 99.5 |
| seh_Latn_MZ | 100.0 | 99.5 |
| sin_Sinh | 100.0 | 99.5 |
| ssw_Latn | 99.5 | 99.5 |
| asm_Beng | 100.0 | 100.0 |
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
| hin_Deva | 100.0 | 100.0 |
| hne_Deva | 100.0 | 100.0 |
| hoj_Deva | 100.0 | 100.0 |
| kac_Latn | 100.0 | 100.0 |
| kan_Knda | 100.0 | 100.0 |
| kas_Deva | 100.0 | 100.0 |
| kbp_Latn | 100.0 | 100.0 |
| khk_Cyrl | 100.0 | 100.0 |
| khk_Mong | 100.0 | 100.0 |
| kmb_Latn | 100.0 | 100.0 |
| lao_Laoo | 100.0 | 100.0 |
| mag_Deva | 100.0 | 100.0 |
| mai_Deva | 100.0 | 100.0 |
| mal_Mlym | 100.0 | 100.0 |
| mar_Deva | 100.0 | 100.0 |
| mni_Beng | 100.0 | 100.0 |
| mni_Mtei | 100.0 | 100.0 |
| mup_Deva | 100.0 | 100.0 |
| mwr_Deva | 100.0 | 100.0 |
| nqo_Nkoo | 100.0 | 100.0 |
| nus_Latn | 100.0 | 100.0 |
| ory_Orya | 100.0 | 100.0 |
| pan_Guru | 100.0 | 100.0 |
| pbt_Arab | 100.0 | 100.0 |
| san_Deva | 100.0 | 100.0 |
| sat_Olck | 100.0 | 100.0 |
| shn_Mymr | 100.0 | 100.0 |
| snd_Arab | 100.0 | 100.0 |
| swh_Latn | 100.0 | 100.0 |
| tam_Taml | 100.0 | 100.0 |
| taq_Tfng | 100.0 | 100.0 |
| tel_Telu | 100.0 | 100.0 |
| tha_Thai | 100.0 | 100.0 |
| tum_Latn | 100.0 | 100.0 |
| urd_Arab | 100.0 | 100.0 |
| vie_Latn | 100.0 | 100.0 |
| xho_Latn | 100.0 | 100.0 |
| ydd_Hebr | 100.0 | 100.0 |
| zgh_Tfng | 100.0 | 100.0 |
| zul_Latn | 100.0 | 100.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 16,192 | 99.3 | 98.6 | – | – | – | – |
| best label | 16,192 | 99.3 | 99.1 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 100.0 | 0.007 | 100.0 | 0.007 |
| Dutch (nl) | 100.0 | 0.000 | 100.0 | 0.000 |
| English (en) | 99.8 | 0.000 | 99.9 | 0.000 |
| French (fr) | 99.9 | 0.000 | 99.9 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Greek (el) | 100.0 | 0.000 | 100.0 | 0.000 |
| Italian (it) | 100.0 | 0.000 | 100.0 | 0.000 |
| Polish (pl) | 100.0 | 0.000 | 100.0 | 0.000 |
| Portuguese (pt) | 100.0 | 0.007 | 99.7 | 0.046 |
| Spanish (es) | 99.9 | 0.000 | 99.9 | 0.000 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Japanese (ja) | 100.0 | 0.000 | 100.0 | 0.000 |
| Chinese (zh) | 94.2 | 0.000 | 96.4 | 0.000 |
| Arabic (ar) | 96.3 | 0.507 | 93.7 | 0.896 |
| Turkish (tr) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,477 | 2 | 98.9 |
| best label | 2,477 | 2 | 45.1 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| SRB | 99.3 | 42.4 |
| BiH | 98.5 | 47.8 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 98.0 |
| best label | 2,444 | 1 | 95.7 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 98.0 | 95.7 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 15 languages among ours: bg, nl, en, fr, de, el, it, pl, pt, es, ru, ja, zh, ar, tr.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 7,995 | 92.6 | 94.9 | – | – | – | – |
| best label | 7,995 | 90.8 | 95.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| Bulgarian (bg) | 92.2 | 0.127 | 91.3 | 0.152 |
| Dutch (nl) | 97.6 | 0.280 | 97.1 | 0.374 |
| English (en) | 91.3 | 0.254 | 92.3 | 0.334 |
| French (fr) | 95.2 | 0.040 | 95.4 | 0.053 |
| German (de) | 96.1 | 0.053 | 96.3 | 0.067 |
| Greek (el) | 83.3 | 0.000 | 83.3 | 0.000 |
| Italian (it) | 94.9 | 0.494 | 94.3 | 0.587 |
| Polish (pl) | 66.7 | 0.013 | 40.0 | 0.037 |
| Portuguese (pt) | 92.2 | 0.827 | 91.7 | 0.921 |
| Spanish (es) | 90.4 | 0.040 | 90.5 | 0.053 |
| Russian (ru) | 96.8 | 0.147 | 97.1 | 0.147 |
| Japanese (ja) | 97.3 | 0.013 | 97.7 | 0.013 |
| Chinese (zh) | 96.8 | 0.014 | 98.0 | 0.043 |
| Arabic (ar) | 99.2 | 0.065 | 99.0 | 0.245 |
| Turkish (tr) | 98.7 | 0.093 | 98.4 | 0.133 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 70.1 |
| best label | 25,407 | 79 | 57.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| aze | 24.1 | 0.0 |
| azj | 14.2 | 0.0 |
| bak | 15.2 | 0.0 |
| fro | 10.3 | 0.0 |
| grc | 0.0 | 0.0 |
| pcm | 50.0 | 0.0 |
| tuk | 0.0 | 0.0 |
| ukr | 0.0 | 0.0 |
| wuu | 1.4 | 0.2 |
| crh | 2.7 | 1.0 |
| fry | 2.4 | 1.8 |
| oci | 9.0 | 1.8 |
| tat | 11.2 | 2.0 |
| lij | 10.9 | 2.0 |
| arg | 3.4 | 2.4 |
| vec | 7.6 | 2.4 |
| yue | 15.0 | 5.9 |
| uzb | 56.8 | 6.8 |
| afr | 9.1 | 8.0 |
| gcf | 33.3 | 8.3 |
| zsm | 93.8 | 8.5 |
| msa | 95.2 | 9.2 |
| bre | 84.4 | 11.6 |
| rcf | 31.2 | 12.5 |
| ext | 14.3 | 14.3 |
| gcr | 41.4 | 17.1 |
| ltg | 73.7 | 21.1 |
| heb | 99.2 | 22.0 |
| ind | 96.8 | 23.0 |
| gla | 89.2 | 24.4 |
| lat | 81.6 | 40.8 |
| acf | 57.4 | 41.6 |
| amh | 78.2 | 42.8 |
| guw | 50.0 | 50.0 |
| hbo | 97.8 | 57.6 |
| nyn | 60.0 | 60.0 |
| gug | 74.8 | 67.0 |
| nso | 76.8 | 70.7 |
| ibo | 83.9 | 82.7 |
| kab | 89.7 | 82.8 |
| yor | 88.0 | 83.0 |
| mlg | 91.2 | 84.2 |
| jav | 95.8 | 84.8 |
| sna | 91.6 | 87.8 |
| hau | 92.4 | 88.4 |
| orm | 95.8 | 90.0 |
| gaz | 90.9 | 90.9 |
| lug | 93.6 | 91.2 |
| bik | 94.4 | 91.4 |
| fuv | 97.2 | 91.7 |
| lin | 94.5 | 92.7 |
| kik | 95.2 | 93.5 |
| bcl | 95.9 | 94.1 |
| sot | 95.4 | 94.2 |
| tgl | 97.6 | 94.4 |
| fil | 96.5 | 94.8 |
| xho | 97.8 | 97.4 |
| tam | 98.8 | 97.5 |
| swa | 98.4 | 97.8 |
| swh | 98.4 | 97.8 |
| urd | 98.5 | 98.0 |
| ory | 99.0 | 98.8 |
| fas | 99.4 | 99.0 |
| asm | 99.1 | 99.1 |
| pan | 99.2 | 99.2 |
| mal | 99.4 | 99.4 |
| san | 99.8 | 99.4 |
| vie | 99.4 | 99.4 |
| ben | 99.8 | 99.6 |
| tha | 99.8 | 99.6 |
| guj | 100.0 | 99.8 |
| kan | 99.8 | 99.8 |
| mar | 100.0 | 99.8 |
| ace | 100.0 | 100.0 |
| gom | 100.0 | 100.0 |
| hin | 100.0 | 100.0 |
| tel | 100.0 | 100.0 |
| uzs | 100.0 | 100.0 |
| zul | 100.0 | 100.0 |

</details>
