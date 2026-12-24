> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Results: our models against the existing tools

Each round is measured on the same three test sets: the frozen test split of the corpus,
FLORES+ devtest, and the Wikipedia article "Wikipedia" in every language. Targets are in
[objectives](objectives-2026-12.md), the tools in [landscape](landscape-2026-12.md).

## Round 1 — 2026-12-06

**Data**: release of 2026-12-06, 34 languages, no out-of-scope set, no augmentation. So
these models cannot say "other", and the out-of-scope rows below are expected to be poor.
**Hardware**: Apple M3 laptop; our models on its GPU (MPS) through PyTorch 2.15, the tools
on CPU; CPU timings of our models below. **Checkpoints**: best validation epoch; B stopped by hand after epoch 10 of 30 (the
comparison used epoch 9).

### Measured results

Best tool = best value among the seven tools, either reading ([landscape](landscape-2026-12.md)).

| Criterion (target) | A1 | A2 | B | Best tool |
|---|---:|---:|---:|---:|
| Single-language exact match (≥ 98%) | 95.1 | 96.2 | 94.1 | 98.4 (GlotLID v4) |
| Worst-language detection, ≥ 50 chars (≥ 99%) | 82.2 (nb) | 83.8 (nb) | 46.5 (nb) | 94.0 (GlotLID v4, nb) |
| Languages passing detection (of 34) | 28 | 28 | 17 | 30 (GlotLID v4) |
| Languages passing false positives ≤ 0.1% (of 34) | 17 | 19 | 17 | 32 (GlotLID v4, NLLB) |
| **2-language mixes: languages detected** (≥ 95%) | **89.3** | 87.6 | 87.3 | 64.4 (GlotLID v4) |
| **2-language mixes: exact set** (≥ 85%) | **76.9** | 73.6 | 75.5 | 29.6 (CLD2) |
| **3/4/5-language mixes: detected** (≥ 90%) | **86/82/78** | 77/67/56 | 85/81/76 | 58/54/48 (CLD2) |
| nb/nn pair accuracy (≥ 90%) | 81.8 | 86.1 | 56.2 | 96.3 (NLLB) |
| da/nb pair accuracy | 82.1 | 87.2 | 61.6 | 97.5 (GlotLID v4) |
| hr/sl pair accuracy | 96.2 | 97.3 | 89.9 | 98.1 (NLLB) |
| First 20 characters: exact match | 63.2 | 63.2 | 68.3 | 88.2 (GlotLID v4) |
| Short text (< 50 chars), worst language (≥ 95%, reported) | 36.0 | 66.2 | 24.3 | 76.6 (OpenLID-v2) |
| FLORES+: 34 languages detected, mean / worst | 98.5 / 81 | 98.7 / 78 | 96.7 / 58 | 99.8 / 95 (GlotLID v4) |
| FLORES+: out of scope rejected, mean | 20.6 | 24.6 | 12.9 | 98.2 (GlotLID v4) |
| Wikipedia: 34 languages detected, mean / worst | 90.2 / 40 | 91.9 / 53 | 88.8 / 27 | 96.3 / 71 (GlotLID v4) |
| Wikipedia: out of scope rejected, mean | 34.9 | 31.7 | 17.7 | 93.6 (OpenLID-v2) |
| **Macro-F1, test split** | **0.941** | 0.917 | 0.924 | 0.852 (GlotLID v4, CLD2) |
| Blocking criteria passed (of 75) | 45 | 47 | 34 | 63 (GlotLID v4) |

### Resources

| | A1 | A2 | B | GlotLID v4 | lid.176 | CLD2 |
|---|---:|---:|---:|---:|---:|---:|
| Parameters | 2.23 M | 1.05 M | 0.76 M | ~196 M | ~33 M | — |
| Model file | 8.9 MB | 4.2 MB | 3.1 MB | 783 MB (101 / 35 MB `.ftz`) | 131 MB (0.9 MB `.ftz`) | compiled in, ~7 MB |
| Runtime needed | PyTorch (~600 MB) | PyTorch | PyTorch | fastText (~5 MB) | fastText | C++ library |
| Texts per second, Mac GPU, in the test run | 538 | 813 | 715 | — | — | — |
| Texts per second, Mac CPU, one thread | 2,866 | 4,420 | 234 | 1,148 | 9,523 | 122,819 |
| Texts per second, Intel i7-11800H, one thread (Windows) | 1,402 | 2,355 | 107 | — | — | — |
| Licence | MIT | MIT | MIT | Apache-2.0 | CC BY-SA 3.0 | Apache-2.0 |
| Training time | 7 epochs × 20 min | 6 × 14 min | 10 × 60 min | — | — | — |

The parameter counts of the fastText models are estimates from file sizes (32-bit floats).
CPU timings of our models: `evaluation/time_models.py`, 20,000 test texts, batches of 512, PyTorch
2.15 on one thread (Mac and native Windows). The GPU figures time the scoring of the whole test
split (longer mixes included, features still built on the CPU, every batch copied to the GPU),
so they are not comparable with the CPU figures. A1 and A2 spend 94% and 99% of their time
building features in Python (one BLAKE2b hash per character n-gram), not in the network; see
[evolution](evolution.md). One text at a time, A2 takes 0.25 ms on the Mac and 0.53 ms on the i7.

### Reading round 1

- **Mixed text: the goal is reached already.** All three models detect 23–25 points more
  languages in 2-language excerpts than the best tool, and get the exact set right about
  2.5 times as often. The gap widens with more languages.
- **Overall macro-F1 is higher than every tool's** (0.941 against 0.852), because it
  counts mixes and per-language false positives together.
- **Single-language text and close pairs: not yet.** About 3 points short of GlotLID v4 on
  exact match. The deficit comes almost entirely from nb, nn and da, and from short text.
  In the training data of that release, some Bokmål was filed as Nynorsk and the reverse;
  the 2026-12-07 release removes 2,430 such sentences with a three-detector check
  ([configuration](../corpus/configuration-2026-12-22.md#close-language-agreement-check)).
- **Out of scope: not learnt yet, as expected.** Without an `other` class, a Galician or
  Bosnian sentence can only be one of the 34. Round 2 trains with 96 out-of-scope
  languages (41 close neighbours, 55 distant), of which 21 are kept out of training to test
  generalisation.
- **Size: already 15 to 250 times smaller** than the fastText models in `.bin` form, but
  not yet smaller than their quantised forms, and dependent on PyTorch.
- **B is under-trained.** It stopped at a third of its schedule and is weakest on nb/nn
  and short text; its round-1 numbers do not reflect the architecture.

## Round 2 — after the 2026-12-07 release

To be filled when the three models are trained on the 2026-12-07 release (nb/nn check,
out-of-scope set, name and diacritic augmentation, 35 output columns).

| Criterion (target) | A1 | A2 | B | Best tool | Goal met |
|---|---:|---:|---:|---:|---|
| Single-language exact match (≥ 98%; C1: within 0.5 of best) | | | | 98.4 | |
| Languages passing detection, ≥ 50 chars (of 34) | | | | 30 | |
| Languages passing false positives (of 34) | | | | 32 | |
| 2-language mixes: languages detected (≥ 95%; C2: +20 over best) | | | | 64.4 | |
| 2-language mixes: exact set (≥ 85%) | | | | 29.6 | |
| 3/4/5-language mixes: detected (≥ 90%) | | | | 58/54/48 | |
| nb/nn pair accuracy (≥ 90%) | | | | 96.3 | |
| `other`, out-of-scope languages seen in training (≥ 95%) | | | | — | |
| `other`, out-of-scope languages never seen (≥ 80%) | | | | — | |
| Name-only fragments: nothing detected (≥ 95%) | | | | — | |
| Names inserted: exact match (≥ 95%) | | | | — | |
| FLORES+: 34 languages, mean (C3: ≥ 99%) | | | | 99.8 | |
| FLORES+: out of scope rejected, mean (C4: ≥ 90%) | | | | 98.2 | |
| Model file FP32 / int8 (C5: ≤ 10 MB / ≤ 3 MB) | | | | 0.9 MB (lid.176.ftz) | |
| Texts per second, one CPU core, no PyTorch (C6: ≥ 1,000) | | | | | |

The tools will be re-run on the new test split, and `lid.176.ftz` and GlotLID
`v4_small.ftz` added, so that the comparison stays on identical inputs.
