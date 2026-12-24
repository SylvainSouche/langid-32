> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../../README.md).

# First training round — 6 December 2026

Data: Hugging Face dataset `SylvainSouche/langid-32` (881,003 privacy-treated sentences,
34 languages), split 80/10/10 by source-document group. Policy:
[evaluation-policy.md](../evaluation-policy-2026-12-22.md). Hardware: Apple M3, 16 GB, MPS.

## Results so far

| | A1 n-gram linear | A2 n-gram EmbeddingBag | B byte Transformer |
|---|---:|---:|---:|
| Status | stopped at epoch 7 (best 4) | stopped at epoch 6 (best 3) | full run in progress |
| Accepted | no (30 criteria failed) | no (28 failed) | — |
| Test single-language exact match | 95.1% | 96.2% | — |
| Test worst-language detection | 82.2% (nb) | 83.8% (nb) | — |
| Mixes: languages detected (2 / 5 languages) | 89% / 78% | 88% / 56% | — |
| FLORES+: 34 languages detected (mean / worst) | 98.5% / 81% (nb) | 98.7% / 78% (nb) | — |
| Wikipedia: 34 languages detected (mean / worst) | 90.2% / 40% (nn) | 91.9% / 53% (nn) | — |

Details: [comparison](a1-a2-comparison.md), [A1 test](a1-test.md), [A2 test](a2-test.md),
[Wikipedia](wikipedia.md), [FLORES+](flores.md), [threshold sweep](threshold-sweep.md).

## What the numbers say

1. **Both A routes plateau early** (validation macro-F1 0.941 and 0.916 after 3–4 epochs),
   so more epochs will not reach the targets; capacity or data has to change.
2. **The Norwegian/Danish group is the main failure.** Bokmål is detected 82–84% of the time
   on test, 78–81% on FLORES+ and ~70% on Wikipedia; Nynorsk 40–53% on Wikipedia.
   Most misses are not wrong answers: the right language scores 0.6–0.9 but falls below
   thresholds that hit the 0.95 cap (da, en, nb, nn).
3. **The 0.1% false-positive rule drives those caps.** English and Scandinavian words occur
   inside other languages' sentences, so their negative examples score high. The sweep shows
   the trade-off: at a 1% budget the worst detection rises to 94–96%, but single-language
   exact match drops to 87–89%. With these models no budget meets both the 99% detection
   and the 0.1% false-positive targets.
4. **Mixes:** A1 keeps minority languages better than A2 (5-language mixes 78% vs 56%);
   A2's mean pooling dilutes them.
5. **Short text:** on the first 20 characters, exact match is 63% for both A routes.
6. **Out of scope:** close relatives are absorbed by their neighbour (Galician → pt/es,
   Ukrainian → ru, Bosnian → hr, Faroese → is, Afrikaans → nl, Persian/Urdu → ar).
   Unseen scripts are not rejected either: Hindi and Thai mostly come out as Chinese.
   Unrelated Latin-script languages are mostly rejected (Vietnamese 88–97%, Albanian
   93–99%, Basque 75–92%, Welsh 72–84%). As planned, out-of-scope training data is the
   lever here.
7. **Source effects:** Målfrid (nb/nn) and DGT sentences are the hardest sources
   (86–89% and 92–93% exact match).

## Route B size test

3 epochs on 2,000 training sentences per language, same data and seed:

| Size | Validation macro-F1 | Minutes per epoch | Peak memory |
|---|---:|---:|---:|
| 2 layers × 96 | 0.551 | 3.5 | 2.5 GB |
| 3 layers × 128 | 0.654 | 5.3 | 2.3 GB |
| 4 layers × 128 (configured) | 0.678 | 6.9 | ~2.5 GB |

The configured size learns best for ~30% more time, so the full run uses it.

## Fixes made during the night

- **B memory:** the first B runs grew to 11–17 GB and stalled the machine in swap. Batches
  of long texts are now capped by total bytes (`max_batch_bytes`), scoring batches likewise,
  batch widths are rounded to multiples of 32, and cached GPU memory is released after
  validation. B now runs at 2–4 GB and about 2× faster.
- **Training data in memory:** rows are stored as a text list plus one int8 label matrix
  instead of one dict per row (A1 had reached 3.9 GB).

## Decisions for the next round

- Whether to keep the 0.1% false-positive target per language, raise it (e.g. 0.5%), or
  treat English and the nb/nn/da group separately.
- Whether to add out-of-scope training sentences (all targets 0) now.
- Whether nb/nn need more or cleaner data (Målfrid labels are document-level).
