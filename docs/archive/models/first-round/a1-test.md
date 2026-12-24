> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../../README.md).

# Test evaluation — route A1 (epoch 4)

**Accepted: no**

| Criterion | Value | Target |
|---|---:|---|
| Minimum detection rate (≥ 50 chars) | 0.8216 | ≥ 0.99 each |
| Maximum false positive rate | 0.0017 | ≤ 0.001 each |
| Single-language exact match | 0.9509 | ≥ 0.98 |
| Macro-F1 | 0.9405 | — |
| Calibration error | 0.0019 | reported |
| 2-language mixes: languages detected | 0.8935 | ≥ 0.95 |
| 3-language mixes: languages detected | 0.8605 | ≥ 0.90 |
| 4-language mixes: languages detected | 0.8227 | ≥ 0.90 |
| 5-language mixes: languages detected | 0.7839 | ≥ 0.90 |
| First 20 characters: exact match | 0.6322 | reported |
| First 50 characters: exact match | 0.8751 | reported |

## Failed blocking criteria

- detection_rate[cs]: 0.9742 (target >= 0.99)
- false_positive_rate[cs]: 0.0011 (target <= 0.001)
- detection_rate[da]: 0.9439 (target >= 0.99)
- false_positive_rate[da]: 0.0015 (target <= 0.001)
- false_positive_rate[nl]: 0.0011 (target <= 0.001)
- detection_rate[en]: 0.9447 (target >= 0.99)
- false_positive_rate[en]: 0.0016 (target <= 0.001)
- false_positive_rate[fr]: 0.0012 (target <= 0.001)
- false_positive_rate[de]: 0.001 (target <= 0.001)
- false_positive_rate[ga]: 0.001 (target <= 0.001)
- false_positive_rate[it]: 0.001 (target <= 0.001)
- false_positive_rate[lv]: 0.0012 (target <= 0.001)
- false_positive_rate[lt]: 0.0012 (target <= 0.001)
- false_positive_rate[ro]: 0.0012 (target <= 0.001)
- detection_rate[sk]: 0.973 (target >= 0.99)
- false_positive_rate[es]: 0.0011 (target <= 0.001)
- detection_rate[nb]: 0.8216 (target >= 0.99)
- false_positive_rate[nb]: 0.0017 (target <= 0.001)
- detection_rate[nn]: 0.9215 (target >= 0.99)
- false_positive_rate[nn]: 0.0013 (target <= 0.001)
- false_positive_rate[ru]: 0.001 (target <= 0.001)
- false_positive_rate[ja]: 0.0012 (target <= 0.001)
- false_positive_rate[is]: 0.0012 (target <= 0.001)
- single_language_exact_match: 0.9509 (target >= 0.98)
- mix2_language_recall: 0.8935 (target >= 0.95)
- mix2_exact_set: 0.7688 (target >= 0.85)
- mix3_language_recall: 0.8605 (target >= 0.9)
- mix4_language_recall: 0.8227 (target >= 0.9)
- mix5_language_recall: 0.7839 (target >= 0.9)
- nb_nn_pair_accuracy: 0.8183 (target >= 0.9)

## Close-language pairs

| Pair | Pair accuracy |
|---|---:|
| nb/nn | 0.8183 |
| cs/sk | 0.9289 |
| da/nb | 0.8210 |
| da/sv | 0.9270 |
| nb/sv | 0.8765 |
| es/ca | 0.9746 |
| es/pt | 0.9589 |
| ca/pt | 0.9726 |
| ru/bg | 0.9789 |
| hr/sl | 0.9623 |
| zh/ja | 0.9648 |

## By source

| Source | Rows | Exact match |
|---|---:|---:|
| bsc_legal | 365 | 0.9890 |
| common_voice_v22 | 14633 | 0.9477 |
| dgt-tm-2021 | 11696 | 0.9211 |
| fineweb2 | 16580 | 0.9564 |
| gaois_irish_legislation | 445 | 0.9753 |
| greynir_copper | 330 | 1.0000 |
| greynir_silver | 345 | 0.9855 |
| igc | 393 | 0.9796 |
| korean_wikipedia_20231101 | 588 | 0.9779 |
| leipzig_news | 18486 | 0.9663 |
| leipzig_wikipedia | 17926 | 0.9505 |
| maalfrid2026 | 1472 | 0.8594 |
| macocu_mt_2 | 497 | 0.9819 |
| macocu_sl_2 | 452 | 0.9823 |
| parlamint_is | 374 | 0.9866 |
| parlamint_sl | 423 | 0.9811 |
| parlamint_tr | 480 | 0.9771 |
| tatoeba-cc0 | 1642 | 0.9257 |
| temu_cc0 | 836 | 0.9916 |
| un_arabic_english_filtered | 508 | 0.9980 |
