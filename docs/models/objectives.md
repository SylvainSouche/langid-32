# Objectives

## Do better with less

The large identifiers cover 100 to 2,000 languages with models of 100 MB to 1.7 GB. This project covers **34**:
the 24 official EU languages, plus Arabic, Catalan, Icelandic, Japanese, Korean, Russian, Turkish, Chinese, and Norwegian Bokmål and Nynorsk as two languages. On these, it aims to be:

- **Better:** as accurate as the best general tool on text in one language; clearly better on mixed text and on close
  languages; able to answer "another language" rather than force one of the 34.
- **With less:** a few megabytes, no deep learning framework, fast on one processor core, under the MIT licence.

## Targets

Measured on the project's test. A language is named when its score is at least 0.5, and at least 0.2 above every language left
out ([evaluation policy](../evaluation-policy.md#3-decision-rule)). The values are in `[evaluation.targets]` of the
configuration, and all are blocking: a model is **accepted** only when it meets every one.

| # | What is measured | Target |
|---|---|---:|
| T1 | Detection of each language, sentences of 50 characters or more | ≥ 99%\* |
| T2 | False positives of each language | ≤ 0.1%\* |
| T3 | Text in one language: exactly the right language, nothing wrong added† | ≥ 98%\* |
| T4 | Mixes of 2 languages: languages found | ≥ 95% |
| T5 | Mixes of 2 languages: all found, nothing else | ≥ 85% |
| T6 | Mixes of 3, 4 and 5 languages: languages found | ≥ 90% each |
| T7 | Each pair of close languages told apart (nb/nn, da/nb, cs/sk, hr/sl…) | ≥ 98%\* |
| T8 | `other` answered, languages seen in training | ≥ 95% |
| T9 | `other` answered, languages never seen | ≥ 80% |
| T10 | Text made of names only: nothing named | ≥ 95% |
| T11 | Sentences with one or two foreign names added: still exactly right | ≥ 95% |
| T12 | Detection of each language, sentences under 50 characters | ≥ 95%\* |

Calibration, results by source and by length, and results on the first 20 and 50 characters are reported without a target.

† A sentence valid in Croatian and also in Bosnian or Serbian may be answered `hr` and `other`: see
[two right answers](../evaluation-policy.md#1-what-the-models-predict).

\* **Never stricter than the best existing tool.** Asking for 99% where the best tool reaches 96% says nothing about our
models. For each language or pair, the target applied is:
- detection, short text, exact answers, pairs: the lower of the value above and (best tool − noise);
- false positives: the higher of 0.1% and (best tool + noise).

The best tool is the best of eight on that very language or pair: GlotLID v4, OpenLID v3 and v2, NLLB-218, fastText lid.176, CLD2,
langid.py and Lingua. Noise is the 95% margin of the measurement. So meeting every target means matching the best of eight
tools everywhere, not beating one of them. The values are in `config/targets-per-language.json`, made by
`evaluation/build_targets.py`. These are the languages where the limit applies:

| Measure | Languages capped below the ambition |
|---|---|
| Detection, ≥ 50 characters (99%) | hr 95.5, cs 97.4, nn 98.1, nb 98.5, en 98.9 |
| Detection, < 50 characters (95%) | hr 61.9, nb 81.7, nn 88.3, da 89.7, it 89.8, es 91.1, cs 92.0, sk 93.6 |
| False positives (0.1%) | tr 0.19, it 0.17, fi 0.14, ru 0.13, es 0.11, nb 0.11, sk 0.11, ca, en, et 0.10 |
| Pair accuracy (98%) | hr/sl 95.9, nb/nn 96.9, da/nb 97.2, cs/sk 97.3, es/pt 98.0 |


Mixed text, names and `other` keep the same target for all: these tools are not made for them.

## Goals against other tools

| # | Goal | Measure |
|---|---|---|
| C1 | As accurate on text in one language | T3 within 0.5 points of the best tool |
| C2 | Clearly better on mixed text | T4 at least 20 points above the best tool |
| C3 | As good on FLORES+ | Our languages detected, 99% or more on average |
| C4 | Refuses other languages about as well | FLORES+, 90% or more on average |
| C5 | Much smaller | 10 MB or less in full precision, 3 MB or less compressed |
| C6 | Light to run | No PyTorch; 1,000 texts per second or more on one core |

## How precise the measures are

| Criterion | Items per measurement | ± at the target (95%) |
|---|---|---|
| T1 detection, one language | ~2,200 sentences | ± 0.4 points around 99% |
| T2 false positives, one language | ~118,000 inputs without that language | ± 0.02 points around 0.1% |
| T3 exact match | ~88,000 single-language sentences | ± 0.1 points around 98% |
| T4, T5 2-language mixes | 17,000 mixes | ± 0.3 points (T4), ± 0.5 (T5) |
| T6 3–5-language mixes | 10,200 / 5,100 / 1,700 mixes | ± 0.6 / 0.8 / 1.4 points |
| T7 nb/nn pair | ~4,400 sentences | ± 0.9 points around 90% |


A result inside this margin around its target is **met within measurement noise**, and reported apart from a clear pass.
With 34 languages, one or two will fall outside by chance alone.

**A limit of the pair measure.** A sentence that is correct in both Bokmål and Nynorsk is filed under one of them, and
naming both counts as an error.

## Rules

- Targets are set before the results are read, and are never moved to suit a model. The same value applies to every model
  and tool compared.
- If a target has to change, the reason must come from validation data, public tests or real texts, never from the
  result of the model being judged. The change is committed before the next scoring.
- A model that misses targets can still be published. Its page then lists the targets it misses.
