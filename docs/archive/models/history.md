> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# History of the training runs, round 1 to round 7

Every model trained from 2026-12-06 to 2026-12-11: what changed in each round, why, and what it gave.
For the architectures see [routes](routes.md), for the targets [objectives](objectives-2026-12.md), and for
the size and speed plan [evolution](evolution.md).

## How to read the numbers

- **Test split.** The single-language test rows have been frozen since round 2: 88,254 rows,
  2,211 of them Croatian. Only the out-of-scope ("other") and mixed rows changed:
  - round 4 test set: 187,785 rows;
  - round 6 and 7 test set: 193,715 rows (Bosnian and Serbian added).

  Per-language rates, pair accuracies and exact match are therefore comparable from round 2 on.
  Macro-F1 also counts the "other" rows, so it is comparable only on the same test set:
  - from round 4 on, every model is scored on the **round-4 test set** ("r4 data" below);
  - rounds 1–3 are scored on their own test set.
- **Round 1 had no "other" output.** Its rates are not comparable with later rounds.
- **hr from round 6 on.** "hr" means standard Croatian. Bosnian and Serbian (Latin) are out of scope.
- **Scoring rule.** All our models use thresholds tuned to 0.1% false positives on validation.
  From round 7 on, the hr/bs/sr cluster also uses the hr lean rule: 5% of Bosnian/Serbian may be
  called hr. The rule is chosen on validation and is the same for every model.
- **Sizes.**
  - FP32 size = parameters × 4 bytes.
  - int8 size = int8 weights plus FP16 scales, measured with `training/quantize_checkpoint.py`.
- **Where models were trained.**
  - Mac (Apple M3, MPS): A1 and A2.
  - pampam (RTX, CUDA, bf16 from round 4): the B routes.

## The routes

| Route | What it is | Parameters (first → latest) |
|---|---|---|
| A1 | Hashed character n-grams (2–5, BLAKE2b) → one linear layer | 2.23 M → 2.42 M (65,536 buckets); 9.7 M at 262,144 buckets |
| A2 | Hashed n-grams → averaged embeddings (fastText-like) → linear head; from round 7, optional ReLU hidden layer | 1.05 M → 2.10 M (65,536 × 32) → 8.4 M (four-times-larger runs) |
| B | Byte Transformer, 4 × 128, first 512 bytes | 0.76 M |
| B1 | B plus a hashed word table (65,536 × 16) | 1.81 M |
| B2 | Wider and deeper byte Transformer, 6 × 192 | 2.38 M |

## Overview: best model of each route per round

Test macro-F1; rounds 1–3 on their own test set, from round 4 on the round-4 test set.

| Round | Date | A1 | A2 | B route | Main change |
|---|---|---|---|---|---|
| 1 | 12-06 | 94.05 | 91.65 | 93.86 (B, stopped at 10 of 30 epochs) | First models, 34 languages, no "other" |
| 2 | 12-07 | 91.58 | 87.46 | 95.29 (B) | "other" output, out-of-scope set, nb/nn data check |
| 3 | 12-08 | 91.54 | 85.08 | 96.11 (B) | Extra rows for weak languages, much wider out-of-scope set, short excerpts |
| 4 | 12-08/09 | 92.27 | 84.19 | **97.56 (B2)** | Per-source length balance; B1 and B2 routes |
| 5 | 12-08/09 | – | 89.07 | – | A2 diagnosis: how "other" is represented, stopping rule, size |
| 6 | 12-09/10 | 92.23 | 89.47 | 97.30 (B2) | Bosnian and Serbian (Latin) out of scope, 45,000 rows each |
| 7 | 12-10/11 | **93.35** (averaged) | **96.07** (256k buckets, hidden layer) | **97.56** (B2 averaged) | Clusters with hr lean rule, weight averaging, hidden layer, int8, four-times-larger models |

## Round 1 (2026-12-06): first models

- **Data:** release of 2026-12-06, 34 languages. No out-of-scope set, no augmentation.
- **Models:** A1 (65,536 × 34 linear), A2 (32,768 × 32 embeddings), B (4 × 128 Transformer).
  B was stopped by hand after epoch 10 of 30 to free the machine.

| Run | Epochs (best) | Validation F1 | Test F1 | Exact | Worst language detected | nb/nn | da/nb | hr/sl | First 20 characters |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 7 (4) | 94.12 | 94.05 | 95.1 | 82.2 (nb) | 81.8 | 82.1 | 96.2 | 63.2 |
| A2 | 6 (3) | 91.64 | 91.65 | 96.2 | 83.8 (nb) | 86.1 | 87.2 | 97.3 | 63.2 |
| B | 10 (10) | 94.04 | 93.86 | 95.3 | 59.1 (nb) | 65.6 | 68.9 | 94.1 | 72.0 |

**What it showed:**
- Mixed text was already far better than every tool: 2-language mixes +23 points on languages detected.
- Short text, nb/nn/da and out-of-scope rejection were weak.
- FLORES+ showed the price of having no "other" output: Bosnian was 97–100% called hr,
  Macedonian 97–100% called bg, Faroese 100% called is.

## Round 2 (2026-12-07): "other" output and cleaner nb/nn

- **Data:** release of 2026-12-07.
  - Three-detector Bokmål/Nynorsk agreement check (2,430 sentences removed).
  - Out-of-scope set of 96 languages (41 close neighbours, 55 distant); 21 kept out of training
    to test generalisation.
  - Name and diacritic augmentation; 35 outputs, with "other".
  - hr page filters: news outlets only, no forums or comments.
- **Freeze:** the single-language test rows are frozen from this round on.
- **Other:** an earlier round-2 attempt (`runs/r2-old`) on older data was discarded.

| Run | Epochs (best) | Validation F1 | Test F1 | Exact | hr | nb/nn | da/nb | hr/sl | cs/sk | First 20 characters |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 13 (10) | 93.33 | 91.58 | 94.8 | 88.8 | 85.1 | 84.7 | 90.5 | 93.2 | 56.0 |
| A2 | 8 (5) | 89.28 | 87.46 | 96.1 | 88.5 | 88.6 | 88.8 | 92.0 | 95.6 | 62.3 |
| B | 20 (17) | 96.93 | 95.29 | 97.1 | 69.5 | 90.7 | 91.1 | 82.9 | 97.5 | 75.0 |

**What it showed:**
- B, trained to the end for the first time, became the best route. It passed 90 on nb/nn and da/nb.
- FLORES+: Bosnian called hr fell to 71% (A1) and 56% (B). Macedonian called bg fell to 10% and 2%.
- hr became the weakest language for B: 69.5% detected. In training, Croatian FineWeb-2
  paragraphs were always long and Croatian news short, so text length became a shortcut for
  the source (fixed in round 4).

## Round 3 (2026-12-08): more rows for weak languages, wider out-of-scope set

- **Data:**
  - A third selection pool adds training-only rows for nb, nn, da, sv, hr, sl, zh and bg.
  - Out-of-scope set:
    - Bosnian and Serbian (Latin) 15,000 rows each, Serbian Cyrillic and Macedonian 10,000;
    - Finnic, Sorbian/Kashubian, Turkic and Faroese neighbours 8,000;
    - 31 more neighbours and 115 more distant languages;
    - Cantonese kept only with written-Cantonese characters.
- **Training:**
  - A routes: short excerpts of 10–60 characters, a quarter of the sentences, fresh each epoch.
  - Out-of-scope rows capped at 160,000 per epoch.
- **Targets:** per-language acceptance targets, capped at the best existing tool (decided 2026-12-08).

| Run | Epochs (best) | Validation F1 | Test F1 | Exact | hr | nb/nn | da/nb | hr/sl | hr vs bs+sr ranking (AUC) | First 20 characters |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 9 (6) | 92.83 | 91.54 | 94.8 | 91.8 | 87.5 | 87.4 | 92.3 | 0.947 | 56.7 |
| A2 | 13 (10) | 86.14 | 85.08 | 96.2 | 79.9 | 91.2 | 92.0 | 88.6 | 0.930 | 69.7 |
| B | 20 (17) | 96.99 | 96.11 | 97.5 | 71.1 | 94.4 | 93.8 | 83.8 | 0.937 | 75.5 |

**What it showed:**
- nb/nn and da/nb improved on every route.
- A2's macro-F1 fell 2.4 points: the wider "other" class cost it more than it gained.

## Round 4 (2026-12-08/09): length balance, B1 and B2

- **Data:** each epoch, any (language, source) group short of short rows gets long rows replaced
  by excerpts, so length stops predicting the source. Ten former held-out neighbours move into
  training; only distant languages stay held out.
- **New routes on pampam (bf16):** B1 (byte Transformer plus word table) and B2 (6 × 192).
- **Measurement:** rank AUC of hr against bs+sr (hr vs Bosnian/Serbian), so the separation can
  be compared without a threshold.

| Run | Parameters | Epochs (best) | Validation F1 | Test F1 | Exact | hr | nb/nn | da/nb | hr/sl | cs/sk | AUC | First 20 characters | Texts/s* |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 2.29 M | 9 (6) | 92.62 | 92.27 | 94.8 | 91.7 | 87.8 | 87.6 | 92.8 | 94.0 | 0.947 | 55.8 | 2,551 |
| A2 | 1.05 M | 7 (4) | 84.36 | 84.19 | 95.8 | 76.6 | 90.8 | 91.7 | 87.1 | 94.4 | 0.918 | 68.8 | 3,840 |
| B | 0.77 M | 21 (18) | 97.03 | 96.83 | 97.5 | 68.8 | 95.2 | 94.7 | 82.7 | 97.3 | 0.939 | 79.1 | 1,583 |
| B1 | 1.81 M | 22 (19) | 96.14 | 96.01 | 97.2 | 71.0 | 93.0 | 92.0 | 84.1 | 97.2 | 0.934 | 78.0 | 1,565 |
| **B2** | 2.38 M | 21 (18) | **97.80** | **97.56** | **98.2** | 80.3 | **97.0** | **96.8** | 88.6 | **97.8** | **0.961** | **81.9** | 617 |

\* Texts per second while scoring the test split, not the single-core benchmark.

**What it showed:**
- B2 became the best model and the first above 98% exact match.
- The word table (B1) did not help.
- A2 kept falling (84.2), and that triggered round 5.
- Zaporižja paired Wikipedia test (hr and bs versions of the same articles, scored later in round 5):
  - A1: 70.5% of hr sentences called hr, 59.4% of bs sentences called hr;
  - B2: 53.2 / 35.8.

## Round 5 (2026-12-08/09): A2 diagnosis (Mac, round-4 data)

Six A2 runs, each changing one thing. All stop on validation loss (no 0.2% fall for 3 or 5 epochs).

| Run | What changes | Parameters | Epochs (best) | Validation F1 | Test F1 | Exact | hr | nb/nn | hr/sl | AUC | Zaporižja hr / bs→hr |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a2-single | "other" as one output (as before) | 1.05 M | 8 (5) | 84.89 | 84.68 | 96.0 | 76.4 | 91.7 | 87.0 | 0.921 | 60.9 / 48.8 |
| a2-none | no "other" output: rejected when nothing passes its threshold | 1.05 M | 8 (5) | 85.42 | 85.22 | 96.2 | 77.2 | 91.6 | 87.4 | 0.922 | 61.4 / 49.7 |
| a2-groups | "other" split into neighbour groups | 1.05 M | 8 (5) | 83.10 | 82.82 | 95.4 | 71.0 | 90.4 | 84.3 | 0.906 | 56.9 / 46.1 |
| a2-none-p5 | none, stop patience 5 | 1.05 M | 15 (10) | 86.03 | 85.84 | 96.1 | 72.6 | 92.0 | 85.4 | 0.926 | 58.9 / 45.2 |
| a2-none-d64 | none, p5, 32k × **64** dimensions | 2.10 M | 15 (10) | 87.13 | 86.89 | 96.4 | 77.9 | 92.6 | 87.9 | 0.934 | 63.4 / 49.6 |
| **a2-none-b64k** | none, p5, **65,536** buckets × 32 | 2.10 M | 15 (10) | **89.36** | **89.07** | **96.9** | 78.4 | **93.6** | 88.3 | **0.944** | 64.7 / 49.5 |

For reference, the tools on Zaporižja (top label):
- GlotLID: 76.9% of hr sentences called hrv; 30.3% of bs sentences called hrv.
- OpenLID-v3: 62.1 / 21.5.

**What it showed:**
- Dropping the "other" output and doubling the buckets gave A2 +4.4 points.
- At the same doubled size, more buckets beat wider embeddings, because there are fewer hash
  collisions.
- These settings became A2's base from here on.

## Round 6 (2026-12-09/10): Bosnian and Serbian out of scope, in force

- **Data (decided by the user):** "hr" means standard Croatian; Bosnian and Serbian (Latin) are
  out of scope.
  - 45,000 rows each, from FineWeb-2, Leipzig Wikipedia and Leipzig news/web.
  - Trained every epoch, outside the 160,000 cap (`--other-always`).
  - A first start with 15,000 capped rows was stopped.
- **Set-ups:** A1 repeats round-4 A1; A2 repeats round-5 a2-none-b64k; B2 repeats round-4 B2.
- **Fine-tune checks:** two epochs from round-5 a2-none-b64k.
  - ft-control: round-4 data;
  - ft-45k: the new data;
  - ft-clusters: the new data plus the first cluster outputs (nb|nn, hr|bos|srp).

| Run | Epochs (best) | Validation F1 | Test F1 (r4 data) | Exact | hr | nb/nn | hr/sl | AUC | Zaporižja hr / bs→hr |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 11 (8) | 92.46 | 92.23 | 94.3 | 75.6 | 88.5 | 84.4 | 0.967 | 44.4 / 20.1 |
| A2 (none, 64k buckets) | 27 (22) | 89.66 | 89.47 | 96.5 | 69.5 | 93.6 | 84.0 | 0.970 | 46.5 / 18.2 |
| B2 | 22 (19) | 97.62 | 97.30 | 97.6 | 61.0 | 97.0 | 79.7 | **0.972** | 32.1 / **9.4** |
| ft-control (A2) | 2 | 89.40 | 89.13 | 96.9 | 82.3 | 93.6 | 89.9 | 0.945 | 69.1 / 53.4 |
| ft-45k (A2) | 2 | 89.00 | 88.89 | 96.3 | 61.2 | 93.5 | 80.1 | 0.964 | 40.5 / 16.3 |
| ft-clusters (A2) | 2 | 89.53 | 89.45 | 96.2 | 49.9 | **97.8** | 74.7 | 0.945 | 30.8 / 11.9 (cluster 97.0) |

**What it showed:**
- Bosnian called hr fell 3–4 times (B2 FLORES+: 56% → 12%), and hr vs bs+sr separation
  improved on every route (AUC up 0.02–0.05).
- But each model now missed much more Croatian (FLORES+ hr for B2: 71% → 32%). Under a 0.1%
  false-positive threshold, the models chose silence on Croatian.
- The cluster output knew it was hr/bs/sr 97% of the time, even when it would not say which.
- This led to round 7's cluster scoring.

## Round 7 (2026-12-10/11): clusters, averaging, hidden layer, int8, larger models

### 7a. Clusters and the hr lean rule

- **Cluster outputs:** nb|nn and hr|bos_Latn|srp_Latn get one presence output each. The member
  outputs act as leans: within a present cluster, the member with the higher score is named.
- **hr lean rule:** hr is named when its lean passes a cut-off that lets at most 5% of
  Bosnian/Serbian validation rows through (`--lean-allowance 0.05`, "lean5").
- **Data:** the round-6 data, unchanged.

| Run | Epochs (best) | Validation F1 | Test F1 (r4 data) | Exact | hr | nb/nn | da/nb | hr/sl | AUC | Zaporižja hr / bs→hr (cluster) |
|---|---|---|---|---|---|---|---|---|---|---|
| A1, threshold only | 11 (8) | 93.29 | 92.98 | 94.7 | 74.4 | 94.8 | 90.7 | 84.4 | 0.980 | 46.3 / 13.2 (95.1) |
| A1 lean5 | " | " | 93.10 | 95.0 | 87.5 | 94.8 | 90.7 | 90.9 | 0.974 | 67.0 / 29.3 |
| A2 (64k buckets), threshold only | 27 (22) | 90.10 | 89.91 | 96.3 | 51.1 | 97.6 | 94.3 | 75.8 | 0.977 | 32.5 / 7.4 (97.0) |
| A2 (64k buckets) lean5 | " | " | 90.46 | 97.2 | 86.1 | 97.6 | 94.3 | 91.4 | 0.977 | 69.0 / 32.3 |
| B2 lean5 (pampam) | 19 (16) | 97.52 | 97.50 | 98.1 | 78.7 | 96.5 | 96.4 | 88.4 | 0.963 | 53.0 / 27.6 (97.2) |

### 7b. Weight averaging (the "shake" at plateaus)

Two ways to average weights:
- **After training:** average the last epochs' checkpoints; the window and thresholds are chosen
  on validation.
- **During training:** at successive plateaus, alternately average and halve the learning rate
  (`--plateau-action alternate`).

| Run | What | Validation F1 | Test F1 (r4 data) | Exact | hr | nb/nn | da/nb | hr/sl |
|---|---|---|---|---|---|---|---|---|
| A1 lean5 | best epoch | 93.34 | 93.10 | 95.0 | 87.5 | 94.8 | 90.7 | 90.9 |
| **A1 averaged** (epochs 6–11) | after training | **93.63** | **93.35** | **95.7** | **89.2** | **95.6** | **91.6** | **92.1** |
| A1 alternate | during training, 14 epochs (best 7) | 93.54 | 93.21 | 95.7 | 89.0 | 95.3 | 91.3 | 91.9 |
| A2 (64k) averaged | after training | ≈ 90.1 | 90.45 | 97.2 | 86.5 | 97.5 | 94.3 | 91.6 |
| A2 hidden 128 averaged (25–30) | after training | 95.27 (from 95.24) | – | – | – | – | – | – |
| **B2 averaged** (16–19) | after training | **97.60** (from 97.52) | **97.56** | **98.2** | **80.1** | 97.0 | 96.7 | 89.0 |

**What it showed:**
- Averaging helps the models whose last epochs wander (A1 +0.25, B2 +0.06; hr +1.4 to +1.7).
- It does nothing for A2.
- Averaging during training was no better than averaging once after training.

### 7c. A2 hidden layer, int8 and four-times-larger models

- **Hidden layer:** ReLU, 128 units, between the averaged embedding and the head (`--hidden-dimension`).
- **int8:** symmetric, one scale per row (FP16), biases in FP32. Thresholds re-tuned on validation.
- **Four-times-larger runs**, prompted by "if int8 performs as well at a quarter of the size we
  should test four times larger models". Each quadruples one part.
- All runs below: clusters and lean5, 30 epochs at most, patience 5.

| Run | Parameters | FP32 | int8 | Epochs (best) | Validation F1 | Test F1 (r4 data) | Exact | hr | nb/nn | da/nb | hr/sl | cs/sk | AUC | First 20 characters |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A2 64k, linear (7a) | 2.10 M | 8.4 MB | – | 27 (22) | 90.10 | 90.46 | 97.2 | 86.1 | 97.6 | 94.3 | 91.4 | 95.3 | 0.977 | 76.4 |
| A2 64k, hidden 128 | 2.11 M | 8.4 MB | 2.2 MB | 30 (29) | 95.24 | 95.12 | 97.6 | 86.8 | 97.8 | 96.8 | 92.4 | 97.6 | 0.978 | 80.4 |
| **A2 256k buckets, hidden 128** | 8.40 M | 33.6 MB | **8.9 MB** | 30 (28) | **96.19** | **96.07** | **98.1** | **90.0** | **98.3** | **97.2** | **93.9** | 97.5 | **0.981** | **84.5** |
| A2 64k, embedding 128, hidden 128 | 8.41 M | 33.6 MB | 8.5 MB | 30 (28) | 95.88 | 95.66 | 97.8 | 88.7 | 98.0 | 97.0 | 93.2 | 97.6 | 0.979 | 82.2 |
| A1 averaged (7b) | 2.42 M | 9.7 MB | 2.4 MB | – | 93.63 | 93.35 | 95.7 | 89.2 | 95.6 | 91.6 | 92.1 | 94.2 | 0.975 | 62.1 |
| B2 averaged (7b) | 2.38 M | 9.5 MB | 2.4 MB | 19 (16) | 97.60 | 97.56 | 98.2 | 80.1 | 97.0 | 96.7 | 89.0 | 97.0 | 0.966 | 82.7 |

**int8 against FP32, validation F1:**
- A1 averaged: 93.63 → 93.61 (one scale per row) or 93.62 (one scale per bucket).
- A2 hidden 128: 95.24 → 95.25.
- A2 256k: 96.19 → 96.19.
- A2 embedding 128: 95.88 → 95.88.
- B2: 97.60 → 97.60.

Test scores are identical to FP32 within 0.01. The first B2 int8 run scored 0 because of a
quantizer bug (an all-zero padding row gave 0/0); it was fixed and re-run.

**Speed:** both four-times-larger A2 models score about 3,900 texts/s on the CPU, while B2
scores 110–150 texts/s on the same CPU.

### 7d. Out of corpus (round 7)

FLORES+ devtest, share of 1,012 sentences:

| Model | hr detected | bs called hr | fo called is | mk called bg |
|---|---|---|---|---|
| Round 1 A1 / B (no "other") | 98 / 97 | 99 / 97 | 100 / 100 | 100 / 97 |
| Round 4 B2 | 71 | 56 | 8 | 5 |
| Round 6 B2 | 32 | **12** | 7 | 4 |
| Round 7 A1 averaged | **78** | 40 | 15 | 10 |
| Round 7 A2 hidden 128 | 76 | 37 | 9 | 5 |
| Round 7 B2 (best / averaged) | 55 / 56 | 36 / 35 | **5** / 5 | 4 / 4 |

External test sets (set up in round 7; test-only, never trained on). Exact match unless stated otherwise:

| Model | ParlaSent: hr recall / bs+sr speakers called hr | SLIDE | Nordic DSL | CommonLID macro-F1 / other-language lines rejected |
|---|---|---|---|---|
| Round 6 B2 | 28.6 / **0.9%** | 78.9 | 86.9 | 89.8 / 90.3 |
| Round 7 A1 lean5 | 66.0 / 5.9% | – | – | 87.9 / **96.8** |
| Round 7 A2 (64k) lean5 | 57.8 / 3.7% | 81.4 | 86.2 | 89.2 / 93.7 |
| Round 7 A2 hidden 128 | 64.2 / 5.5% | 82.5 | 89.8 | 90.0 / 88.9 |
| Round 7 B2 averaged | 53.9 / 7.1% | 78.7 | 87.1 | 89.8 / 88.1 |
| GlotLID v4 (reference) | 69.4 / 11.1% | **84.3** | **95.3** | **95.1** / 95.4 |
| OpenLID-v3 (reference) | **72.5** / 12.4% | 81.0 | 93.6 | 91.5 / 96.5 |

Long documents remain the weak point. BCMS Twitter user timelines are concatenated tweets of
Serbian and Bosnian users, and our models call 46–97% of those users hr, against 5.9% for
GlotLID. B2 reads only the first 512 bytes.

## What the seven rounds taught

1. **Data first.** The largest single gains came from data:
   - the "other" set and the nb/nn check: nb/nn rose from 82–86 (round 1) to 91–95 (round 4);
   - the length balance: B2 reached 98.2 exact match.
2. **A strict false-positive budget turns ambiguity into silence.** Adding Bosnian/Serbian
   (round 6) made every model drop Croatian. Cluster outputs with a lean rule (round 7) gave
   most of it back without changing the evaluation criteria. hr on the test split went
   61 → 80 for B2 and 76 → 89 for A1.
3. **For hashed n-grams, buckets matter more than width.** At equal size, more buckets beat
   wider embeddings twice (rounds 5 and 7).
4. **A2 needed a non-linearity.** A 128-unit hidden layer adds 0.4% to the size and +4.7 test F1
   (90.46 → 95.12).
5. **int8 is free** for every route tried: same scores at a quarter of the size. This makes the
   larger A2 (8.9 MB at int8) a fair candidate.
6. **Averaging the last epochs helps the models whose last epochs wander (A1, B2) and does
   nothing for A2.** Averaging during training (alternate) added nothing over a single average
   after training.
7. **Route ranking now:**
   - **B2:** the best on our own test split (97.56).
   - **A2, 256k buckets, hidden 128:** 1.5 points behind B2 on macro-F1, but better on hr and on
     every close pair, and about 30 times faster.
   - **A2, 64k buckets, hidden 128:** best on the external sets, at 2.2 MB in int8.

## Running or queued (2026-12-11)

- **A1, 262,144 buckets (Mac GPU):** training; validation 0.9431 after 3 epochs.
- **A2, 64k buckets, hidden 512 (Mac GPU):** queued after the A1 run.
- **Full out-of-corpus evaluation of the two four-times-larger A2 models (Mac CPU):**
  Zaporižja, FLORES+, the external sets and CommonLID.

## Where the files are

- Runs: `runs/<round>/<run>/`, holding `training-report.json`, `test-report*.json` (`-r4data`
  for the round-4 test set) and `best.pt`.
- Paired Wikipedia: `runs/r5/wiki-pairs/`, `runs/r6/wiki-pairs-*.json`, `runs/r7/wiki-pairs-*.json`.
- FLORES+: `runs/flores.md` (round 1), `runs/r2/flores.md`, `runs/r3/flores-*.md`,
  `runs/r4/flores-b.md`, `runs/r6/flores-b2.md`, `runs/r7/flores-*.md`.
- External sets: `runs/external/round7*.json` and `commonlid*.json`. CommonLID results are
  aggregate scores only (evaluation-only terms).
