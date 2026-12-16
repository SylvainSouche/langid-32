# joshi-xlmr

[All models](../README.md)

XLM-RoBERTa-base, 5 languages (no licence stated)

Weights: [Joshi-Aryan/Fine_Tuned_HF_Language_Identification_Model](https://huggingface.co/Joshi-Aryan/Fine_Tuned_HF_Language_Identification_Model/tree/e47c0f642c509d74c46c65c161a70ef20ffa37a8)

## Tests run on GitHub

### Our round-4 test split

Single sentences and mixes of 2 to 5 languages, rebuilt from the published dataset

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 13,600 | 98.5 | 99.7 | 0.0 | 0.0 | – | – |
| thresholds tuned by us | 13,600 | 98.4 | 99.5 | 4.3 | 0.0 | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| English (en) | 97.6 | 0.121 | 97.0 | 0.074 |
| French (fr) | 98.2 | 0.138 | 98.2 | 0.147 |
| German (de) | 98.0 | 0.110 | 98.1 | 0.138 |
| Russian (ru) | 99.3 | 0.009 | 99.4 | 0.009 |
| Arabic (ar) | 99.2 | 0.000 | 99.5 | 0.000 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 39,800 | 189 | 0.0 |
| thresholds tuned by us | 39,800 | 189 | 14.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| ace_Arab | 0.0 | 0.0 |
| ace_Latn | 0.0 | 22.0 |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 0.0 | 17.5 |
| als_Latn | 0.0 | 54.0 |
| amh_Ethi | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arb_Latn | 0.0 | 48.5 |
| arg_Latn | 0.0 | 2.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| asm_Beng | 0.0 | 0.0 |
| ast_Latn | 0.0 | 0.0 |
| awa_Deva | 0.0 | 0.0 |
| ayr_Latn | 0.0 | 31.0 |
| azb_Arab | 0.0 | 0.0 |
| azj_Latn | 0.0 | 0.5 |
| bak_Cyrl | 0.0 | 0.0 |
| bam_Latn | 0.0 | 50.0 |
| ban_Latn | 0.0 | 47.0 |
| bel_Cyrl | 0.0 | 0.0 |
| bem_Latn | 0.0 | 58.0 |
| ben_Beng | 0.0 | 3.0 |
| bgc_Deva | 0.0 | 1.0 |
| bho_Deva | 0.0 | 0.5 |
| bjn_Arab | 0.0 | 0.0 |
| bjn_Latn | 0.0 | 18.0 |
| bod_Tibt | 0.0 | 2.5 |
| bos_Latn | 0.0 | 41.5 |
| brx_Deva | 0.0 | 0.0 |
| bug_Latn | 0.0 | 10.5 |
| ccp_Cakm | 0.0 | 0.0 |
| ceb_Latn | 0.0 | 40.5 |
| chv_Cyrl | 0.0 | 0.0 |
| cjk_Latn | 0.0 | 48.5 |
| ckb_Arab | 0.0 | 0.0 |
| crh_Latn | 0.0 | 2.0 |
| cym_Latn | 0.0 | 8.0 |
| dik_Latn | 0.0 | 26.5 |
| dyu_Latn | 0.0 | 4.0 |
| dzo_Tibt | 0.0 | 17.0 |
| epo_Latn | 0.0 | 8.5 |
| eus_Latn | 0.0 | 13.5 |
| ewe_Latn | 0.0 | 16.0 |
| fao_Latn | 0.0 | 2.5 |
| fij_Latn | 0.0 | 12.0 |
| fil_Latn | 0.0 | 10.0 |
| fon_Latn | 0.0 | 35.5 |
| frp_Latn_savo1253 | 0.0 | 0.0 |
| fur_Latn | 0.0 | 0.0 |
| fuv_Latn | 0.0 | 22.5 |
| gaz_Latn | 0.0 | 5.5 |
| gbm_Deva | 0.0 | 1.5 |
| gla_Latn | 0.0 | 72.5 |
| glg_Latn | 0.0 | 10.0 |
| gom_Deva | 0.0 | 0.0 |
| gug_Latn | 0.0 | 2.5 |
| guj_Gujr | 0.0 | 6.0 |
| hat_Latn | 0.0 | 1.5 |
| hau_Latn | 0.0 | 50.5 |
| heb_Hebr | 0.0 | 0.0 |
| hin_Deva | 0.0 | 7.0 |
| hne_Deva | 0.0 | 0.0 |
| hoj_Deva | 0.0 | 0.5 |
| hye_Armn | 0.0 | 0.0 |
| ibo_Latn | 0.0 | 11.0 |
| ilo_Latn | 0.0 | 16.5 |
| ind_Latn | 0.0 | 3.0 |
| jav_Latn | 0.0 | 13.5 |
| kaa_Latn | 0.0 | 0.0 |
| kab_Latn | 0.0 | 59.5 |
| kac_Latn | 0.0 | 49.5 |
| kam_Latn | 0.0 | 49.5 |
| kan_Knda | 0.0 | 18.0 |
| kas_Arab | 0.0 | 0.0 |
| kas_Deva | 0.0 | 0.0 |
| kat_Geor | 0.0 | 0.0 |
| kaz_Cyrl | 0.0 | 0.0 |
| kbp_Latn | 0.0 | 17.5 |
| kea_Latn | 0.0 | 0.0 |
| khk_Cyrl | 0.0 | 1.0 |
| khk_Mong | 0.0 | 0.5 |
| khm_Khmr | 0.0 | 0.0 |
| kik_Latn | 0.0 | 30.5 |
| kin_Latn | 0.0 | 49.5 |
| kir_Cyrl | 0.0 | 0.0 |
| kjh_Cyrl | 0.0 | 0.0 |
| kmb_Latn | 0.0 | 63.0 |
| kmr_Latn | 0.0 | 5.0 |
| knc_Arab | 0.0 | 0.0 |
| knc_Latn | 0.0 | 13.5 |
| ktu_Latn | 0.0 | 39.5 |
| lao_Laoo | 0.0 | 0.5 |
| lij_Latn | 0.0 | 0.0 |
| lim_Latn | 0.0 | 2.5 |
| lin_Latn | 0.0 | 37.0 |
| lld_Latn | 0.0 | 0.0 |
| lld_Latn_gard1241 | 0.0 | 0.5 |
| lmo_Latn | 0.0 | 0.0 |
| lmo_Latn_east2276 | 0.0 | 0.0 |
| ltg_Latn | 0.0 | 0.5 |
| ltz_Latn | 0.0 | 0.0 |
| lua_Latn | 0.0 | 39.0 |
| lug_Latn | 0.0 | 35.5 |
| luo_Latn | 0.0 | 19.5 |
| lus_Latn | 0.0 | 18.5 |
| mag_Deva | 0.0 | 0.0 |
| mai_Deva | 0.0 | 0.0 |
| mal_Mlym | 0.0 | 4.0 |
| mar_Deva | 0.0 | 0.0 |
| mfe_Latn | 0.0 | 7.5 |
| mhr_Cyrl | 0.0 | 0.0 |
| min_Arab | 0.0 | 0.0 |
| min_Latn | 0.0 | 26.5 |
| mkd_Cyrl | 0.0 | 0.0 |
| mni_Beng | 0.0 | 0.0 |
| mni_Mtei | 0.0 | 0.5 |
| mos_Latn | 0.0 | 18.0 |
| mri_Latn | 0.0 | 23.5 |
| mup_Deva | 0.0 | 0.5 |
| mwr_Deva | 0.0 | 0.0 |
| mya_Mymr | 0.0 | 0.5 |
| myv_Cyrl | 0.0 | 0.0 |
| npi_Deva | 0.0 | 0.0 |
| nqo_Nkoo | 0.0 | 0.5 |
| nso_Latn | 0.0 | 11.5 |
| nus_Latn | 0.0 | 41.5 |
| nya_Latn | 0.0 | 41.0 |
| nya_Latn_MZ | 0.0 | 57.5 |
| oci_Latn | 0.0 | 0.0 |
| oci_Latn_aran1260 | 0.0 | 0.0 |
| ory_Orya | 0.0 | 4.5 |
| pag_Latn | 0.0 | 20.0 |
| pan_Guru | 0.0 | 3.0 |
| pap_Latn | 0.0 | 2.5 |
| pbt_Arab | 0.0 | 0.0 |
| pes_Arab | 0.0 | 0.0 |
| plt_Latn | 0.0 | 23.0 |
| prs_Arab | 0.0 | 0.0 |
| quy_Latn | 0.0 | 46.5 |
| run_Latn | 0.0 | 49.5 |
| sag_Latn | 0.0 | 3.5 |
| san_Deva | 0.0 | 0.0 |
| sat_Olck | 0.0 | 0.0 |
| scn_Latn | 0.0 | 0.0 |
| seh_Latn_MZ | 0.0 | 70.0 |
| shn_Mymr | 0.0 | 0.0 |
| sin_Sinh | 0.0 | 11.0 |
| smo_Latn | 0.0 | 0.0 |
| sna_Latn | 0.0 | 32.5 |
| snd_Arab | 0.0 | 0.0 |
| som_Latn | 0.0 | 10.5 |
| sot_Latn | 0.0 | 9.5 |
| srd_Latn | 0.0 | 2.0 |
| srp_Cyrl | 0.0 | 0.0 |
| ssw_Latn | 0.0 | 50.5 |
| sun_Latn | 0.0 | 35.0 |
| swh_Latn | 0.0 | 18.0 |
| szl_Latn | 0.0 | 12.5 |
| tam_Taml | 0.0 | 3.0 |
| taq_Latn | 0.0 | 33.5 |
| taq_Tfng | 0.0 | 0.5 |
| tat_Cyrl | 0.0 | 0.0 |
| tel_Telu | 0.0 | 19.5 |
| tgk_Cyrl | 0.0 | 0.0 |
| tha_Thai | 0.0 | 0.5 |
| tig_Ethi | 0.0 | 0.0 |
| tir_Ethi | 0.0 | 0.0 |
| tpi_Latn | 0.0 | 20.0 |
| tsn_Latn | 0.0 | 12.5 |
| tso_Latn | 0.0 | 38.0 |
| tso_Latn_MZ | 0.0 | 43.0 |
| tuk_Latn | 0.0 | 4.5 |
| tum_Latn | 0.0 | 66.5 |
| twi_Latn_akua1239 | 0.0 | 52.5 |
| twi_Latn_asan1239 | 0.0 | 56.5 |
| tyv_Cyrl | 0.0 | 0.0 |
| uig_Arab | 0.0 | 0.0 |
| ukr_Cyrl | 0.0 | 0.0 |
| umb_Latn | 0.0 | 39.5 |
| urd_Arab | 0.0 | 0.0 |
| uzn_Latn | 0.0 | 2.0 |
| vec_Latn | 0.0 | 0.0 |
| vie_Latn | 0.0 | 17.0 |
| vmw_Latn | 0.0 | 67.0 |
| war_Latn | 0.0 | 26.0 |
| wol_Latn | 0.0 | 6.5 |
| xho_Latn | 0.0 | 52.5 |
| ydd_Hebr | 0.0 | 0.0 |
| yor_Latn | 0.0 | 3.0 |
| yue_Hant | 0.0 | 2.5 |
| zgh_Tfng | 0.0 | 0.0 |
| zsm_Latn | 0.0 | 22.5 |
| zul_Latn | 0.0 | 51.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 5,060 | 100.0 | 100.0 | – | – | – | – |
| thresholds tuned by us | 5,060 | 100.0 | 100.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| English (en) | 100.0 | 0.000 | 100.0 | 0.000 |
| French (fr) | 100.0 | 0.000 | 100.0 | 0.000 |
| German (de) | 100.0 | 0.000 | 100.0 | 0.000 |
| Russian (ru) | 100.0 | 0.000 | 100.0 | 0.000 |
| Arabic (ar) | 100.0 | 0.000 | 100.0 | 0.000 |

</details>

### ParlaSent: Croatian, Bosnian, Serbian

Parliament sentences, labelled by the speaker's country (CC BY-SA 4.0)

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,477 | 2 | 0.0 |
| thresholds tuned by us | 2,477 | 2 | 45.5 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| BiH | 0.0 | 45.2 |
| SRB | 0.0 | 45.7 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 2,444 | 1 | 0.0 |
| thresholds tuned by us | 2,444 | 1 | 1.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| fo | 0.0 | 1.4 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| best label | 3,880 | 98.0 | 98.6 | – | – | – | – |
| thresholds tuned by us | 3,880 | 97.8 | 98.2 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, best label | False alarms, best label | F1, thresholds tuned by us | False alarms, thresholds tuned by us |
| --- | ---: | ---: | ---: | ---: |
| English (en) | 96.0 | 0.888 | 95.7 | 0.532 |
| French (fr) | 97.5 | 0.385 | 97.5 | 0.385 |
| German (de) | 97.3 | 0.296 | 97.0 | 0.414 |
| Russian (ru) | 99.5 | 0.059 | 99.4 | 0.089 |
| Arabic (ar) | 99.7 | 0.000 | 99.7 | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| best label | 25,407 | 79 | 0.0 |
| thresholds tuned by us | 25,407 | 79 | 10.4 |

<details><summary>Each language, worst first</summary>

| Language | None named, best label | None named, thresholds tuned by us |
| --- | ---: | ---: |
| ace | 0.0 | 0.0 |
| acf | 0.0 | 1.4 |
| afr | 0.0 | 21.6 |
| amh | 0.0 | 0.2 |
| arg | 0.0 | 0.8 |
| asm | 0.0 | 0.0 |
| aze | 0.0 | 0.0 |
| azj | 0.0 | 0.2 |
| bak | 0.0 | 0.0 |
| bcl | 0.0 | 25.9 |
| ben | 0.0 | 3.4 |
| bik | 0.0 | 27.2 |
| bre | 0.0 | 1.0 |
| crh | 0.0 | 2.2 |
| ext | 0.0 | 0.0 |
| fas | 0.0 | 0.0 |
| fil | 0.0 | 12.1 |
| fro | 0.0 | 0.0 |
| fry | 0.0 | 2.6 |
| fuv | 0.0 | 13.9 |
| gaz | 0.0 | 0.0 |
| gcf | 0.0 | 0.0 |
| gcr | 0.0 | 0.0 |
| gla | 0.0 | 41.6 |
| gom | 0.0 | 0.0 |
| grc | 0.0 | 0.0 |
| gug | 0.0 | 11.0 |
| guj | 0.0 | 22.6 |
| guw | 0.0 | 0.0 |
| hau | 0.0 | 35.0 |
| hbo | 0.0 | 0.0 |
| heb | 0.0 | 0.2 |
| hin | 0.0 | 1.6 |
| ibo | 0.0 | 23.8 |
| ind | 0.0 | 4.6 |
| jav | 0.0 | 44.2 |
| kab | 0.0 | 31.0 |
| kan | 0.0 | 11.2 |
| kik | 0.0 | 38.7 |
| lat | 0.0 | 53.1 |
| lij | 0.0 | 0.7 |
| lin | 0.0 | 0.0 |
| ltg | 0.0 | 2.6 |
| lug | 0.0 | 36.4 |
| mal | 0.0 | 5.6 |
| mar | 0.0 | 0.0 |
| mlg | 0.0 | 20.6 |
| msa | 0.0 | 28.4 |
| nso | 0.0 | 9.1 |
| nyn | 0.0 | 20.0 |
| oci | 0.0 | 2.4 |
| orm | 0.0 | 8.8 |
| ory | 0.0 | 4.6 |
| pan | 0.0 | 5.6 |
| pcm | 0.0 | 0.0 |
| rcf | 0.0 | 1.0 |
| san | 0.0 | 0.0 |
| sna | 0.0 | 33.2 |
| sot | 0.0 | 7.4 |
| swa | 0.0 | 27.0 |
| swh | 0.0 | 13.0 |
| tam | 0.0 | 7.4 |
| tat | 0.0 | 0.0 |
| tel | 0.0 | 21.8 |
| tgl | 0.0 | 9.4 |
| tha | 0.0 | 3.8 |
| tuk | 0.0 | 4.5 |
| ukr | 0.0 | 0.0 |
| urd | 0.0 | 0.0 |
| uzb | 0.0 | 5.6 |
| uzs | 0.0 | 0.0 |
| vec | 0.0 | 1.6 |
| vie | 0.0 | 14.0 |
| wuu | 0.0 | 0.6 |
| xho | 0.0 | 32.6 |
| yor | 0.0 | 5.0 |
| yue | 0.0 | 3.3 |
| zsm | 0.0 | 31.1 |
| zul | 0.0 | 25.0 |

</details>
