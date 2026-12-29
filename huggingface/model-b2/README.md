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

# langid-32 B2

The most accurate langid-32 model. It identifies 34 languages, names every language of a mixed text, and answers `other` for a
language outside the 34. 3.3 MB in 8 bits; it needs only Python and NumPy, and runs faster with ONNX Runtime.

- **Dataset:** [langid-32](https://huggingface.co/datasets/SylvainSouche/langid-32), where the texts, their sources and their labels are described.
- **Demo:** [try it in your browser](https://huggingface.co/spaces/SylvainSouche/langid-32-live), and choose B2 in the list. Your text stays on your
  computer.
- **Faster model:** [langid-32 A2](https://huggingface.co/SylvainSouche/langid-32-a2), for texts in one language.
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
| Reads | The first 512 bytes of the text (UTF-8), in order |
| Network | Transformer encoder: 6 layers, width 224, 7 heads |
| Scores | 45: the 34 languages, 8 close languages outside them, `other`, and 2 groups (Bokmål and Nynorsk; Croatian, Bosnian and Serbian) |
| Parameters | 3,210,189 |
| Trained on | About 2 million texts, and mixes of 2 to 5 languages made from them |

The training texts are the [langid-32 dataset](https://huggingface.co/datasets/SylvainSouche/langid-32), plus two sets that are not part of it:
[SLIDE](https://github.com/ltgoslo/slide) (127,680 Danish, Norwegian and Swedish sentences; Universal Dependencies, CC BY-SA 4.0, and
Tatoeba, CC BY 2.0 FR), and 12,000 unpublished sentences found in several of Croatia, Bosnia and Herzegovina, and Serbia.

Training stopped after 14 passes over the data, when the graphics driver was replaced, and continued from the saved weights at the same
learning rate. The same recipe run without a break will give slightly different weights.

### A1, A2 and B2

The project makes three models from the same kind of data. A2 and B2 are published.

| | A1 | A2 | **B2** |
|---|---:|---:|---:|
| How it works | Counts groups of characters | Embeds groups of characters | Small Transformer, reads bytes in order |
| Size, 8 bits | 2.4 MB | 4.5 MB | **3.3 MB** |
| Texts per second, one thread | 3,089 | 2,670 | **166** (ONNX) |
| Text in one language, exactly right | 94.4 | 98.1 | **98.9** |
| Mix of 2 languages, exactly right | 80.0 | 84.4 | **95.3** |
| First 20 characters, exactly right | 65.7 | 83.2 | **82.6** |
| Targets met, of 124 | 72 | 103 | **116** |

Choose B2 for mixed text and for the best accuracy, A2 for speed: it is about 16 times faster and close to B2 on text in one language.
A1 was trained without the shared Croatian, Bosnian and Serbian labels. More in the
[comparison of the three](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/results.md).

## Results against the objectives

**The model does not meet every target.** Measured on 193,262 texts kept out of training, with the 8-bit file. Percentages.

| Target | Goal | Result | Met |
|---|---:|---:|---|
| Each language detected, 50 characters or more | 99\* | 34 of 34 languages | **yes** |
| Each language detected, under 50 characters | 95\* | 31 of 34 languages | no |
| Text in one language, exactly right | 98\* | 98.9 | **yes** |
| False positives, each language and `other` | 0.1\* | 31 of 35 | no |
| Mix of 2: languages found | 95 | 98.1 | **yes** |
| Mix of 2: exactly right | 85 | 95.3 | **yes** |
| Mix of 3: languages found | 90 | 98.2 | **yes** |
| Mix of 4: languages found | 90 | 98.2 | **yes** |
| Mix of 5: languages found | 90 | 97.8 | **yes** |
| Close pairs told apart, such as Czech and Slovak | 98\* | 11 of 11 pairs | **yes** |
| `other` answered, languages seen in training | 95 | 98.2 | **yes** |
| `other` answered, languages never seen | 80 | 98.6 | **yes** |
| Names added to a sentence, still exactly right | 95 | 96.5 | **yes** |
| Text made of names only, nothing named | 95 | 88.2 | no |

\* Never stricter than the best of eight existing tools on that language.

The 8-bit ONNX file meets 115 targets and full precision 115: both also miss false positives for Slovenian, at the limit. The 4-bit file
meets 112: it loses a little on short text and on Bokmål.

**A sentence can have two right answers.** Many Croatian sentences are also correct Bosnian or Serbian, which are `other`.
Naming both then counts as right ([how these sentences are recognised](https://huggingface.co/datasets/SylvainSouche/langid-32#sentences-valid-in-several-languages)).
Without this rule, text in one language is at 97.8, below its target.

**Croatian, Bosnian and Serbian** have their own test, of 16,906 sentences:

| Target | Goal | Result | Met |
|---|---:|---:|---|
| Shared sentences: every language they fit is named | ≥ 80 | 91.9 | **yes** |
| Own language named, worst case | ≥ 95 | 95.0 | no, by less than 0.1 |
| Ruled-out language named, Serbian side, worst case | ≤ 5 | 17.7 | no |
| Ruled-out language named, Croatian and Bosnian, worst case | ≤ 10 | 24.7 | no |

A plain [word list](https://github.com/SylvainSouche/langid-32/tree/main/config/word-lists) does better on this test. Use it if you only need to separate these three languages.

### Why some targets are missed

What was measured, then what we think explains it.

| Weakness | Measured | Likely reason |
|---|---|---|
| Croatian, Bosnian, Serbian | 83% of false Croatian answers are on Bosnian or Serbian sentences that a word rules out | The three share most of their words; the model learned few of the rare telling ones |
| `other` answered on our languages | 86% of the cases are Croatian sentences | The same confusion, seen from the other side |
| Text made of names only | 4.5% are answered `other`, 3.3% Hungarian | A name looks like a word of the language it comes from |
| Short text | English, Finnish and Spanish are under their target; most of the misses are answered nothing or `other` | Too little evidence |

## Benchmark

Every tool ran on GitHub, on the same texts. All figures, with one page per tool, are on the
[results page](https://github.com/SylvainSouche/langid-32/tree/benchmark-results), and what they show is discussed in
[existing identifiers](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/landscape.md). Percentages, 8-bit file.

**Large identifiers**, all read with the same rule:

| Test | B2, all 34 languages | GlotLID v4 | OpenLID v3 | fastText lid.176 | polyglot-multilabel |
|---|---:|---:|---:|---:|---:|
| Text in one language, exactly right† | 98.9 | 97.6 | 95.7 | 91.3 | 97.3 (98.9) |
| Mix of 2, exactly right† | 95.8 | 0 | 0 | 0 | 91.1 (95.9) |
| Mix of 5, exactly right† | 88.6 | 0 | 0 | 0 | 66.3 (89.2) |
| FLORES+, our languages, exactly right | 99.1 | 98.5 | 98.0 | 93.7 | 98.8 (99.2) |
| FLORES+, other languages, none of ours named | 97.6 | **99.8** | **98.9** | 92.6 | 91.8 (97.6) |
| CommonLID, our languages, exactly right | 90.1 | **91.7** | 86.8 | **91.9** | **93.5** (90.1) |
| CommonLID, other languages, none of ours named | 92.7 | **96.1** | **94.2** | 87.6 | 85.2 (92.8) |
| Nordic DSL, exactly right | 92.1 | **93.2** | 91.4 | 81.2 | **94.4** (91.6) |

**Figures in parentheses:** polyglot-multilabel does not support Nynorsk, so it is only scored on texts in the 33 other languages. The
figure in parentheses is B2 restricted to those same 33 languages, on the same texts. The other tools support all 34, so they compare
directly with the B2 column. **Bold**: the tool does better than B2 on the same texts.

GlotLID, OpenLID and fastText are built to give one language, so they cannot name a mix. An added
`other` is not counted as an error, for any tool, on our own languages.

**Small JavaScript tools**, each read on its single best answer:

| Text in one language, right answer | B2, all 34 languages | TinyLD | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|
| FLORES+ | 98.4 | 96.4 (99.3) | **99.9** (98.3) | **99.7** (98.3) | 98.2 (98.4) |
| CommonLID, web pages | 90.8 | 90.5 (90.8) | **96.2** (90.8) | **94.7** (90.8) | 90.8 (90.8) |
| Nordic DSL | 93.0 | 82.0 (92.4) | **93.3** (92.4) | 92.2 (92.4) | 89.6 (92.4) |
| Project's test† | 98.6 | 94.3 (99.2) | **99.0** (98.5) | 98.4 (98.5) | 95.9 (98.6) |

**Figures in parentheses:** each tool is only scored on texts in the languages it supports. The figure in parentheses is B2
restricted to those same languages, on the same texts, so it is the one to compare with the tool. It changes from one tool to the next
because their languages differ: TinyLD supports 29 of the 34 (not Catalan, Croatian, Maltese, Nynorsk or Slovenian), ELD 31 (not
Irish, Maltese or Nynorsk) and CLD3 33 (not Nynorsk). **Bold**: the tool does better than B2 on the same texts.

| | B2 | TinyLD | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|
| FLORES+, 189 other languages, none of ours named | **98.1** | 72.3 | 62.6 | 64.0 | 86.4 |
| Languages known, of the 34 | **34** | 29 | 31 | 31 | 33 |
| Size | 3.3 MB | 0.6 MB | 4.5 MB | 1.0 MB | 1.1 MB |

These tools read thousands of texts per second. B2 is far slower: 166 with ONNX Runtime, on one thread.

† An earlier version of the project's test. It comes from the same sources as the training texts, which favours B2.

**In short:** B2 is the best of these tools at naming the languages of a mix. For text always in one language that ELD knows, ELD is
better and much faster. On web pages, several tools do better than B2.

| Goal against other tools | Result | Met |
|---|---|---|
| Text in one language within 0.5 points of the best tool | 0.52 points below ELD large† (98.5 against 99.0), on best answers, in the 31 languages it supports | no |
| Mixed text at least 20 points above the best tool | 4.8 points above polyglot-multilabel†, in the 33 languages it supports | no |
| FLORES+: our languages detected, 99% on average | 99.5 | **yes** |
| FLORES+: other languages refused, 90% on average | 97.6 | **yes** |
| 10 MB in full precision, 3 MB compressed | 12.8 MB; 3.3 MB in 8 bits, 1.7 MB in 4 bits | in part |
| No PyTorch, 1,000 texts per second on one core | No PyTorch; 166 with ONNX Runtime, less with NumPy | no |

## How to use it

| File | Size | When to use it |
|---|---:|---|
| `b2-int8.safetensors` | 3.3 MB | **Default.** Python and NumPy only |
| `b2-int8.onnx` | 3.7 MB | About 9 times faster, with ONNX Runtime |
| `b2-int4.safetensors` | 1.7 MB | When size matters most |
| `b2-fp32.safetensors`, `b2-fp32.onnx` | 12.8 and 13.3 MB | Full precision, for reference |
| `b2-pytorch.pt` | 12.9 MB | To continue training, with the project's code |
| `runtime.py` | – | Reads any of the `.safetensors` and `.onnx` files |

Request access on this page, download `runtime.py` and one model file, then:

```python
from runtime import load

model = load("b2-int8.safetensors")          # or "b2-int8.onnx", after pip install onnxruntime
model.detect(["Bonjour, je voudrais réserver une table pour deux personnes.",
              "Der Zug hat Verspätung. The train is late, sorry about that.",
              "Der Zug hat Verspätung. Ninaomba kikombe cha chai, tafadhali.",
              "Maria Schmidt, Paolo Rossi, 14:30"])
# [{'fr': 1.0}, {'en': 1.0, 'de': 1.0}, {'de': 1.0, 'other': 1.0}, {}]      (scores rounded; the third text ends in Swahili)
```

Each language has its own score, so scores do not add up to 1. A language is named when its score is at least 0.5, and at least 0.2
above every language left out.

| Answer | Meaning |
|---|---|
| `fr` | French |
| `en`, `de` | Both languages are in the text |
| `other` | A language outside the 34 |
| nothing | No evidence of a language, such as a list of names |
| `hr`, `other` | Usually one sentence, correct in Croatian and also in Bosnian or Serbian. Do not discard it as "not Croatian" |
| `nb\|nn` or `hr\|bos_Latn\|srp_Latn` | One of these close languages, without saying which |

`detect_close` also names eight close languages outside the 34: Bosnian, Serbian in Latin script, Galician, Asturian, Aragonese,
Occitan, Faroese and Cantonese. It names every score of 0.5 or more.

```python
model.detect_close(["Sutra ćemo ići na more.",
                    "Tijekom sljedećeg tjedna očekuje se kiša u cijeloj zemlji.",
                    "U toku sledeće nedelje očekuje se kiša u celoj zemlji."])
# [{'hr': 0.99, 'bos_Latn': 1.0, 'srp_Latn': 1.0}, {'hr': 1.0}, {'srp_Latn': 1.0}]
```

In PyTorch, with the [project](https://github.com/SylvainSouche/langid-32) installed:

```python
from langid32.training.inference import LanguageIdentifier
model = LanguageIdentifier("b2-pytorch.pt")
```

**Before relying on it:**

- **Never use it to decide a person's nationality or origin.** Language does not show it.
- Very short text is unreliable: 82.6% exactly right on the first 20 characters of a sentence, 95.1% on the first 50.
- It only reads the first 512 bytes: about 500 letters in Latin script, 170 characters in Chinese. A language that starts later is not seen.
- Close languages outside the 34 are often taken for one of ours in very short text: 13% of the time at 10 to 40 characters.
- Spoken varieties of Arabic are all named `ar`.

## Licence and citation

The model and the code are under the MIT licence. The training texts keep their own licences: see the
[attributions](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/ATTRIBUTION.md). To cite the project, use its
[CITATION.cff](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/CITATION.cff). To have a text removed, see
[notice and takedown](https://github.com/SylvainSouche/langid-32/blob/main/docs/notice-and-takedown.md).
