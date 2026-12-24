> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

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
devtest and the Wikipedia article ([landscape](landscape-2026-12.md), [results](results-2026-12.md)).

## What the models output

Each model gives an independent presence score per language (34 columns, plus a 35th,
`other`, for any language outside the 34). A language is **detected** when its score is at
least 0.5 and at least 0.2 above every language left out; nothing is tuned.
Scores do not sum to 1: a French/English excerpt should detect both. Full definitions are in
the [evaluation policy](evaluation-policy-2026-12-22.md).

## Acceptance targets

Measured once on the frozen test split. The values are in `[evaluation.targets]` of
`config/langid32.toml`.

| # | Criterion | Target (ambition) | Blocking |
|---|---|---|---|
| T1 | Detection rate, every language, sentences ≥ 50 characters | ≥ 99%, per language* | yes |
| T2 | False positive rate, every language | ≤ 0.1%, per language* | yes |
| T3 | Single-language exact match (right language, nothing wrong added†) | ≥ 98%* | yes |
| T4 | 2-language mixes: languages detected | ≥ 95% | yes |
| T5 | 2-language mixes: exact set | ≥ 85% | yes |
| T6 | 3-, 4- and 5-language mixes: languages detected | ≥ 90% each | yes |
| T7 | Pair accuracy, every close pair (nb/nn, da/nb, cs/sk, hr/sl, ...) | ≥ 98%, per pair* | yes |
| T8 | `other` detected, out-of-scope languages seen in training | ≥ 95% | yes* |
| T9 | `other` detected, out-of-scope languages never seen | ≥ 80% | yes* |
| T10 | Name-only fragments: nothing detected | ≥ 95% | yes* |
| T11 | Sentences with 1–2 foreign names inserted: exact match | ≥ 95% | yes* |
| T12 | Detection rate, sentences under 50 characters | ≥ 95%, per language* | yes |
| R2 | Other close pairs, calibration, by source, by length, first 20/50 characters | — | reported |

T8–T11 apply to models trained with the out-of-scope set and augmentation, which is the case
from the 2026-12-07 release on.

† A sentence valid in Croatian and also in Bosnian or Serbian may be answered `hr` and `other`: see
[two right answers](evaluation-policy-2026-12-22.md#1-what-the-models-predict).

\* **Per language, capped at the best existing tool** (decided 2026-12-08). Demanding 99%
where the best tool in the world reaches 96% says nothing about our models. So each starred
value is an ambition, and the target actually applied to a language (or pair) is

- detection, short text, exact match, pairs: **min(ambition, best tool − noise)**
- false positives: **max(0.1%, best tool + noise)**

"Best tool" is the best value any of eight tools reaches on that cell (GlotLID v4, OpenLID
v3 and v2, NLLB-218, fastText lid.176, CLD2, langid.py, Lingua), each with cut-offs tuned
on our validation split, as our models had until round 14. "Noise" is the 95% half-width of
that value, so sampling noise alone never fails a model. The values are in
`config/targets-per-language.json`, built by `evaluation/build_targets.py` from the frozen test
split of round 2 (unchanged in round 3). Where the ambition is lower than the best tool, the
ambition applies: matching the tools is the floor of "better", not the goal.

Where the cap applies (2026-12-08):

| Measure | Languages capped below the ambition |
|---|---|
| Detection, ≥ 50 characters (99%) | hr 95.5, cs 97.4, nn 98.1, nb 98.5, en 98.9 |
| Detection, < 50 characters (95%) | hr 61.9, nb 81.7, nn 88.3, da 89.7, it 89.8, es 91.1, cs 92.0, sk 93.6 |
| False positives (0.1%) | tr 0.19, it 0.17, fi 0.14, ru 0.13, es 0.11, nb 0.11, sk 0.11, ca, en, et 0.10 |
| Pair accuracy (98%) | hr/sl 95.9, nb/nn 96.9, da/nb 97.2, cs/sk 97.3, es/pt 98.0 |

The best value comes from different tools in different cells (GlotLID for hr, NLLB for
nb/nn, OpenLID-v3 for nn), so meeting every target means beating the best of eight tools on
each measure, a stricter bar than beating any one of them.

Mixed-language text (T4–T6), names (T10, T11) and out-of-scope rejection (T8, T9) keep
absolute targets: the tools are not built for them, so they give no meaningful cap.

**Known limit of the pair measure.** A sentence correct in both Bokmål and Nynorsk is
labelled with one of them, and pair accuracy counts "both detected" as an error. The
model itself is allowed to say both (its scores are independent); the measure is not yet.
Scoring it fairly needs to know which test sentences are valid in both standards, e.g.
from the Bokmål and Nynorsk word lists of Norsk ordbank.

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
| T2 | ≤ 0.1% | ≤ 0.15% | Measured with the fixed decision rule; it describes the model |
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
| 2026-12-08 | T1, T2, T3, T7, T12 (was R1) | Fixed values → per-language ambition capped at the best tool on the same split (see above); all close pairs and short text become blocking | Eight tools scored on the round-2 test split; the user's decision that a target above the best tool in class is meaningless. The leeway bands above no longer apply to the starred targets. |

## What happens when a model falls short

The first round (2026-12-06, before the out-of-scope set) met none of the blocking targets
fully. Detection and false positives failed on a few languages (mostly nb, nn and da), and
mixes and short text fell short ([results](results-2026-12.md)). A model that misses a target
is still published with its full report if it is the best available. Its card then lists
the targets it misses, so users can judge for themselves. "Accepted" is reserved for a model
that meets every blocking target within measurement noise.
