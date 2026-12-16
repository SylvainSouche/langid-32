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
| fixed rule | 13,600 | 98.4 | 99.7 | 0.0 | 0.0 | – | – |
| best label | 13,600 | 98.5 | 99.7 | 0.0 | 0.0 | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| English (en) | 97.5 | 0.121 | 97.6 | 0.121 |
| French (fr) | 98.2 | 0.120 | 98.2 | 0.138 |
| German (de) | 98.0 | 0.110 | 98.0 | 0.110 |
| Russian (ru) | 99.3 | 0.009 | 99.3 | 0.009 |
| Arabic (ar) | 99.2 | 0.000 | 99.2 | 0.000 |

</details>

### FLORES+, 189 languages outside ours

Texts in none of our languages: does the model still name one of its own?

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 39,800 | 189 | 7.7 |
| best label | 39,800 | 189 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| ace_Arab | 0.0 | 0.0 |
| ace_Latn | 10.5 | 0.0 |
| acm_Arab | 0.0 | 0.0 |
| acq_Arab | 0.0 | 0.0 |
| aeb_Arab | 0.0 | 0.0 |
| afr_Latn | 10.0 | 0.0 |
| als_Latn | 42.0 | 0.0 |
| amh_Ethi | 0.0 | 0.0 |
| apc_Arab_nort3139 | 0.0 | 0.0 |
| apc_Arab_sout3123 | 0.0 | 0.0 |
| apd_Arab | 0.0 | 0.0 |
| arb_Latn | 11.5 | 0.0 |
| arg_Latn | 1.0 | 0.0 |
| ars_Arab | 0.0 | 0.0 |
| ary_Arab | 0.0 | 0.0 |
| arz_Arab | 0.0 | 0.0 |
| asm_Beng | 1.0 | 0.0 |
| ast_Latn | 2.0 | 0.0 |
| awa_Deva | 3.5 | 0.0 |
| ayr_Latn | 22.0 | 0.0 |
| azb_Arab | 0.0 | 0.0 |
| azj_Latn | 10.0 | 0.0 |
| bak_Cyrl | 0.0 | 0.0 |
| bam_Latn | 15.5 | 0.0 |
| ban_Latn | 4.0 | 0.0 |
| bel_Cyrl | 0.0 | 0.0 |
| bem_Latn | 6.5 | 0.0 |
| ben_Beng | 5.0 | 0.0 |
| bgc_Deva | 3.5 | 0.0 |
| bho_Deva | 2.0 | 0.0 |
| bjn_Arab | 0.0 | 0.0 |
| bjn_Latn | 2.5 | 0.0 |
| bod_Tibt | 20.0 | 0.0 |
| bos_Latn | 12.0 | 0.0 |
| brx_Deva | 3.5 | 0.0 |
| bug_Latn | 2.5 | 0.0 |
| ccp_Cakm | 0.5 | 0.0 |
| ceb_Latn | 3.5 | 0.0 |
| chv_Cyrl | 0.0 | 0.0 |
| cjk_Latn | 6.5 | 0.0 |
| ckb_Arab | 0.0 | 0.0 |
| crh_Latn | 24.0 | 0.0 |
| cym_Latn | 1.0 | 0.0 |
| dik_Latn | 21.5 | 0.0 |
| dyu_Latn | 2.0 | 0.0 |
| dzo_Tibt | 13.5 | 0.0 |
| epo_Latn | 27.5 | 0.0 |
| eus_Latn | 40.5 | 0.0 |
| ewe_Latn | 11.5 | 0.0 |
| fao_Latn | 25.0 | 0.0 |
| fij_Latn | 13.5 | 0.0 |
| fil_Latn | 0.0 | 0.0 |
| fon_Latn | 13.5 | 0.0 |
| frp_Latn_savo1253 | 0.0 | 0.0 |
| fur_Latn | 0.0 | 0.0 |
| fuv_Latn | 7.0 | 0.0 |
| gaz_Latn | 17.0 | 0.0 |
| gbm_Deva | 5.5 | 0.0 |
| gla_Latn | 4.5 | 0.0 |
| glg_Latn | 6.5 | 0.0 |
| gom_Deva | 5.5 | 0.0 |
| gug_Latn | 2.5 | 0.0 |
| guj_Gujr | 41.0 | 0.0 |
| hat_Latn | 1.0 | 0.0 |
| hau_Latn | 8.5 | 0.0 |
| heb_Hebr | 0.5 | 0.0 |
| hin_Deva | 4.0 | 0.0 |
| hne_Deva | 3.5 | 0.0 |
| hoj_Deva | 6.5 | 0.0 |
| hye_Armn | 0.5 | 0.0 |
| ibo_Latn | 32.5 | 0.0 |
| ilo_Latn | 7.0 | 0.0 |
| ind_Latn | 0.0 | 0.0 |
| jav_Latn | 1.0 | 0.0 |
| kaa_Latn | 12.0 | 0.0 |
| kab_Latn | 10.0 | 0.0 |
| kac_Latn | 14.5 | 0.0 |
| kam_Latn | 9.5 | 0.0 |
| kan_Knda | 6.0 | 0.0 |
| kas_Arab | 0.0 | 0.0 |
| kas_Deva | 1.0 | 0.0 |
| kat_Geor | 7.0 | 0.0 |
| kaz_Cyrl | 0.0 | 0.0 |
| kbp_Latn | 31.5 | 0.0 |
| kea_Latn | 0.0 | 0.0 |
| khk_Cyrl | 7.5 | 0.0 |
| khk_Mong | 70.5 | 0.0 |
| khm_Khmr | 0.0 | 0.0 |
| kik_Latn | 31.0 | 0.0 |
| kin_Latn | 16.5 | 0.0 |
| kir_Cyrl | 0.0 | 0.0 |
| kjh_Cyrl | 0.0 | 0.0 |
| kmb_Latn | 7.5 | 0.0 |
| kmr_Latn | 37.5 | 0.0 |
| knc_Arab | 0.0 | 0.0 |
| knc_Latn | 15.0 | 0.0 |
| ktu_Latn | 16.0 | 0.0 |
| lao_Laoo | 7.5 | 0.0 |
| lij_Latn | 0.0 | 0.0 |
| lim_Latn | 3.5 | 0.0 |
| lin_Latn | 17.5 | 0.0 |
| lld_Latn | 0.0 | 0.0 |
| lld_Latn_gard1241 | 0.0 | 0.0 |
| lmo_Latn | 0.0 | 0.0 |
| lmo_Latn_east2276 | 0.0 | 0.0 |
| ltg_Latn | 26.5 | 0.0 |
| ltz_Latn | 0.5 | 0.0 |
| lua_Latn | 14.5 | 0.0 |
| lug_Latn | 18.5 | 0.0 |
| luo_Latn | 10.0 | 0.0 |
| lus_Latn | 1.5 | 0.0 |
| mag_Deva | 2.5 | 0.0 |
| mai_Deva | 3.5 | 0.0 |
| mal_Mlym | 11.0 | 0.0 |
| mar_Deva | 9.5 | 0.0 |
| mfe_Latn | 2.0 | 0.0 |
| mhr_Cyrl | 0.0 | 0.0 |
| min_Arab | 0.0 | 0.0 |
| min_Latn | 3.5 | 0.0 |
| mkd_Cyrl | 0.0 | 0.0 |
| mni_Beng | 4.5 | 0.0 |
| mni_Mtei | 2.0 | 0.0 |
| mos_Latn | 23.5 | 0.0 |
| mri_Latn | 17.5 | 0.0 |
| mup_Deva | 2.0 | 0.0 |
| mwr_Deva | 2.0 | 0.0 |
| mya_Mymr | 5.0 | 0.0 |
| myv_Cyrl | 0.0 | 0.0 |
| npi_Deva | 0.0 | 0.0 |
| nqo_Nkoo | 0.0 | 0.0 |
| nso_Latn | 8.5 | 0.0 |
| nus_Latn | 21.0 | 0.0 |
| nya_Latn | 12.0 | 0.0 |
| nya_Latn_MZ | 12.0 | 0.0 |
| oci_Latn | 0.0 | 0.0 |
| oci_Latn_aran1260 | 0.5 | 0.0 |
| ory_Orya | 10.5 | 0.0 |
| pag_Latn | 1.5 | 0.0 |
| pan_Guru | 12.0 | 0.0 |
| pap_Latn | 0.5 | 0.0 |
| pbt_Arab | 1.0 | 0.0 |
| pes_Arab | 0.0 | 0.0 |
| plt_Latn | 18.5 | 0.0 |
| prs_Arab | 0.0 | 0.0 |
| quy_Latn | 21.0 | 0.0 |
| run_Latn | 15.5 | 0.0 |
| sag_Latn | 5.0 | 0.0 |
| san_Deva | 0.0 | 0.0 |
| sat_Olck | 0.5 | 0.0 |
| scn_Latn | 0.0 | 0.0 |
| seh_Latn_MZ | 5.5 | 0.0 |
| shn_Mymr | 0.5 | 0.0 |
| sin_Sinh | 8.5 | 0.0 |
| smo_Latn | 0.5 | 0.0 |
| sna_Latn | 28.5 | 0.0 |
| snd_Arab | 2.0 | 0.0 |
| som_Latn | 25.5 | 0.0 |
| sot_Latn | 7.5 | 0.0 |
| srd_Latn | 0.0 | 0.0 |
| srp_Cyrl | 0.0 | 0.0 |
| ssw_Latn | 6.5 | 0.0 |
| sun_Latn | 10.5 | 0.0 |
| swh_Latn | 0.0 | 0.0 |
| szl_Latn | 22.0 | 0.0 |
| tam_Taml | 0.0 | 0.0 |
| taq_Latn | 17.5 | 0.0 |
| taq_Tfng | 10.5 | 0.0 |
| tat_Cyrl | 0.0 | 0.0 |
| tel_Telu | 11.5 | 0.0 |
| tgk_Cyrl | 0.0 | 0.0 |
| tha_Thai | 3.5 | 0.0 |
| tig_Ethi | 0.0 | 0.0 |
| tir_Ethi | 0.0 | 0.0 |
| tpi_Latn | 2.0 | 0.0 |
| tsn_Latn | 2.5 | 0.0 |
| tso_Latn | 17.5 | 0.0 |
| tso_Latn_MZ | 19.5 | 0.0 |
| tuk_Latn | 12.5 | 0.0 |
| tum_Latn | 7.5 | 0.0 |
| twi_Latn_akua1239 | 5.0 | 0.0 |
| twi_Latn_asan1239 | 3.5 | 0.0 |
| tyv_Cyrl | 0.0 | 0.0 |
| uig_Arab | 0.0 | 0.0 |
| ukr_Cyrl | 0.0 | 0.0 |
| umb_Latn | 12.0 | 0.0 |
| urd_Arab | 0.0 | 0.0 |
| uzn_Latn | 7.5 | 0.0 |
| vec_Latn | 0.5 | 0.0 |
| vie_Latn | 2.0 | 0.0 |
| vmw_Latn | 6.0 | 0.0 |
| war_Latn | 5.0 | 0.0 |
| wol_Latn | 5.0 | 0.0 |
| xho_Latn | 5.5 | 0.0 |
| ydd_Hebr | 1.0 | 0.0 |
| yor_Latn | 3.0 | 0.0 |
| yue_Hant | 4.5 | 0.0 |
| zgh_Tfng | 3.5 | 0.0 |
| zsm_Latn | 0.0 | 0.0 |
| zul_Latn | 4.0 | 0.0 |

</details>

### FLORES+, our 34 languages

The same 1,012 sentences translated into every language (both scripts for Chinese)

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 5,060 | 100.0 | 100.0 | – | – | – | – |
| best label | 5,060 | 100.0 | 100.0 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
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
| fixed rule | 2,477 | 2 | 7.5 |
| best label | 2,477 | 2 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| BiH | 7.3 | 0.0 |
| SRB | 7.6 | 0.0 |

</details>

### Nordic DSL

Lower-case Wikipedia sentences in Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese (CC BY-SA 3.0)

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 2,444 | 1 | 10.3 |
| best label | 2,444 | 1 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| fo | 10.3 | 0.0 |

</details>

### CommonLID

Lines of web pages, at most 500 per language; lines in several languages are left out. Evaluation only

Read on its 5 languages among ours: en, fr, de, ru, ar.

| Decision | Texts | Macro-F1 | One language | Mix of 2 | Mix of 3 | Mix of 4 | Mix of 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed rule | 3,880 | 98.0 | 98.6 | – | – | – | – |
| best label | 3,880 | 98.0 | 98.6 | – | – | – | – |

<details><summary>By language</summary>

| Language | F1, fixed rule | False alarms, fixed rule | F1, best label | False alarms, best label |
| --- | ---: | ---: | ---: | ---: |
| English (en) | 95.9 | 0.888 | 96.0 | 0.888 |
| French (fr) | 97.6 | 0.355 | 97.5 | 0.385 |
| German (de) | 97.4 | 0.266 | 97.3 | 0.296 |
| Russian (ru) | 99.5 | 0.059 | 99.5 | 0.059 |
| Arabic (ar) | 99.7 | 0.000 | 99.7 | 0.000 |

</details>

| Decision | Texts | Languages | None named |
| --- | ---: | ---: | ---: |
| fixed rule | 25,407 | 79 | 7.6 |
| best label | 25,407 | 79 | 0.0 |

<details><summary>Each language, worst first</summary>

| Language | None named, fixed rule | None named, best label |
| --- | ---: | ---: |
| ace | 0.0 | 0.0 |
| acf | 1.4 | 0.0 |
| afr | 2.3 | 0.0 |
| amh | 0.8 | 0.0 |
| arg | 1.6 | 0.0 |
| asm | 2.8 | 0.0 |
| aze | 6.9 | 0.0 |
| azj | 16.8 | 0.0 |
| bak | 0.0 | 0.0 |
| bcl | 6.3 | 0.0 |
| ben | 4.6 | 0.0 |
| bik | 5.8 | 0.0 |
| bre | 2.0 | 0.0 |
| crh | 14.1 | 0.0 |
| ext | 0.0 | 0.0 |
| fas | 0.0 | 0.0 |
| fil | 3.5 | 0.0 |
| fro | 0.0 | 0.0 |
| fry | 5.0 | 0.0 |
| fuv | 36.1 | 0.0 |
| gaz | 0.0 | 0.0 |
| gcf | 4.2 | 0.0 |
| gcr | 0.0 | 0.0 |
| gla | 7.6 | 0.0 |
| gom | 9.2 | 0.0 |
| grc | 0.0 | 0.0 |
| gug | 4.6 | 0.0 |
| guj | 30.4 | 0.0 |
| guw | 0.0 | 0.0 |
| hau | 9.2 | 0.0 |
| hbo | 0.2 | 0.0 |
| heb | 0.4 | 0.0 |
| hin | 4.6 | 0.0 |
| ibo | 19.1 | 0.0 |
| ind | 2.0 | 0.0 |
| jav | 6.2 | 0.0 |
| kab | 14.7 | 0.0 |
| kan | 4.8 | 0.0 |
| kik | 27.4 | 0.0 |
| lat | 16.3 | 0.0 |
| lij | 1.4 | 0.0 |
| lin | 0.0 | 0.0 |
| ltg | 21.1 | 0.0 |
| lug | 20.8 | 0.0 |
| mal | 5.8 | 0.0 |
| mar | 17.6 | 0.0 |
| mlg | 17.2 | 0.0 |
| msa | 2.8 | 0.0 |
| nso | 8.1 | 0.0 |
| nyn | 40.0 | 0.0 |
| oci | 1.8 | 0.0 |
| orm | 13.4 | 0.0 |
| ory | 9.4 | 0.0 |
| pan | 17.0 | 0.0 |
| pcm | 0.0 | 0.0 |
| rcf | 0.2 | 0.0 |
| san | 0.6 | 0.0 |
| sna | 19.6 | 0.0 |
| sot | 4.6 | 0.0 |
| swa | 5.2 | 0.0 |
| swh | 2.8 | 0.0 |
| tam | 6.2 | 0.0 |
| tat | 0.0 | 0.0 |
| tel | 12.8 | 0.0 |
| tgl | 1.4 | 0.0 |
| tha | 7.2 | 0.0 |
| tuk | 9.1 | 0.0 |
| ukr | 0.0 | 0.0 |
| urd | 0.0 | 0.0 |
| uzb | 21.4 | 0.0 |
| uzs | 0.0 | 0.0 |
| vec | 3.2 | 0.0 |
| vie | 4.6 | 0.0 |
| wuu | 7.0 | 0.0 |
| xho | 5.6 | 0.0 |
| yor | 10.0 | 0.0 |
| yue | 8.1 | 0.0 |
| zsm | 2.4 | 0.0 |
| zul | 25.0 | 0.0 |

</details>
