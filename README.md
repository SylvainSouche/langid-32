# Benchmark results

Written by `.github/workflows/benchmark.yml`; do not edit. Models and tests are listed in `config/benchmark/` on the code branch.

Each model is judged on its own languages, so compare models with the same number of languages. **top1** is the single best label; **tuned** uses thresholds allowing at most 0.1% false positives per language; **own** are the model's own thresholds. *Rejected* is the share of texts in other languages where the model names none of its own. Values are percentages.

## corpus-r4

Our test split (round 4): single sentences and mixes of 2 to 5 languages

| Model | Languages | Decision | Macro-F1 | Single exact | 2-mix exact | 5-mix exact | Rejected |
|---|---:|---|---:|---:|---:|---:|---:|
| papluca-xlmr | 15 | top1 | 93.64 | 98.95 | 0.00 | 0.00 | – |
| papluca-xlmr | 15 | tuned | 94.23 | 98.89 | 10.08 | 0.00 | – |
| qanastek-51 | 24 | top1 | 88.30 | 99.24 | 0.00 | 0.00 | – |
| qanastek-51 | 24 | tuned | 89.02 | 99.19 | 6.60 | 0.00 | – |
| polyglot-multilabel | 33 | top1 | 80.94 | 98.44 | 0.00 | 0.00 | – |
| polyglot-multilabel | 33 | tuned | 98.11 | 97.85 | 93.53 | 77.35 | – |
| polyglot-tokens | 33 | top1 | 80.89 | 98.58 | 0.00 | 0.00 | – |
| polyglot-tokens | 33 | tuned | 96.99 | 98.42 | 90.40 | 47.87 | – |
| dinalzein-xlmr | 15 | top1 | 93.46 | 98.79 | 0.00 | 0.00 | – |
| dinalzein-xlmr | 15 | tuned | 93.79 | 98.95 | 2.04 | 0.00 | – |
| joshi-xlmr | 5 | top1 | 98.48 | 99.69 | 0.00 | – | – |
| joshi-xlmr | 5 | tuned | 98.44 | 99.55 | 4.30 | – | – |

## flores-out

FLORES+ devtest, languages outside ours: does the model still name one of its languages?

| Model | Languages | Decision | Macro-F1 | Single exact | 2-mix exact | 5-mix exact | Rejected |
|---|---:|---|---:|---:|---:|---:|---:|
| papluca-xlmr | 15 | top1 | – | – | – | – | 64.41 |
| papluca-xlmr | 15 | tuned | – | – | – | – | 53.18 |
| qanastek-51 | 24 | top1 | – | – | – | – | 77.76 |
| qanastek-51 | 24 | tuned | – | – | – | – | 75.41 |
| polyglot-multilabel | 33 | top1 | – | – | – | – | 91.39 |
| polyglot-multilabel | 33 | tuned | – | – | – | – | 86.83 |
| polyglot-tokens | 33 | top1 | – | – | – | – | 91.83 |
| polyglot-tokens | 33 | tuned | – | – | – | – | 89.88 |
| dinalzein-xlmr | 15 | top1 | – | – | – | – | 63.69 |
| dinalzein-xlmr | 15 | tuned | – | – | – | – | 62.50 |
| joshi-xlmr | 5 | top1 | – | – | – | – | 0.00 |
| joshi-xlmr | 5 | tuned | – | – | – | – | 14.04 |
