> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../../README.md).

# Test evaluation — route A2 (epoch 3)

**Accepted: no**

| Criterion | Value | Target |
|---|---:|---|
| Minimum detection rate (≥ 50 chars) | 0.8383 | ≥ 0.99 each |
| Maximum false positive rate | 0.0013 | ≤ 0.001 each |
| Single-language exact match | 0.9620 | ≥ 0.98 |
| Macro-F1 | 0.9165 | — |
| Calibration error | 0.0022 | reported |
| 2-language mixes: languages detected | 0.8760 | ≥ 0.95 |
| 3-language mixes: languages detected | 0.7726 | ≥ 0.90 |
| 4-language mixes: languages detected | 0.6656 | ≥ 0.90 |
| 5-language mixes: languages detected | 0.5613 | ≥ 0.90 |
| First 20 characters: exact match | 0.6322 | reported |
| First 50 characters: exact match | 0.8638 | reported |

## Failed blocking criteria

- detection_rate[cs]: 0.9751 (target >= 0.99)
- detection_rate[da]: 0.9596 (target >= 0.99)
- detection_rate[en]: 0.9788 (target >= 0.99)
- false_positive_rate[fr]: 0.0012 (target <= 0.001)
- false_positive_rate[ga]: 0.0011 (target <= 0.001)
- false_positive_rate[it]: 0.001 (target <= 0.001)
- false_positive_rate[mt]: 0.001 (target <= 0.001)
- detection_rate[sk]: 0.9834 (target >= 0.99)
- false_positive_rate[sk]: 0.001 (target <= 0.001)
- false_positive_rate[es]: 0.0011 (target <= 0.001)
- false_positive_rate[sv]: 0.001 (target <= 0.001)
- detection_rate[nb]: 0.8383 (target >= 0.99)
- false_positive_rate[nb]: 0.0012 (target <= 0.001)
- detection_rate[nn]: 0.9339 (target >= 0.99)
- false_positive_rate[nn]: 0.0011 (target <= 0.001)
- false_positive_rate[ru]: 0.0011 (target <= 0.001)
- false_positive_rate[ja]: 0.0013 (target <= 0.001)
- false_positive_rate[ko]: 0.0012 (target <= 0.001)
- false_positive_rate[tr]: 0.001 (target <= 0.001)
- false_positive_rate[ca]: 0.0012 (target <= 0.001)
- false_positive_rate[is]: 0.0011 (target <= 0.001)
- single_language_exact_match: 0.962 (target >= 0.98)
- mix2_language_recall: 0.876 (target >= 0.95)
- mix2_exact_set: 0.7359 (target >= 0.85)
- mix3_language_recall: 0.7726 (target >= 0.9)
- mix4_language_recall: 0.6656 (target >= 0.9)
- mix5_language_recall: 0.5613 (target >= 0.9)
- nb_nn_pair_accuracy: 0.8614 (target >= 0.9)

## Close-language pairs

| Pair | Pair accuracy |
|---|---:|
| nb/nn | 0.8614 |
| cs/sk | 0.9545 |
| da/nb | 0.8720 |
| da/sv | 0.9565 |
| nb/sv | 0.9022 |
| es/ca | 0.9788 |
| es/pt | 0.9783 |
| ca/pt | 0.9853 |
| ru/bg | 0.9799 |
| hr/sl | 0.9730 |
| zh/ja | 0.9659 |

## By source

| Source | Rows | Exact match |
|---|---:|---:|
| bsc_legal | 365 | 0.9973 |
| common_voice_v22 | 14633 | 0.9516 |
| dgt-tm-2021 | 11696 | 0.9313 |
| fineweb2 | 16580 | 0.9842 |
| gaois_irish_legislation | 445 | 0.9775 |
| greynir_copper | 330 | 1.0000 |
| greynir_silver | 345 | 0.9942 |
| igc | 393 | 1.0000 |
| korean_wikipedia_20231101 | 588 | 0.9677 |
| leipzig_news | 18486 | 0.9719 |
| leipzig_wikipedia | 17926 | 0.9574 |
| maalfrid2026 | 1472 | 0.8872 |
| macocu_mt_2 | 497 | 0.9859 |
| macocu_sl_2 | 452 | 0.9889 |
| parlamint_is | 374 | 0.9840 |
| parlamint_sl | 423 | 0.9905 |
| parlamint_tr | 480 | 0.9771 |
| tatoeba-cc0 | 1642 | 0.9677 |
| temu_cc0 | 836 | 0.9725 |
| un_arabic_english_filtered | 508 | 0.9961 |
