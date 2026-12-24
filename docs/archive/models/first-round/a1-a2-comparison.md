> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../../README.md).

# Model comparison

## Training

| | A1 | A2 |
|---|---:|---:|
| Parameters | 2,228,258 | 1,049,698 |
| Epochs run / best | 7 / 4 | 6 / 3 |
| Minutes per epoch | 20 | 14 |
| Stopped because | no validation macro-F1 gain >= 0.001 for 3 epochs | no validation macro-F1 gain >= 0.001 for 3 epochs |
| Validation macro-F1 | 0.9412 | 0.9164 |

## Frozen test split

| | A1 | A2 |
|---|---:|---:|
| Accepted | no | no |
| Blocking criteria failed | 30 | 28 |
| Macro-F1 | 0.9405 | 0.9165 |
| Single-language exact match | 95.09% | 96.20% |
| Worst detection rate (≥ 50 chars) | 82.16% | 83.83% |
| Worst false positive rate | 0.169% | 0.127% |
| First 20 characters: exact match | 63.2% | 63.2% |
| First 50 characters: exact match | 87.5% | 86.4% |
| 2-language mixes: languages detected | 89.3% | 87.6% |
| 3-language mixes: languages detected | 86.0% | 77.3% |
| 4-language mixes: languages detected | 82.3% | 66.6% |
| 5-language mixes: languages detected | 78.4% | 56.1% |
| nb/nn pair accuracy | 81.8% | 86.1% |
| cs/sk pair accuracy | 92.9% | 95.5% |
| da/nb pair accuracy | 82.1% | 87.2% |
| es/ca pair accuracy | 97.5% | 97.9% |
| es/pt pair accuracy | 95.9% | 97.8% |
| hr/sl pair accuracy | 96.2% | 97.3% |
| ru/bg pair accuracy | 97.9% | 98.0% |
| zh/ja pair accuracy | 96.5% | 96.6% |

## Out of corpus — Wikipedia article

| | A1 | A2 |
|---|---|---|
| 34 languages: detected (mean / worst) | 90.2% / 40.0% (nn) | 91.9% / 53.3% (nn) |
| Out of scope: rejected (mean / worst) | 34.9% / 0.0% (fa) | 31.7% / 0.0% (fa) |

## Out of corpus — FLORES+ devtest

| | A1 | A2 |
|---|---|---|
| 34 languages: detected (mean / worst) | 98.5% / 81.3% (nb) | 98.7% / 78.4% (nb) |
| Out of scope: rejected (mean / worst) | 20.6% / 0.0% (fa) | 24.6% / 0.0% (fa) |
