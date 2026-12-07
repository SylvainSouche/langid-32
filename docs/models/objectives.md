# Objectives and acceptance thresholds

## The aim: do better with less, on 34 languages

The large off-the-shelf identifiers cover 100 to 2,000 languages with models of 100 MB to
1.7 GB. This project deliberately covers **34 languages** (the 24 official EU languages plus
Arabic, Catalan, Icelandic, Japanese, Korean, Russian, Turkish, Chinese, and Bokmål and
Nynorsk as separate labels). It aims to beat those tools on that scope while needing far less
to run:

- **Better**: on the 34 languages, as accurate as the best general tool on single-language
  text, clearly better on mixed-language text and on the close pairs that matter here
  (nb/nn, da/nb/sv, cs/sk, hr/sl, es/ca/pt, ru/bg), and able to say "some other language"
  instead of forcing one of the 34.
- **With less**: a model of a few megabytes instead of hundreds, loadable without a deep
  learning framework, fast on one CPU core, under a permissive licence (MIT).

"Better" is measured on the same tests for every model: our frozen test split, FLORES+
devtest and the Wikipedia article ([landscape](landscape.md), [results](results.md)).

## What the models output

Each model gives an independent presence score per language (34 columns, plus a 35th,
`other`, for any language outside the 34). A language is **detected** when its score reaches
that language's threshold, tuned on validation so that false positives stay within budget.
Scores do not sum to 1: a French/English excerpt should detect both. Full definitions are in
the [evaluation policy](../evaluation-policy.md).

## Acceptance targets

Measured once on the frozen test split. The values are in `[evaluation.targets]` of
`config/langid32.toml`.

| # | Criterion | Target | Blocking |
|---|---|---|---|
| T1 | Detection rate, every language, sentences ≥ 50 characters | ≥ 99% | yes |
| T2 | False positive rate, every language | ≤ 0.1% | yes |
| T3 | Single-language exact match (right language, nothing else) | ≥ 98% | yes |
| T4 | 2-language mixes: languages detected | ≥ 95% | yes |
| T5 | 2-language mixes: exact set | ≥ 85% | yes |
| T6 | 3-, 4- and 5-language mixes: languages detected | ≥ 90% each | yes |
| T7 | nb/nn pair accuracy | ≥ 90% | yes |
| T8 | `other` detected, out-of-scope languages seen in training | ≥ 95% | yes* |
| T9 | `other` detected, out-of-scope languages never seen | ≥ 80% | yes* |
| T10 | Name-only fragments: nothing detected | ≥ 95% | yes* |
| T11 | Sentences with 1–2 foreign names inserted: exact match | ≥ 95% | yes* |
| R1 | Detection rate, sentences of 20–49 characters | ≥ 95% | reported |
| R2 | Other close pairs, calibration, by source, by length, first 20/50 characters | — | reported |

\* For models trained with the out-of-scope set and augmentation, which is the case from
the 2026-12-07 release on.

### Comparative goals (proposed)

These turn "better with less" into numbers. They are proposals, to be confirmed before the
second round of results is read.

| # | Goal | Measure | Reference point (round 1) |
|---|---|---|---|
| C1 | Single-language accuracy at least that of the best general tool | T3 within 0.5 points of the best baseline | GlotLID v4: 98.3% |
| C2 | Clearly better on mixed text | T4 at least 20 points above the best baseline | Best baseline: 64% (GlotLID v4, tuned) |
| C3 | At least as good on FLORES+ | Mean in-scope detection ≥ 99% | GlotLID v4: 99.8% |
| C4 | Reject out-of-scope text about as well | FLORES+ out-of-scope rejection ≥ 90% mean | GlotLID v4: 94% tuned, 98% top-1 |
| C5 | Much smaller | Model file ≤ 10 MB (FP32), ≤ 3 MB after quantisation | GlotLID v4: 783 MB; lid.176.ftz: 0.9 MB |
| C6 | Light to run | Inference without PyTorch; ≥ 1,000 texts/s on one CPU core | fastText models: 1,000–9,500 texts/s |

## How precisely the targets can be measured

Each test result has sampling noise that depends on how many test items it rests on. With
about 2,200 test sentences of ≥ 50 characters per language and about 120,000 test inputs in
total, the 95% intervals are:

| Criterion | Items per measurement | ± at the target (95%) |
|---|---|---|
| T1 detection, one language | ~2,200 sentences | ± 0.4 points around 99% |
| T2 false positives, one language | ~118,000 inputs without that language | ± 0.02 points around 0.1% |
| T3 exact match | ~88,000 single-language sentences | ± 0.1 points around 98% |
| T4, T5 2-language mixes | 17,000 mixes | ± 0.3 points (T4), ± 0.5 (T5) |
| T6 3–5-language mixes | 10,200 / 5,100 / 1,700 mixes | ± 0.6 / 0.8 / 1.4 points |
| T7 nb/nn pair | ~4,400 sentences | ± 0.9 points around 90% |

A per-language result inside this interval around the target is reported as **met within
measurement noise**, separately from a clear pass. With 34 languages, one or two per-language
results will fall just outside their interval by chance alone. So T1 and T2 are judged on the
count of languages missing the target, and on the distance of the worst one, not only on
whether the worst one passes.

## Leeway: how far targets may move

The targets were set before any result was seen. They are meant to hold, but some were
chosen without evidence of what text in the wild allows (how separable nb and nn really are,
how short real inputs are). They may be adjusted within the bands below, and only under the
rules that follow. Beyond a band the objective itself changes, which needs a new decision,
not an adjustment.

| # | Target | May move to (band) | Why this criterion might need it |
|---|---|---|---|
| T1 | ≥ 99% | ≥ 98.5% | Sentences that are valid in two languages (short nb/nn/da sentences) |
| T2 | ≤ 0.1% | ≤ 0.15% | The budget drives the thresholds; a tighter one costs detection |
| T3 | ≥ 98% | ≥ 97.5% | Follows T1 and T2 |
| T4 | ≥ 95% | ≥ 93% | Very short components in a mix |
| T5 | ≥ 85% | ≥ 80% | Each extra component multiplies the chance of an extra false language |
| T6 | ≥ 90% | ≥ 85% | Five-language mixes are rare in real text |
| T7 | ≥ 90% | ≥ 88% | Some sentences are correct in both written standards |
| T8 | ≥ 95% | ≥ 90% | Close neighbours (Galician, Bosnian, Faroese) |
| T9 | ≥ 80% | ≥ 70% | Languages never seen are the hardest case by design |
| T10 | ≥ 95% | ≥ 90% | Names that are also common words |
| T11 | ≥ 95% | ≥ 93% | Names from a related language |
| R1 | ≥ 95% | reported only | Not blocking |

A target never moves in the direction that makes the comparison with other tools easier
for us alone: whatever value is used is applied to every model in the comparison table.

### Rules for moving a target

1. **Evidence first**: a move is justified by validation results, out-of-corpus tests or
   annotated real inputs, never by the test result of the model being accepted.
2. **Before the next scoring**: the new value is committed to `config/langid32.toml`
   before the test split of the next model round is scored.
3. **Written down**: each move gets an entry in the change log below with the date, the
   old and new values and the evidence.
4. **Once per release**: a target moves at most once per dataset release. Tightening back
   is always allowed.
5. **Per-language exceptions** (one language or pair held to a lower value) count as a
   move and follow the same rules.

### Change log

| Date | Target | Old → new | Evidence |
|---|---|---|---|
| — | — | — | No change yet. |

## What happens when a model falls short

The first round (2026-12-06, before the out-of-scope set) met none of the blocking targets
fully. Detection and false positives failed on a few languages (mostly nb, nn and da), and
mixes and short text fell short ([results](results.md)). A model that misses a target
is still published with its full report if it is the best available. Its card then lists
the targets it misses, so users can judge for themselves. "Accepted" is reserved for a model
that meets every blocking target within measurement noise.
