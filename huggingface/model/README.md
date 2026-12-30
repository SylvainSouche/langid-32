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

A small model that identifies 34 languages. It can name several languages in one text, answers `other` for a language
outside the 34, and needs only Python and NumPy.

- **Dataset:** [langid-32](https://huggingface.co/datasets/SylvainSouche/langid-32), where the texts, their sources and their labels are described.
- **Demo:** [try it in your browser](https://huggingface.co/spaces/SylvainSouche/langid-32-live). Your text stays on your
  computer. Sign in to Hugging Face first: access is on request, and granted at once.
- **Code:** [GitHub project](https://github.com/SylvainSouche/langid-32).

## Objective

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

**For the models, the aim is to do better with less.** Large identifiers cover 100 to 2,000 languages. This one covers the 24
official EU languages, plus Arabic, Catalan, Icelandic, Japanese, Korean, Russian, Turkish, Chinese, and Norwegian Bokmål
and Nynorsk as two languages. On these it should:

1. be as accurate as the best general tool on text in one language;
2. name every language of a mixed text;
3. tell close languages apart, or say when a sentence fits several;
4. answer `other` rather than force one of the 34;
5. take a few megabytes, without a deep learning framework.

The [targets](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/objectives.md) were set in advance and are not changed to suit a result.

## The model

| | |
|---|---|
| Reads | Groups of 2 to 5 characters, hashed into 131,072 slots |
| Network | Average of 32-number embeddings, then one hidden layer of 512 |
| Scores | 44: the 34 languages, 8 close languages outside them, and 2 groups (Bokmål and Nynorsk; Croatian, Bosnian and Serbian) |
| Parameters | 4,233,772 |
| Trained on | About 2 million texts, and mixes of 2 to 5 languages made from them |

The training texts are the [langid-32 dataset](https://huggingface.co/datasets/SylvainSouche/langid-32), plus two sets that are not part of it:
[SLIDE](https://github.com/ltgoslo/slide) (127,680 Danish, Norwegian and Swedish sentences; Universal Dependencies, CC BY-SA 4.0, and
Tatoeba, CC BY 2.0 FR), and 12,000 unpublished sentences found in several of Croatia, Bosnia and Herzegovina, and Serbia.

### A1, A2 and B2

The project makes three models from the same kind of data. A2 is the middle one. [B2](https://huggingface.co/SylvainSouche/langid-32-b2) is published too.

| | A1 | **A2** | B2 |
|---|---:|---:|---:|
| How it works | Counts groups of characters | Embeds groups of characters | Small Transformer, reads bytes in order |
| Size, 8 bits | 2.4 MB | **4.5 MB** | 3.3 MB |
| Texts per second, one thread | 3,089 | **2,670** | 166 |
| Text in one language, exactly right | 94.4 | **98.1** | 98.9 |
| Mix of 2 languages, exactly right | 80.0 | **84.4** | 95.3 |
| First 20 characters, exactly right | 65.7 | **83.2** | 82.6 |
| Targets met, of 124 | 72 | **103** | 116 |

A2 comes close to B2 on text in one language and is about 16 times faster. B2 is much better on mixes of
short sentences, because it sees the order of the text; A2 is better on [mixes of long ones](#mixes-of-long-sentences).
More in the [comparison of the three](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/results.md).

## Results against the objectives

**The model does not meet every target.** Measured on 193,262 texts kept out of training, with the 8-bit file. Percentages.

| Target | Goal | Result | Met |
|---|---:|---:|---|
| Each language detected, 50 characters or more | 99\* | 34 of 34 languages | **yes** |
| Each language detected, under 50 characters | 95\* | 30 of 34 languages | no |
| Text in one language, exactly right | 98\* | 98.1 | **yes** |
| False positives, each language and `other` | 0.1\* | 24 of 35 | no |
| Mix of 2: languages found | 95 | 93.3 | no |
| Mix of 2: exactly right | 85 | 84.4 | no |
| Mix of 3: languages found | 90 | 91.3 | **yes** |
| Mix of 4: languages found | 90 | 88.4 | no |
| Mix of 5: languages found | 90 | 85.3 | no |
| Close pairs told apart, such as Czech and Slovak | 98\* | 10 of 11 pairs | no |
| `other` answered, languages seen in training | 95 | 96.9 | **yes** |
| `other` answered, languages never seen | 80 | 90.3 | **yes** |
| Names added to a sentence, still exactly right | 95 | 96.7 | **yes** |
| Text made of names only, nothing named | 95 | 4.1 | no |

\* Never stricter than the best of eight existing tools on that language.

Full precision gives the same verdicts. The 3-bit file also misses the first target, by one language, and a second close pair.

**A sentence can have two right answers.** Many Croatian sentences are also correct Bosnian or Serbian, which are `other`.
Naming both then counts as right ([how these sentences are recognised](https://huggingface.co/datasets/SylvainSouche/langid-32#sentences-valid-in-several-languages)).
This rule was added after a first reading of the results. Without it, text in one language is at 97.1, below its target; no other verdict changes.

**Croatian, Bosnian and Serbian** have their own test, of 16,906 sentences:

| Target | Goal | Result | Met |
|---|---:|---:|---|
| Shared sentences: every language they fit is named | ≥ 80 | 80.7 | **yes** (3-bit: 76.8, no) |
| Own language named, worst case | ≥ 95 | 92.8 | no |
| Ruled-out language named, Serbian side, worst case | ≤ 5 | 32.3 | no |
| Ruled-out language named, Croatian and Bosnian, worst case | ≤ 10 | 27.3 | no |

A plain [word list](https://github.com/SylvainSouche/langid-32/tree/main/config/word-lists) does better on this test. Use it if you only need to separate these three languages.

### Mixes of long sentences

The mixes of the test above are made of short sentences, up to 80 bytes each: about 75 letters in Latin script,
40 in Cyrillic or Greek, 26 characters in Chinese.
Mixes of 2 of our languages, built from test sentences of 20 to 200 characters:

| Total length of the mix | Exactly right |
|---|---:|
| Under 100 characters | 82.7 |
| 100 to 150 | 86.2 |
| 150 to 200 | 86.0 |
| 200 to 300 | 88.0 |
| 300 or more | 97.5 |

**A2 keeps its level on longer sentences.** B2 does better under 150 characters, then falls to 76.5 between 200 and 300.

### The 8 close languages

The model also scores 8 languages outside the 34. `detect` answers `other` for them; `detect_close` names them. The targets above do not
cover them, so they are measured here with the same rule: a score of at least 0.5, and at least 0.2 above every language left out. The
table gives how often each is named, in percent; "exactly right" means that it is named and nothing wrong is added.

| Language | 50 characters or more | Under 50 | Exactly right | FLORES+ | In a mix of 2 |
|---|---:|---:|---:|---:|---:|
| Aragonese | 97.7 | 92.3 | 96.6 | 96.0 | 31.7 |
| Asturian | 98.2 | 88.7 | 96.5 | 99.0 | 23.3 |
| Bosnian | 93.2 | 95.8 | 74.8 | 95.5 | 21.0 |
| Cantonese | 92.7 | 90.2 | 90.5 | 78.5 | 17.0 |
| Faroese | 98.9 | 93.2 | 94.7 | 99.5 | 30.7 |
| Galician | 99.3 | 89.1 | 96.4 | 97.0 | 26.0 |
| Occitan | 99.5 | 90.8 | 97.5 | 99.5 | 34.3 |
| Serbian, Latin script | 98.9 | 98.8 | 90.2 | 91.0 | 17.7 |

- **Alone in a text**, two of the 8 reach the goal of the 34 languages, 99%, on 50 characters or more, and all are above 92%. Bosnian is often
  named together with, or taken for, Croatian or Serbian that a word rules out.
- **In a mix, they are often missed.** Each mix is one sentence in this language and one in another of ours. The 34 languages are found
  94% of the time in the same test. The scores of these 8 were not trained on mixes.
- **Web pages are harder.** On CommonLID: Occitan 89.0, Aragonese 82.4, Cantonese 43.0. Cantonese is often read as Chinese there.

FLORES+ has 200 sentences per language, written independently of our sources. Its Serbian is in Cyrillic, converted here to Latin script.

### Why some targets are missed

What was measured, then what we think explains it.

| Weakness | Measured | Likely reason |
|---|---|---|
| Croatian, Bosnian, Serbian | 77% of false Croatian answers are on Bosnian or Serbian sentences that a word rules out | The model averages the whole text, so one telling word weighs little |
| Mixed text | A language is found 89% of the time when it fills under 30% of the text, 98% above half | The same averaging weakens the shorter part |
| `other` inside a mix | Found 11% of the time in mixes of 2 | `other` mostly means "no language scores high", so a clear language hides it |
| Text made of names only | 68% are answered `other` | With no high score, `other` is the default answer |
| Chinese false positives | 66% are Lao, a language kept out of training | The model never saw this script |
| Chinese in traditional characters | Best answer right for 88.5% on FLORES+, against 97.2% in simplified | Often taken for Cantonese |
| Short text | English, Finnish, Spanish and Chinese are under their target | Less evidence, much of it shared with close languages |

## Benchmark

Every tool ran on GitHub, on the same texts. All figures, with one page per tool, are on the
[results page](https://github.com/SylvainSouche/langid-32/tree/benchmark-results), and what they show is discussed in
[existing identifiers](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/landscape.md). Percentages, 8-bit file.

**Large identifiers**, all read with the same rule:

| Test | A2, all 34 languages | GlotLID v4 | OpenLID v3 | fastText lid.176 | polyglot-multilabel |
|---|---:|---:|---:|---:|---:|
| Text in one language, exactly right† | 98.0 | 97.6 | 95.7 | 91.3 | 97.3 (98.1) |
| Mix of 2, exactly right† | 88.2 | 0 | 0 | 0 | **91.1** (88.7) |
| Mix of 5, exactly right† | 42.9 | 0 | 0 | 0 | **66.3** (43.6) |
| FLORES+, our languages, exactly right | 98.7 | 98.5 | 98.0 | 93.7 | 98.8 (98.9) |
| FLORES+, other languages, none of ours named | 95.3 | **99.8** | **98.9** | 92.6 | 91.8 (95.3) |
| CommonLID, our languages, exactly right | 90.2 | **91.7** | 86.8 | **91.9** | **93.5** (90.3) |
| CommonLID, other languages, none of ours named | 89.8 | **96.1** | **94.2** | 87.6 | 85.2 (89.9) |
| Nordic DSL, exactly right | 91.6 | **93.2** | 91.4 | 81.2 | **94.4** (91.3) |

**Figures in parentheses:** polyglot-multilabel does not support Nynorsk, so it is only scored on texts in the 33 other languages. The
figure in parentheses is A2 restricted to those same 33 languages, on the same texts. The other tools support all 34, so they compare
directly with the A2 column. **Bold**: the tool does better than A2 on the same texts.

GlotLID, OpenLID and fastText are built to give one language, so they cannot name a mix. On its single best answer, GlotLID reaches
98.4 on text in one language. polyglot-multilabel is a far larger Transformer. An added
`other` is not counted as an error, for any tool, on our own languages.

**Small JavaScript tools**, each read on its single best answer:

| Text in one language, right answer | A2, all 34 languages | TinyLD | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|
| FLORES+ | 98.2 | 96.4 (99.0) | **99.9** (98.1) | **99.7** (98.1) | 98.2 (98.2) |
| CommonLID, web pages | 91.5 | 90.5 (91.5) | **96.2** (91.6) | **94.7** (91.6) | 90.8 (91.5) |
| Nordic DSL | 93.1 | 82.0 (92.5) | **93.3** (92.5) | 92.2 (92.5) | 89.6 (92.5) |
| Project's test† | 98.3 | 94.3 (98.8) | **99.0** (98.2) | **98.4** (98.2) | 95.9 (98.2) |

**Figures in parentheses:** each tool is only scored on texts in the languages it supports. The figure in parentheses is A2
restricted to those same languages, on the same texts, so it is the one to compare with the tool. It changes from one tool to the next
because their languages differ: TinyLD supports 29 of the 34 (not Catalan, Croatian, Maltese, Nynorsk or Slovenian), ELD 31 (not
Irish, Maltese or Nynorsk) and CLD3 33 (not Nynorsk). **Bold**: the tool does better than A2 on the same texts.

| | A2 | TinyLD | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|
| FLORES+, 189 other languages, none of ours named | **95.5** | 72.3 | 62.6 | 64.0 | 86.4 |
| Languages known, of the 34 | **34** | 29 | 31 | 31 | 33 |
| Size | 4.5 MB | 0.6 MB | 4.5 MB | 1.0 MB | 1.1 MB |
| Texts per second in JavaScript, one core | 9,360 | 6,739 | 17,278 | **18,712** | 12,477 |

† An earlier version of the project's test. It comes from the same sources as the training texts, which favours A2.

**In short:** for text always in one language that ELD knows, ELD is better and faster. A2 is better than the small tools at refusing other
languages, and it names the languages of a mix.

| Goal against other tools | Result | Met |
|---|---|---|
| Text in one language within 0.5 points of the best tool | 98.2 against 99.0 for ELD large†, on best answers, in the 31 languages it supports | no |
| Mixed text at least 20 points above the best tool | 2.4 points below polyglot-multilabel†, in the 33 languages it supports | no |
| FLORES+: our languages detected, 99% on average | 99.5 | **yes** |
| FLORES+: other languages refused, 90% on average | 95.3 | **yes** |
| 10 MB in full precision, 3 MB compressed | 16.9 MB; 4.5 MB in 8 bits, 1.9 MB in 3 bits | in part |
| No PyTorch, 1,000 texts per second on one core | NumPy only; 2,670 | **yes** |

## How to use it

| File | Size | When to use it |
|---|---:|---|
| `a2-int8.safetensors` | 4.5 MB | **Default.** Within 0.3 points of full precision on every target |
| `a2-3bit.safetensors` | 1.9 MB | When size matters most |
| `a2-fp32.safetensors` | 16.9 MB | Full precision, for reference |
| `runtime.py` | – | Reads any of the three |

Request access on this page, download `runtime.py` and one model file, then:

```python
from runtime import load

model = load("a2-int8.safetensors")
model.detect(["Bonjour, je voudrais réserver une table pour deux personnes.",
              "Der Zug hat Verspätung. The train is late, sorry about that."])
# [{'fr': 1.0}, {'en': 1.0, 'de': 1.0}]      (scores rounded)
```

Each language has its own score, so scores do not add up to 1. A language is named when its score is at least 0.5, and at least 0.2
above every language left out.

| Answer | Meaning |
|---|---|
| `fr` | French |
| `en`, `de` | Both languages are in the text |
| `other` | A language outside the 34, or too little evidence, such as a list of names |
| `hr`, `other` | Usually one sentence, correct in Croatian and also in Bosnian or Serbian. Do not discard it as "not Croatian" |
| `nb\|nn` or `hr\|bos_Latn\|srp_Latn` | One of these close languages, without saying which |

`detect_close` also names eight close languages outside the 34: Bosnian, Serbian in Latin script, Galician, Asturian, Aragonese,
Occitan, Faroese and Cantonese. It names every score of 0.5 or more.

```python
model.detect_close(["Sutra ćemo ići na more.",
                    "Tijekom sljedećeg tjedna očekuje se kiša u cijeloj zemlji.",
                    "U toku sledeće nedelje očekuje se kiša u celoj zemlji."])
# [{'hr': 1.0, 'bos_Latn': 1.0, 'srp_Latn': 1.0}, {'hr': 1.0}, {'srp_Latn': 1.0}]
```

### Longer texts

A2 reads a text of any length in one call. That is best for a text in one language. But the longer the text, the less a short passage in
another language counts, and `detect` does not say where it is. [`split_languages`](https://github.com/SylvainSouche/langid-32/blob/main/docs/split-languages.md) finds where each language is. It uses A2 to find the changes and, if you have it,
[B2](https://huggingface.co/SylvainSouche/langid-32-b2) to name the pieces:

```sh
pip install numpy onnxruntime "git+https://github.com/SylvainSouche/langid-32"
```

```python
from langid32.runtime import load
from langid32.segment import split_languages

a2, b2 = load("a2-int8.safetensors"), load("b2-int8.onnx")
split_languages("Il m'a dit: see you tomorrow at the office, puis il est parti sans attendre ma réponse.", a2, b2)
# [("Il m'a dit: ", 'fr', 0.93), ('see you tomorrow at the office, ', 'en', 0.93),
#  ('puis il est parti sans attendre ma réponse.', 'fr', 1.0)]
```

`split_languages(text, a2)` works with A2 alone, about ten times faster. Exactly right, in percent, on texts joined from test sentences in 33
languages (without Croatian), with the 8-bit files:

| Text | A2, one call | `split_languages`, A2 | `split_languages`, A2 + B2 |
|---|---:|---:|---:|
| 2 languages, 200 characters or more, within 512 bytes | 89.4 | 90.0 | **94.8** |
| A second language that starts after 512 bytes | 17.7 | 76.7 | **84.7** |
| One language, 8 sentences | **100.0** | 78.5 | 88.2 |
| 2 to 4 languages, without punctuation between the sentences | – | 77.3 | **84.0** |
| 5 to 8 foreign words inside a sentence | – | 78.7 | **80.7** |

In the last two rows, the languages must also be in the right order. Each sentence is one more chance of a mistake, as the third row shows. Two or three foreign words inside a sentence are
mostly missed.

**Before relying on it:**

- **Never use it to decide a person's nationality or origin.** Language does not show it.
- In a long text, a short passage in another language is often missed: use [`split_languages`](#longer-texts).
- Very short text is unreliable: 83.2% exactly right on the first 20 characters of a sentence, 94.7% on the first 50.
- Informal text is harder. On tweets, 57% of pieces by Croatian authors are named Croatian.
- A script never seen in training can be taken for one of the 34 languages.
- Spoken varieties of Arabic are all named `ar`.

## Licence and citation

The model and the code are under the MIT licence. The training texts keep their own licences: see the
[attributions](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/ATTRIBUTION.md). To cite the project, use its
[CITATION.cff](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/CITATION.cff). To have a text removed, see
[notice and takedown](https://github.com/SylvainSouche/langid-32/blob/main/docs/notice-and-takedown.md).
