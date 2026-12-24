> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Synthesis: thirteen rounds of training, and what to publish

What was tried from 2026-12-06 to 2026-12-14, what it gave, and which models are proposed for
publication. Round-by-round detail for rounds 1–7 is in [history](history.md); the targets are
in [objectives](objectives-2026-12.md).

## How the numbers below are measured

- **Test set.** Every model is scored on the round-4 test split: 187,785 rows, of which 88,254
  single-language rows frozen since round 2, plus out-of-scope rows and mixes. The tools are
  scored on the same rows.
- **Scoring rule, the same for every model.** The figures on this page predate the fixed decision
  rule of 2026-12-16 ([policy](evaluation-policy-2026-12-22.md), section 4). They use per-language thresholds tuned on validation for
  at most 0.1% false positives. nb|nn and hr|bs|sr are clusters: within a present cluster the
  stronger member is named, and hr is named only if at most 5% of Bosnian/Serbian validation
  rows would be ("lean5"). The criteria were never changed to suit a model.
- **Acceptance checks.** 124 checks (per-language detection and false positives, short text,
  close pairs, mixes, out-of-scope, names), each against the target in [objectives](objectives-2026-12.md).
  A target is the project's ambition capped at the best tool on the same split.
- **Sizes.** FP32 = parameters × 4 bytes. int8 = 8-bit weights with one FP16 scale per row.
  3-bit = embeddings at 3 bits, dense layers at 8 bits.

## The three routes

| Route | Design | What it is good at |
|---|---|---|
| A1 | Hashed character n-grams (2–5, BLAKE2b) → one linear layer | Simplest possible model; rejects other-language text well |
| A2 | Hashed n-grams → averaged embeddings → ReLU hidden layer → head (fastText-like) | Close to B on single-language text at 25 times B's CPU speed |
| B2 | Byte Transformer, 6 layers, first 512 bytes | Best overall; the only route strong on 4–5-language mixes |

## What was tried, and what it gave

### Data (rounds 1–6): the largest gains

| Change | Round | Effect |
|---|---|---|
| "Other" output and out-of-scope set (96 → 242 languages) | 2–3 | Bosnian called hr on FLORES+: 97–100% → 12–56%; Macedonian called bg: 97% → 2–10% |
| Three-detector Bokmål/Nynorsk check | 2 | nb/nn pair accuracy 82–86 → 91–95 |
| Per-source length balance | 4 | Length no longer predicts the source; B2 reached 98.2% exact match |
| Bosnian and Serbian (Latin) as out of scope, 45,000 rows each | 6 | hr vs bs+sr separation up on every route, but each model went silent on much Croatian (fixed in round 7) |

### Scoring and output design

| Change | Round | Effect |
|---|---|---|
| No "other" output for A2 (rejected when nothing passes its threshold) | 5 | A2 +0.5; became A2's base |
| Clusters with the hr lean rule | 7 | hr detected: B2 61 → 80, A1 76 → 89, without changing the criteria |
| Cluster branch on a frozen B2 trunk (three tap variants, two stop rules) | 8, 8b | No gain: 97.44–97.50 against 97.50 for the trunk alone |

### Model shape

| Change | Round | Effect (test macro-F1) |
|---|---|---|
| More hash buckets rather than wider embeddings, at equal size | 5, 7 | Buckets win both times (89.07 vs 86.89; 96.07 vs 95.66) |
| A2 hidden layer (ReLU, 128) | 7 | 90.46 → 95.12 for +0.4% parameters: the largest single model gain |
| A2 hidden 512 at 64k buckets | 7 | 95.41 |
| A2 two hidden layers of 256 | 9 | 95.44: no better than one layer |
| A2 mean + max pooling | 9 | 93.62: worse, collapses on mixes (5-language exact set 17%) |
| A2 128k buckets × 32, hidden 512 | 9, 11 | 95.85–95.91 at 4.2 M parameters: the best size/score trade-off |
| A2 256k buckets × 16, hidden 512 | 9 | 94.27: width 16 is too narrow |
| A1 256k buckets (four times larger) | 7 | 93.35 → 94.17 |
| B word table (B1) | 4 | 96.01 against 96.83 for B: no help |
| B2 wider (224, 3.2 M parameters) | 10 | 97.47 alone; 97.66 after a full fine-tune: **best model** |
| Fine-tune of the smaller B2 (192, 2.4 M) | 12 | 97.54 against 97.56 for its averaged weights: the fine-tune lift needs the larger model |

### Training procedure

| Change | Round | Effect |
|---|---|---|
| Averaging the last epochs' weights | 7 | A1 +0.25, B2 +0.06, hr +1.4 to +1.7; nothing for A2 |
| Averaging during training at plateaus | 7 | No better than one average after training |
| Adaptive per-language sampling | 11 | 95.89 against 95.91 fixed: a tie, best epoch reached 6 epochs earlier |
| Distilling B2 into A2 (fine-tune and from scratch) | 13 | 95.82 and 95.88 against 95.91: a tie; +1.7 on 5-language mixes, −1.2 on hr |

### Compression

| Change | Effect |
|---|---|
| int8, every route | Free: test scores within 0.02 of FP32 at a quarter of the size |
| 3-bit embeddings (A2) | −0.15 macro-F1 at a ninth of the FP32 size |

## The candidates

Round-4 test split. "Checks" = acceptance checks passed, of 124.

| Model | Parameters | FP32 | int8 | Macro-F1 | Exact | hr | nb/nn | hr/sl | First 20 chars | Mix 2 / 5 exact set | Unseen languages rejected | Checks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **B2 d224 fine-tuned** (r10) | 3.21 M | 12.8 MB | 3.2 MB | **97.66** | **98.30** | 81.6 | 97.5 | 90.1 | 83.1 | **93.7 / 82.4** | 96.7 | **100** |
| B2 192 averaged (r7) | 2.38 M | 9.5 MB | 2.4 MB | 97.56 | 98.18 | 80.1 | 97.0 | 89.0 | 82.7 | 93.4 / 81.5 | 97.4 | 92 |
| A2 256k × 32, hidden 128 (r7) | 8.40 M | 33.6 MB | 8.9 MB | 96.07 | 98.12 | **90.0** | **98.3** | 93.9 | **84.5** | 84.2 / 37.2 | 95.7 | 91 |
| **A2 128k × 32, hidden 512** (r11) | 4.23 M | 16.9 MB | 4.5 MB | 95.91 | 98.02 | 89.6 | 98.0 | **94.0** | 84.2 | 82.3 / 40.6 | 92.9 | 84 |
| same, 3-bit | | | 1.9 MB | 95.76 | 97.97 | 88.5 | 98.0 | 93.5 | 83.0 | 81.7 / 38.2 | 93.4 | 79 |
| A2 64k × 32, hidden 128 (r7) | 2.11 M | 8.4 MB | 2.2 MB | 95.12 | 97.65 | 86.8 | 97.8 | 92.4 | 80.4 | 81.5 / 28.1 | 96.4 | 75 |
| A1 256k (r7) | 9.70 M | 38.8 MB | ≈ 9.7 MB | 94.17 | 96.24 | 89.3 | 96.7 | 92.4 | 68.1 | 80.2 / 23.8 | **97.8** | 64 |
| **A1 64k averaged** (r7) | 2.42 M | 9.7 MB | 2.4 MB | 93.35 | 95.67 | 89.2 | 95.6 | 92.1 | 62.1 | 76.9 / 23.3 | 94.4 | 60 |
| GlotLID v4, tuned thresholds | ~196 M | 783 MB | 35 MB `.ftz` | 84.30 | 98.30 | 93.3 | 95.5 | 95.2 | 87.4 | 24.2 / 0.0 | 99.9 | 101 |
| OpenLID-v3, tuned thresholds | | | | 75.04 | 95.43 | 67.8 | 94.9 | 83.3 | 71.2 | 5.2 / 0.0 | 97.7 | 54 |

CPU speed, one core (round 7 measurements): A1 and A2 about 2,000–3,900 texts per second, B2
110–150. Unseen languages = the ten held-out out-of-scope languages, called "other" or nothing.

## Where we stand against the goals

- **Mixed text (C2): met by every route, by a wide margin.** On 2-language excerpts B2 gets the
  exact set right 94% of the time, against 24% for GlotLID v4. No tool handles 5-language text.
- **Single-language accuracy (C1): met by B2 and A2.** B2 98.30% exact match = GlotLID v4's
  98.30%; A2 98.02%, within the 0.5-point margin.
- **Checks: B2 passes 100 of 124, GlotLID v4 101.** B2's 24 misses are mostly false-positive
  rates a little above 0.1% (bg, cs, de, sv, ru …), hr detection (81.6% against 95.5%), hr/sl,
  out-of-scope detection (94.8% against 95%) and names-only fragments (84% against 95%).
- **Croatian is the open weakness of every route.** Saying hr only when Bosnian/Serbian is
  ruled out at 5% leaves 10–18% of Croatian unnamed. GlotLID v4 detects more Croatian (93.3%)
  but calls 11% of Bosnian/Serbian speakers hr (ParlaSent, round 7).
- **Size (C5: ≤ 10 MB FP32, ≤ 3 MB quantised):** met by A2 128k at 3 bits (1.9 MB) and A1 64k
  (2.4 MB int8). B2 d224 is just above, at 3.2 MB int8 and 12.8 MB FP32.
- **Light to run (C6): met by A1 and A2, not by B2.** Since 2026-12-14 every published model
  runs without PyTorch: `src/langid32/runtime.py`, one file needing only NumPy, reads the
  exported safetensors file (`training/export_model.py`). On the test split it gives the same
  decisions as PyTorch on every text checked (scores within 2 × 10⁻⁶). On one M3 core: A1
  3,900, A2 3,500–3,700 and B2 about 100 texts per second. A1 and A2 spend most of that time
  hashing n-grams; B2 would need a compiled runtime (ONNX) to approach 1,000.

## What stopped paying

From round 8 on, no model beat the round-7 best of its route by more than 0.1 point of
macro-F1. The larger B2 with a full fine-tune gained 0.10 overall and 1.5 on hr; A2 128k
matched A2 256k at half the size. Cluster branches, extra layers,
pooling variants, adaptive sampling and distillation all tied or lost. The models have reached
what this data and this scoring rule allow. The next gains are expected from:
- the cleaned corpus (garbled text, mixed-language rows labelled as one language, one-word rows);
- reading long texts in windows instead of the first 512 bytes, for long documents and mixes.

## What to publish (proposal)

Decided (2026-12-14): every model in its native precision (FP32) and in int8; B2 and A2 also in
the smallest viable width (B2 int4, A2 3-bit). B2 is also published in three formats.

| Model | Precisions | Formats | Why |
|---|---|---|---|
| **B2 d224 fine-tuned** (r10, retrained in r14) | FP32 + int8 + int4 (int4: same 100/124 checks, 1.7 MB) | runtime file (safetensors for `runtime.py`, NumPy only); Python (PyTorch weights as safetensors plus the model class); ONNX | Best on every overall measure; the only route strong on 4–5-language mixes |
| **A2 128k, hidden 512** (r11, retrained in r14) | FP32 + int8 + 3-bit (1.9 MB) | runtime file | Within 1.8 points of B2 at 25 times its CPU speed |
| **A1 64k averaged** (r7, retrained in r14) | FP32 + int8 | runtime file | Simplest model (one linear layer, readable weights), 2.4 MB in int8; the best of ours at rejecting other-language lines on CommonLID (96.8%, round 7) |

B2 at reduced precision, round-10 model on the round-4 test split (scales per row):

| B2 d224 | Size | Test macro-F1 | Single-language exact | Blocking checks |
|---|---|---|---|---|
| FP32 | 12.8 MB | 97.66 | 98.30 | 100 / 124 |
| int8 | 3.3 MB | 97.66 | 98.30 | 100 / 124 |
| int4 | 1.7 MB | 97.60 | 98.23 | 100 / 124 |
| int3 | 1.3 MB | 96.59 | 97.24 | 78 / 124 |

ONNX: the FP32 graph gives the same decisions as PyTorch. ONNX Runtime's own int8
(`quantize_dynamic`, which also rounds activations) changed about 3 decisions in 1,000 and is
about twice as fast as PyTorch on an Intel CPU (120 texts/s on one thread, 255 on eight, i7-11800H)
but not on Apple silicon; a published ONNX int8 file needs its own test scores.

Not proposed, with the reason:
- **A2 256k, hidden 128 (r7):** +0.16 macro-F1 over A2 128k for twice the size, and weaker on
  5-language mixes (37.2 vs 40.6) and unseen languages.
- **A1 256k (r7):** better than A1 64k, but at about 10 MB in int8 it is larger than A2 128k and
  worse on almost everything.
- **B2 192 (r7), B (r4), B1 (r4):** superseded by B2 d224.
- **Cluster-branch, adaptive and distilled models (r8, r11, r13):** ties; they add files, not
  capability.

Before publishing:
- the published files are the exported safetensors files plus `runtime.py`, not PyTorch pickles
  (`.pt` files execute code when loaded). int8 and 3-bit weights are stored as integers with
  per-row scales, so the files have the sizes in the table above;
- each model card names the dataset revision it was trained on (the 2026-12-09/10 release
  with Bosnian and Serbian), the test split, the scoring rule, and the failed checks.
