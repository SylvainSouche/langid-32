---
license: mit
library_name: langid32
pipeline_tag: text-classification
datasets:
  - SylvainSouche/langid-32
language: [ar, bg, ca, cs, da, de, el, en, es, et, fi, fr, ga, hr, hu, is, it, ja, ko, lt, lv, mt, nb, nl, nn, pl, pt, ro, ru, sk, sl, sv, tr, zh]
tags:
  - language-identification
  - multilingual
  - multi-label
---

# langid-32 A2

A small language identifier for 34 languages. It can name several languages in one text, answers `other` for languages
outside the 34, and runs on NumPy alone.

**[Try it in your browser](https://huggingface.co/spaces/SylvainSouche/langid-32-live)**: the scores follow as you type, and the
text stays on your computer. Sign in with Hugging Face first, because access to this model is on request (granted at once).

It does not meet all the targets set for it. [What is met and what is not](#results) is listed below, with the likely
reasons.

<!-- objective: copy of docs/objective.md -->
**Objective.** Produce language identification models with a reproducible, automatic process. The
[GitHub project](https://github.com/SylvainSouche/langid-32) provides the tools, the platform that
curates the text, and the definitions of the sources and of the pipeline. From these it produces both
the [datasets](https://huggingface.co/datasets/SylvainSouche/langid-32) and the
[models](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/README.md).

You can use it in three ways:
- **the GitHub project**, to produce your own datasets and models;
- **the datasets**, for any use you see fit;
- **the models**, to identify languages.
<!-- /objective -->

## Files

| File | Weights | Size | When to use it |
|---|---|---:|---|
| `a2-int8.safetensors` | 8-bit | 4.5 MB | **Default.** Same results as full precision, within 0.3 points on every target |
| `a2-3bit.safetensors` | 3-bit embeddings, 8-bit layers | 1.9 MB | When size matters most. Loses most on short text and on shared Croatian, Bosnian and Serbian sentences |
| `a2-fp32.safetensors` | 32-bit | 16.9 MB | Reference |
| `runtime.py` | – | – | Loads any of the three. Needs Python and NumPy only |

On 20,000 test texts, `runtime.py` gives the same answers as the PyTorch model for all three files. One core of an
Apple M3 handles about 3,000 texts per second. The demo's
[JavaScript version](https://huggingface.co/spaces/SylvainSouche/langid-32-live/blob/main/model.js) reads the 8-bit file, gives the
same answers and handles about 9,000 on one core of a GitHub machine.

## Use

```python
from runtime import load

model = load("a2-int8.safetensors")
model.detect(["Bonjour, je voudrais réserver une table pour deux personnes.",
              "Der Zug hat Verspätung. The train is late, sorry about that."])
# [{'fr': 1.0}, {'en': 1.0, 'de': 1.0}]      (scores rounded)
```

Scores are independent: they do not add up to 1. A language is named when its score is at least 0.5 and at least 0.2
above every language left out. This rule is the same for every language and was not tuned.

| Answer of `detect` | Meaning |
|---|---|
| `fr` | French |
| `en`, `de` | Both languages are in the text |
| `other` | A language outside the 34, or a text with too little evidence, such as a list of names |
| `hr`, `other` | Usually one sentence that is correct in Croatian and also in Bosnian or Serbian |
| `nb\|nn` or `hr\|bos_Latn\|srp_Latn` | One of these close languages, without saying which |

### Croatian, Bosnian and Serbian

Many sentences are correct in two or three of these languages. `detect_close` names each language a text fits,
including eight close languages outside the 34:

```python
model.detect_close(["Sutra ćemo ići na more.",
                    "Tijekom sljedećeg tjedna očekuje se kiša u cijeloj zemlji.",
                    "U toku sledeće nedelje očekuje se kiša u celoj zemlji."])
# [{'hr': 1.0, 'bos_Latn': 1.0, 'srp_Latn': 1.0}, {'hr': 1.0}, {'srp_Latn': 1.0}]
```

The eight are Bosnian, Serbian in Latin script, Galician, Asturian, Aragonese, Occitan, Faroese and Cantonese.
`detect_close` reads each score at 0.5, without the 0.2 lead.

## Objectives

**Better with less.** Large identifiers cover 100 to 2,000 languages. This model covers 34: the 24 official EU languages,
plus Arabic, Catalan, Icelandic, Japanese, Korean, Russian, Turkish, Chinese, and Norwegian Bokmål and Nynorsk as two
languages. On these it aims to be:

1. as accurate as the best general tool on one-language text;
2. able to name every language of a mixed text;
3. able to tell close languages apart, or to say when a sentence fits several;
4. able to answer `other` instead of forcing one of the 34;
5. a few megabytes, without a deep learning framework.

The targets were set in advance and are not changed to suit a result. For detection, false positives, one-language text
and close pairs, a target is never stricter than the best of eight existing tools achieved on that language; these are
marked \*. The definitions are in the
[objectives](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/objectives.md).

## Results

### Targets on the project's test

193,262 texts kept out of training: one-language sentences, joined sentences in 2 to 5 languages, other languages, and
name-only text. Percentages. "Met" is judged on the 8-bit file; full precision gives the same verdicts.

| Target | What it measures | Goal | FP32 | int8 | 3-bit | Met |
|---|---|---:|---:|---:|---:|---|
| Detection, 50 characters or more | Every language found in its own sentences | 99\* | all 34 | all 34 | 33 of 34 | **yes** |
| Detection, under 50 characters | Same, on short text | 95\* | 30 of 34 | 30 of 34 | 30 of 34 | no |
| One-language text | Exactly the right language, nothing wrong added | 98\* | 98.2 | 98.1 | 98.0 | **yes** |
| False positives | Each language named where it is absent, at most | 0.1\* | 24 of 34 | 24 of 34 | 24 of 34 | no |
| Mix of 2: languages found | Share of the languages present that are named | 95 | 93.4 | 93.3 | 93.1 | no |
| Mix of 2: exact | All the languages present, nothing else | 85 | 84.4 | 84.4 | 83.7 | no |
| Mix of 3: languages found | | 90 | 91.4 | 91.3 | 91.2 | **yes** |
| Mix of 4: languages found | | 90 | 88.4 | 88.4 | 88.0 | no |
| Mix of 5: languages found | | 90 | 85.3 | 85.3 | 84.9 | no |
| Close pairs | 11 pairs, such as Czech and Slovak, told apart | 98\* | 10 of 11 | 10 of 11 | 9 of 11 | no |
| Other languages, seen in training | Answered `other` | 95 | 96.9 | 96.9 | 96.9 | **yes** |
| Other languages, never seen | Answered `other` | 80 | 90.2 | 90.3 | 89.9 | **yes** |
| Names inserted in a sentence | Still exactly the right language | 95 | 96.7 | 96.7 | 96.4 | **yes** |
| Name-only text | Nothing named | 95 | 4.3 | 4.1 | 5.1 | no |

**Sentences with two right answers.** "Dobar dan" is Croatian, one of the 34 languages, and also Bosnian and Serbian, which
are `other`. When a [word list](https://github.com/SylvainSouche/langid-32/tree/main/config/word-lists) finds that a sentence
fits both sides, answering `hr` and `other` together is right. This concerns 6,497 of the 193,262 texts, among them 1,100 of
the 2,304 Croatian sentences. The list decides from the text alone, and the language the sentence is filed under must still
be named. This rule was added after a first reading of the results. Accepting only the filed language gives 97.1, 97.1 and
97.0 on one-language text, below the target; no other verdict in the table depends on the rule. The model also learned from
labels made with this list.

The languages behind the missed targets, for the 8-bit file:
- **Short text:** English 94.7, Finnish 93.9, Spanish 89.8, Chinese 94.6.
- **False positives:** Croatian 0.49%, Chinese 0.49%, and between 0.12% and 0.21% for Bokmål, Nynorsk, English, Danish,
  Spanish, Czech, Slovak and Slovenian. `other` is also over, at 1.13%; half of that is name-only text.
- **Close pairs:** Chinese and Japanese, 97.0.

### Croatian, Bosnian and Serbian

16,906 sentences of known language, from the news, FLORES+ and sentences found in several countries. Percentages.

| Target | Goal | FP32 | int8 | 3-bit | Met |
|---|---:|---:|---:|---:|---|
| Shared sentences: every language they fit is named | ≥ 80 | 80.7 | 80.7 | 76.8 | **yes** (not in 3-bit) |
| Own language named, worst case | ≥ 95 | 92.7 | 92.8 | 91.0 | no |
| Ruled-out language named, Serbian side, worst case | ≤ 5 | 32.3 | 32.3 | 31.9 | no |
| Ruled-out language named, Croatian and Bosnian, worst case | ≤ 10 | 27.9 | 27.3 | 29.2 | no |

A plain word list does better on this test: 97.2 on shared sentences, and a ruled-out language named in 6.6% of cases
overall, against 20.3% for the 8-bit model. If you only need to separate these three languages, use the
[list](https://github.com/SylvainSouche/langid-32/tree/main/config/word-lists).

### Compared with other tools

Every tool is read with the same rule, on the same texts. The tools ran on GitHub Actions. Percentages.

| Test | This model, int8 | GlotLID v4 | OpenLID v3 | fastText lid.176 | polyglot-multilabel |
|---|---:|---:|---:|---:|---:|
| One-language text, exact | **97.9** | 97.6 | 95.7 | 91.3 | 97.3 |
| Mix of 2, exact | 88.2 | 0 | 0 | 0 | **91.1** |
| Mix of 5, exact | 42.9 | 0 | 0 | 0 | **66.3** |
| FLORES+, our languages, exact | 98.7 | 98.5 | 98.0 | 93.7 | **98.9** |
| FLORES+, 189 other languages, none of ours named | 95.8 | **99.8** | 98.9 | 92.6 | 91.8 |
| CommonLID, our languages, exact | 89.8 | 91.7 | 86.8 | 91.9 | **93.5** |
| CommonLID, other languages, none of ours named | 90.6 | **96.1** | 94.2 | 87.6 | 85.2 |
| Nordic DSL, exact | 91.2 | 93.2 | 91.4 | 81.3 | **94.4** |

- An added `other` is not counted as an error for any tool in the rows on our own languages.
- The first three rows use an earlier version of the project's test, the one every tool was scored on. The scores differ
  from the table of targets for that reason.
- GlotLID, OpenLID and fastText are built to give one label, so they cannot name a mix. Taking their best label without
  the rule helps them on one-language text: GlotLID then reaches 98.4, against 98.3 for this model in full precision.
- polyglot-multilabel is an XLM-RoBERTa-base transformer, far larger than this model. It has no Nynorsk, so it is scored
  on 33 languages, on slightly fewer texts.
- The texts come from the same sources this model was trained on in the first three rows, which favours it. FLORES+,
  CommonLID and Nordic DSL do not.

#### Small JavaScript tools

TinyLD 1.3.4, ELD 2.1.1 and CLD3 (WebAssembly build), scored on GitHub Actions. Here every tool is read on its single best
answer, because the scores of TinyLD and ELD are not probabilities and the rule above would put them at a disadvantage.
Each cell gives the tool, then this model (int8) on the same texts: those in the languages the tool knows. Percentages.

| One-language text, right answer | TinyLD | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|
| FLORES+ | 96.4 / **99.0** | **99.9** / 98.1 | **99.7** / 98.1 | 98.2 / 98.2 |
| CommonLID | 90.5 / **91.5** | **96.2** / 91.6 | **94.7** / 91.6 | 90.8 / **91.5** |
| Nordic DSL | 82.0 / **92.5** | **93.3** / 92.5 | 92.2 / **92.5** | 89.6 / **92.5** |
| Project's test, earlier version | 94.3 / **98.8** | **99.0** / 98.2 | **98.4** / 98.2 | 95.9 / **98.2** |

| | This model, int8 | TinyLD | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|
| FLORES+, 189 other languages, none of ours named | **95.5** | 72.3 | 62.6 | 64.0 | 86.4 |
| CommonLID, other languages, none of ours named | **89.7** | 67.0 | 58.0 | 61.8 | 80.8 |
| Languages known, of the 34 | **34** | 29 | 31 | 31 | 33 |
| Size | 4.5 MB | 0.6 MB | 4.5 MB | 1.0 MB | 1.1 MB |
| Texts per second in JavaScript, one core | 9,360 | 6,739 | 17,278 | **18,712** | 12,477 |

- **ELD is better at naming one known language, and about twice as fast.** If your texts are always in one of its 60
  languages, it is the better choice. This model is better at saying that a language is not one of its own, and it names
  the languages of a mixed text.
- More than half of the gap to ELD large on FLORES+ is Croatian: ELD has no Bosnian, so it never hesitates between the two.
  On web pages (CommonLID) the gap is spread over many languages.
- Reasons and limits are in the project's
  [comparison](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/landscape.md#small-javascript-tools-2026-12-23).

#### Goals

| Goal against other tools | Result | Met |
|---|---|---|
| One-language text within 0.5 points of the best tool | With the common rule, 97.9 against 97.6 for GlotLID v4; on single best answers, 98.2 against 99.0 for ELD large | no |
| Mixed text at least 20 points above the best tool | Far above the one-label tools, 2.9 points below polyglot-multilabel | no |
| FLORES+: languages detected, 99% on average | 99.5 | **yes** |
| FLORES+: other languages rejected, 90% on average | 95.8 | **yes** |
| 10 MB or less in full precision, 3 MB or less quantised | 16.9 MB; 1.9 MB in 3-bit, 4.5 MB in 8-bit | in part |
| No PyTorch, 1,000 texts per second on one core | NumPy only, about 3,000 | **yes** |

## Why some targets are missed

Each point says what was measured, then what we think it means.

**Croatian false positives.**
- *Measured.* 77% of the false Croatian answers are on Bosnian or Serbian sentences whose words rule Croatian out: the model
  names Croatian in 12% of these. In the other direction, it adds `other` to 18% of the sentences that are Croatian only.
  Croatian sentences are exactly right 87% of the time, against 98.5% for the other 33 languages together.
- *Hypothesis.* Same cause as the next point: the telling word is seen, but does not weigh enough.

**Telling Croatian, Bosnian and Serbian apart.**
- *Measured.* The model names a ruled-out language about three times as often as the word list.
- *Hypothesis.* Often a single word decides. The model averages all the character sequences of a text, so one telling word
  is diluted by everything the three languages share. More than half of the Croatian, Bosnian and Serbian training
  sentences carry several labels, which may also push the model to add a language when in doubt.

**Mixed text.**
- *Measured.* In mixes of 2, the 34 languages are found 95.8% of the time, but `other` only 11%. The less room a language
  takes, the more it is missed: 89% found when it fills less than 30% of the text, 98% when it fills more than half.
- *Hypothesis.* Both come from the design. `other` is mostly computed as "no language scores high", so a clear French
  sentence hides an unknown language next to it. And averaging weakens the shorter part.

**Name-only text.**
- *Measured.* `detect` answers `other` for 68% of name-only texts.
- *Hypothesis.* Same cause: with no high score, `other` is the default answer, so "nothing" is almost out of reach.
  `detect_close` does not have this default and returns nothing for 71% of these texts.

**Chinese false positives.**
- *Measured.* 66% are Lao, a language kept out of training on purpose. Wu and Cantonese account for another 19%.
- *Hypothesis.* The model has never seen the Lao script, and has nothing better to compare it with.

**The other false positives, and short text.**
- *Measured.* For Bokmål, Nynorsk and Danish, 70% of the false answers are on mixed texts.
- *Hypothesis.* Joining short sentences from different languages creates character sequences that resemble a third
  language. Short sentences simply hold less evidence, and close languages share much of it.

**Size in full precision.** The 131,072 embeddings take nearly all of the 16.9 MB. They compress well: 3 bits each cost
0.1 points on one-language text.

## Limits

- **Read `hr` with `other` as one answer.** Do not discard Croatian text because `other` is also present.
- **Do not use the model to decide a person's nationality or origin.** Language does not show it, least of all between
  Croatian, Bosnian and Serbian.
- **Informal text is harder.** On tweets by 245 people, 57% of pieces by Croatian authors are named Croatian, and about
  15 to 19% of pieces get no answer. Taking the most frequent answer per person is right for 210 of 233.
- **Scripts never seen in training can be misread** as one of the 34 languages.
- **Very short text is unreliable:** on the first 20 characters of a sentence, 83.2% are exactly right; on the first 50,
  94.7%.
- **Arabic is one language here.** Spoken varieties of Arabic are named `ar`.

## The model

| | |
|---|---|
| Input | Sequences of 2 to 5 characters, hashed (BLAKE2b) into 131,072 slots |
| Network | Average of 32-number embeddings, one hidden layer of 512, 44 outputs |
| Outputs | 34 languages, 8 close languages, and 2 groups (Bokmål and Nynorsk; Croatian, Bosnian and Serbian) |
| Parameters | 4,233,772 |

## Training data

About 2 million texts, and joined sentences in 2 to 5 languages made afresh at each pass.

- **The [langid-32 dataset](https://huggingface.co/datasets/SylvainSouche/langid-32)**, for the 34 languages and for
  `other`. Its sources and their licences are listed there.
- **[SLIDE](https://github.com/ltgoslo/slide)**, 127,680 sentences labelled with every one of Danish, Bokmål, Nynorsk and
  Swedish they fit (Universal Dependencies, CC BY-SA 4.0; Tatoeba, CC BY 2.0 FR).
- **12,000 sentences found in several of Croatia, Bosnia and Herzegovina, and Serbia**, labelled with each language they
  fit. They are not published.
- **A [word list](https://github.com/SylvainSouche/langid-32/tree/main/config/word-lists)** of 25,962 forms, used to give
  Croatian, Bosnian and Serbian training sentences every language they fit. See
  [shared labels](https://github.com/SylvainSouche/langid-32/blob/main/docs/shared-labels.md).

The project's pipeline can train a model of this kind with the option `[training.shared_labels]`. It will not give exactly
this one: SLIDE and the 12,000 sentences are added separately.

FLORES+, CommonLID, Nordic DSL and the tweets were used for testing only.

## Licence and citation

The model and the code are under the MIT licence. The training texts keep their own licences: see the
[attributions](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/ATTRIBUTION.md).

To cite it, use the project's
[CITATION.cff](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/CITATION.cff). To have a text removed,
see [notice and takedown](https://github.com/SylvainSouche/langid-32/blob/main/docs/notice-and-takedown.md).
