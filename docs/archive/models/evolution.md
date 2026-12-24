> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Evolution: lighter, smaller, faster

The round-1 models are already small (3–9 MB), but they need PyTorch (~600 MB installed).
On one CPU core they run at 2,900 (A1), 4,400 (A2) and 230 (B) texts per second on an Apple M3,
about half that on an Intel i7-11800H. The "with less" goals (C5, C6 in
[objectives](objectives-2026-12.md)) need the runtime and the file size to shrink further. The
steps below are ordered by expected gain for effort. None changes what the models learn,
so each can be checked by re-scoring the test split: the result must stay within
measurement noise of the FP32 PyTorch model.

**Where models are published (decided 2026-12-08).** Trained models go to their own Hugging
Face *model* repository, never into the dataset repository. The model card names the dataset
revision it was trained on (`datasets:` metadata); the runtime library is a separate package.

## 1. Remove PyTorch from inference

| Step | What | Expected effect |
|---|---|---|
| 1a | **Standard-library inference for A1 and A2.** A1 is a sum of weight rows for the hashed n-grams; A2 is an average of embedding rows then a 32 × 35 product; BLAKE2b is in Python's `hashlib`. Weights in a plain file (JSON header + raw arrays) instead of a PyTorch pickle. A prototype gives the same decisions as PyTorch on 3,000 test texts (scores within 3 × 10⁻⁶) at 1,550 texts/s on one M3 core. | No dependency at all; no retraining. |
| 1a' | **NumPy inference** for A1 and A2, same file format. | NumPy (~30 MB) instead of PyTorch (~600 MB), at the current speed. |
| 1b | **Faster feature hashing, same hash.** Hashing takes 94% (A1) and 99% (A2) of the time with PyTorch. Compute it in compiled code. **Decided 2026-12-07: the hash stays BLAKE2b** (8-byte digest, personalisation `langid32`), so no retraining is needed and Python keeps it in the standard library; C and WebAssembly builds bundle the BLAKE2b reference implementation (CC0, about 200 lines). | 10× or more on throughput (estimate; compiled CLD2 and CLD3 run at 265,000 and 25,000 texts/s on one M3 core). |
| 1c | **ONNX export for B.** A 4-layer encoder exports cleanly to ONNX and runs with ONNX Runtime (~15–50 MB) on CPU, in browsers (WebAssembly) and on mobile. | Runtime without PyTorch; one file. |
| 1d | **Pure library**: a small C, Rust or JavaScript implementation of A1/A2 (hash, look up, add, threshold). | No dependency at all; embeddable like CLD2. |

## 2. Quantise the weights

| Step | What | Expected effect |
|---|---|---|
| 2a | **8-bit weights, post-training** [Jacob2018]: one scale per row (A1, A2) or per tensor (B). | 4× smaller: A1 ≈ 2.3 MB, A2 ≈ 1.1 MB, B ≈ 0.8 MB. Accuracy loss expected to be small for linear and embedding layers. |
| 2b | **Quantisation-aware training**, if 2a loses more than the noise interval. | Recovers the 8-bit loss. |
| 2c | **Product quantisation of embeddings** (A2), as fastText.zip does for `.ftz` [Joulin2016zip]. | A2 below 0.5 MB. |
| 2d | **4-bit weights** for B (per-group scales). | B ≈ 0.4 MB; needs checking on nb/nn. |

## 3. Prune what is not used

| Step | What | Expected effect |
|---|---|---|
| 3a | **Bucket pruning** (A1, A2): drop hash buckets whose weights are near zero across all languages, keep a small index of the survivors (the fastText.zip recipe). | A1's 65,536 buckets likely compress severalfold. |
| 3b | **Fewer buckets / smaller embedding**, chosen by a learning curve on validation (16,384 buckets, 16 dimensions). | Smaller A2 at a measured cost. |
| 3c | **Shorter input for B** (256 bytes instead of 512) for short-text use. | Attention cost drops 4×. |

## 4. Make the small models smarter

| Step | What | Expected effect |
|---|---|---|
| 4a | **Distillation** [Hinton2015]: train A2 on B's scores (or on an ensemble), in addition to the labels. | A2 gains on mixes and close pairs at the same size. |
| 4b | **Close-pair specialists**: a tiny second-stage model for nb/nn/da/sv only, called when one of them is detected (SLIDE's approach [Fedorova2025]). | Targets the weakest criterion without growing the main model. |
| 4c | **Span output for B**: per-byte presence scores, giving where each language is. | Language boundaries in mixed text, which no compared tool provides. |
| 4d | **Calibrated scores**: temperature per language on validation [Guo2017], so scores can be read as probabilities. | Better threshold portability. |

## 5. Evaluation still to add

- `lid.176.ftz` (0.9 MB) and GlotLID `v4_small.ftz` (35 MB): the size-matched baselines.
- OpenLID-v3 on the test split.
- Latency on one CPU core with no GPU, for every model, with the same harness.
- Real-world inputs (short social text, mixed emails), annotated, to calibrate the leeway
  in the targets with evidence instead of guesses.

## Order of work after round 2

1. 1a and 2a for A1/A2 (no retraining), re-score, publish alongside the FP32 weights.
2. 1c for B.
3. 1b (C library, no retrain), then 3a/3b on the learning curve.
4. 4a/4b if nb/nn still misses its target.
