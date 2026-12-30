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

The most accurate langid-32 model. It identifies 34 languages, names the languages of a text that mixes short sentences, and answers
`other` for a language outside the 34. It can also name 8 close languages, such as Galician. 3.3 MB
in 8 bits; it needs only Python and NumPy, and runs faster with ONNX Runtime.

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

## Process

The same steps produce the dataset and the models:

1. **Collect** text in each language from open sources, with their licences.
2. **Curate:** remove duplicates and sentences in the wrong language, filter personal data, and balance the sources.
3. **Split by document**, 80% for training, 10% for validation and 10% for the test, so that no document is on two sides.
4. **Train** on the first part, and choose the version to keep on the second.
5. **Compress and export** the weights.
6. **Evaluate** on the test, with fixed criteria and one fixed decision rule: a language is named when its score is at least 0.5, and at
   least 0.2 above every language left out.
7. **Compare** with other tools on the same texts and with the same rule.

## Method

| | |
|---|---|
| Reads | The bytes of the text (UTF-8), in order, without a vocabulary: up to 512 per call. [Longer text](#longer-texts) is read sentence by sentence |
| Network | Transformer encoder: 6 layers, width 224, 7 heads |
| Scores | 45: the 34 languages, 8 close languages outside them, `other`, and 2 groups (Bokmål and Nynorsk; Croatian, Bosnian and Serbian) |
| Parameters | 3,210,189, trained from nothing for this task |
| Loss | Binary cross-entropy, separately for each score |

- **Independent scores:** a text in French and English can score high on both.
- **Mixes:** 30% of the texts of each pass join sentences in 2 to 5 languages. They are made afresh each time, from sentences of 80 bytes at most.
- **Sentences valid in several languages:** Croatian, Bosnian and Serbian sentences are labelled with
  [every language they fit](https://github.com/SylvainSouche/langid-32/blob/main/docs/shared-labels.md), according to a word list.
- **Two stages:** the first keeps the pass with the best macro-F1 on validation. The second, at a low learning rate, keeps the pass that best
  separates close languages.

The [design page](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/design.md) gives the reasons and the references. Training
again with the same data and settings gives slightly different weights.

## Data

| Set | Content | Published |
|---|---|---|
| [langid-32](https://huggingface.co/datasets/SylvainSouche/langid-32) | The 34 languages, and sentences in other languages for `other` | yes |
| [SLIDE](https://github.com/ltgoslo/slide) | 127,680 Danish, Norwegian and Swedish sentences, from Universal Dependencies (CC BY-SA 4.0) and Tatoeba (CC BY 2.0 FR) | by its authors |
| Shared sentences | 12,000 sentences found in several of Croatia, Bosnia and Herzegovina, and Serbia | no |

Each pass reads about 2.3 million texts, mixes included. The sources, the filters and the labels are described on the dataset page.
`langid32 train` uses the published dataset only; the other two sets have to be added to it to train on the same data.

## Tools

All are in the [GitHub project](https://github.com/SylvainSouche/langid-32), under the MIT licence.

| To | Use |
|---|---|
| Build the dataset | `langid32 dataset build` ([guide](https://github.com/SylvainSouche/langid-32/blob/main/docs/routes.md)) |
| Train | `langid32 train b2-shared` ([settings](https://github.com/SylvainSouche/langid-32/blob/main/config/models.toml), [steps](https://github.com/SylvainSouche/langid-32/blob/main/docs/training-pipeline.md)) |
| Compress and export | `training/quantize_checkpoint.py`, `training/export_model.py`, `training/export_formats.py` |
| Check the targets | `evaluation/evaluate_model.py` ([criteria](https://github.com/SylvainSouche/langid-32/blob/main/docs/evaluation-policy.md)) |
| Compare with other tools | `evaluation/benchmark.py`, on GitHub Actions ([guide](https://github.com/SylvainSouche/langid-32/blob/main/evaluation/README.md)) |

## Results

**Every B2 figure on this page was measured on the weights published here**, with `b2-int8.safetensors` or the same 8-bit weights in the project's
code, unless another file is named. The project ran all the tests itself:

| Test | Made by | Texts |
|---|---|---|
| Project's test and mixes | this project | From the same sources as the training texts, but from other documents |
| Croatian, Bosnian and Serbian test | this project | Translations of the same news (SETimes) and of FLORES+ |
| [FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus), [CommonLID](https://huggingface.co/datasets/commoncrawl/CommonLID), [Nordic DSL](https://huggingface.co/datasets/strombergnlp/nordic_langid) | others | Public, and independent of this project |

### Against the objectives

**The model does not meet every target.** Measured on 193,262 texts kept out of training, with the 8-bit file. Percentages.

| Target | Goal | Result | Met |
|---|---:|---:|---|
| Each language detected, 50 characters or more | 99\* | 34 of 34 languages | **yes** |
| Each language detected, under 50 characters | 95\* | 31 of 34 languages | no |
| Text in one language, exactly right | 98\* | 98.9 | **yes** |
| Macro-F1 | – | 98.3 | no target |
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

**The mixes of this test are made of short sentences**, up to 80 bytes each: about 75 letters in Latin script,
40 in Cyrillic or Greek, 26 characters in Chinese.
On mixes of longer sentences read in one call, B2 does [much less well](#mixes-of-long-sentences).

Macro-F1 is also 98.3 in full precision, in 4 bits and with the 8-bit ONNX file. The 8-bit ONNX file and full precision each meet 115 targets:
both also miss false positives for Slovenian, at the limit. The 4-bit file meets 112: it loses a little on short text and on Bokmål.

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

### Mixes of long sentences

Mixes of 2 of our languages, built from test sentences of 20 to 200 characters:

| Total length of the mix | Exactly right |
|---|---:|
| Under 100 characters | 93.5 |
| 100 to 150 | 92.7 |
| 150 to 200 | 85.3 |
| 200 to 300 | 76.5 |
| 300 or more | 70.3 |

**This limit concerns mixes, not long texts in one language:** alone in a text of 50 characters or more, each of the 34 languages reaches its
detection target.

**B2 often misses one of the languages when the sentences of a mix are long.** English suffers most: found in 40% of mixes of 200 to 300 characters.
A2 stays at 86 to 88% from 100 to 300 characters. Read [sentence by sentence](#longer-texts), the
same kind of text rises from 78.0 to 96.8.

### The 8 close languages

The model also scores 8 languages outside the 34. `detect` answers `other` for them; `detect_close` names them. The targets above do not
cover them, so they are measured here with the same rule: a score of at least 0.5, and at least 0.2 above every language left out. The
table gives how often each is named, in percent; "exactly right" means that it is named and nothing wrong is added.

| Language | 50 characters or more | Under 50 | Exactly right | FLORES+ | In a mix of 2 |
|---|---:|---:|---:|---:|---:|
| Aragonese | 99.5 | 96.2 | 99.1 | 99.0 | 67.0 |
| Asturian | 99.3 | 87.6 | 97.9 | 98.5 | 61.7 |
| Bosnian | 89.6 | 94.7 | 70.8 | 95.5 | 21.7 |
| Cantonese | 99.5 | 99.6 | 99.5 | 95.5 | 55.7 |
| Faroese | 99.1 | 95.5 | 97.6 | 100.0 | 54.0 |
| Galician | 99.3 | 91.3 | 98.2 | 98.5 | 53.4 |
| Occitan | 99.2 | 90.8 | 97.7 | 100.0 | 58.7 |
| Serbian, Latin script | 98.8 | 98.8 | 92.2 | 95.0 | 32.0 |

- **Alone in a text**, six of the 8 reach the goal of the 34 languages, 99%, on 50 characters or more. Serbian just misses it. Bosnian is the
  weak point: it is often named together with, or taken for, Croatian or Serbian that a word rules out.
- **In a mix, they are often missed.** Each mix is one sentence in this language and one in another of ours. The 34 languages are found
  94% of the time in the same test. The scores of these 8 were not trained on mixes.
- **Web pages are harder.** On CommonLID: Occitan 89.8, Aragonese 88.2, Cantonese 51.8. Cantonese is often read as Chinese there.

FLORES+ has 200 sentences per language, written independently of our sources. Its Serbian is in Cyrillic, converted here to Latin script.

### Why some targets are missed

What was measured, then what we think explains it.

| Weakness | Measured | Likely reason |
|---|---|---|
| Croatian, Bosnian, Serbian | 83% of false Croatian answers are on Bosnian or Serbian sentences that a word rules out | The three share most of their words; the model learned few of the rare telling ones |
| `other` answered on our languages | 86% of the cases are Croatian sentences | The same confusion, seen from the other side |
| Text made of names only | 4.5% are answered `other`, 3.3% Hungarian | A name looks like a word of the language it comes from |
| Mixes of long sentences | See above | The mixes made for training only had short sentences |
| Short text | English, Finnish and Spanish are under their target; most of the misses are answered nothing or `other` | Too little evidence |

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

Choose B2 for the best accuracy, and for text that mixes short sentences. Choose A2 for speed, about 16 times faster and close to B2 on
text in one language, and for mixes of long sentences that you cannot [split](#longer-texts).
A1 was trained without the shared Croatian, Bosnian and Serbian labels. More in the
[comparison of the three](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/results.md).

### Benchmark against large Transformers

B2 is compared with six large Transformers that identify languages. All six are fine-tuned from XLM-RoBERTa-base, with 278 million parameters:
87 times more than B2. Every model ran on GitHub, on the same texts, and is read with the same rule. Percentages; B2 is the 8-bit file.

| | B2 | polyglot-multilabel | polyglot-tokens | qanastek | papluca | dinalzein | Joshi-Aryan |
|---|---:|---:|---:|---:|---:|---:|---:|
| Parameters | **3.2 M** | 278 M | 278 M | 278 M | 278 M | 278 M | 278 M |
| Size, full precision | **12.8 MB** | 1.1 GB | 1.1 GB | 1.1 GB | 1.1 GB | 1.1 GB | 1.1 GB |
| Languages known, of the 34 | **34** | 33 | 33 | 24 | 15 | 15 | 5 |
| Text in one language, exactly right† | 98.9 | 97.3 (98.9) | 98.5 (98.9) | **99.2** (99.0) | 98.8 (99.1) | 98.7 (99.1) | **99.7** (99.1) |
| Mix of 2, exactly right† | 95.8 | 91.1 (95.9) | 5.2 (95.9) | 0 (96.1) | 0 (97.3) | 0 (97.3) | 0 (98.3) |
| Mix of 5, exactly right† | 88.6 | 66.3 (89.2) | 0 (89.2) | 0 (89.2) | 0 (100.0) | 0 (100.0) | – |
| FLORES+, our languages, exactly right | 99.1 | 98.8 (99.2) | 99.2 (99.2) | **99.9** (99.1) | 98.6 (99.4) | 99.3 (99.4) | **100.0** (99.7) |
| FLORES+, other languages, not taken for one of ours | 97.6 | 91.8 (97.6) | 92.1 (97.6) | 78.6 (98.1) | 75.3 (99.2) | 65.4 (99.2) | 7.7 (99.5) |
| CommonLID, our languages, exactly right | 90.1 | **93.5** (90.1) | **94.7** (90.1) | **97.2** (90.8) | **94.9** (90.7) | **95.2** (90.7) | **98.6** (90.9) |
| CommonLID, other languages, not taken for one of ours | 92.7 | 85.2 (92.8) | 82.5 (92.8) | 77.1 (93.6) | 70.1 (95.0) | 57.8 (95.0) | 7.6 (98.2) |
| Nordic DSL, exactly right | 92.1 | **94.4** (91.6) | **95.1** (91.6) | **93.9** (91.6) | – | – | – |

**Figures in parentheses:** each model is only scored on texts in the languages it supports. The figure in parentheses is B2 restricted to
those same languages, on the same texts, so it is the one to compare with the model. It changes from one model to the next because their
languages differ. A dash means that no text of the test fits. **Bold** in a score: the model does better than B2 on the same texts.

† The project's test, in another version than in the tables above, so the figures of B2 differ slightly. It comes from the same sources as the training texts, which favours B2, and its mixes are made
of short sentences. Few of its mixes of 5 stay within the 15 languages of papluca and dinalzein.

**What it shows**
- **Mixes of short sentences:** B2 is ahead of all six. Only polyglot-multilabel gives each language its own score, and names most mixes of 2;
  polyglot-tokens labels each piece of the text, and rarely names both languages. The other four give one language per text.
- **Text in one language:** on the project's test and FLORES+, B2 is level with or ahead of the two polyglot models, papluca and dinalzein.
  qanastek and Joshi-Aryan, which know 24 and 5 of the 34 languages, are 0.2 to 0.7 points better on those.
- **Other languages:** B2 takes them for one of ours less often than all six do. This does not measure who recognises them: the two polyglot
  models can name about 100 languages, many of which are only `other` for B2. Models that know few of the 34 languages often take a foreign
  text for one of them.
- **Web pages and Nordic text:** the large Transformers do better than B2 on the languages they know.

The models: [polyglot-multilabel](https://huggingface.co/polyglot-tagger/multilabel-language-identification),
[polyglot-tokens](https://huggingface.co/polyglot-tagger/language-identification),
[qanastek](https://huggingface.co/qanastek/51-languages-classifier),
[papluca](https://huggingface.co/papluca/xlm-roberta-base-language-detection),
[dinalzein](https://huggingface.co/dinalzein/xlm-roberta-base-finetuned-language-identification) and
[Joshi-Aryan](https://huggingface.co/Joshi-Aryan/Fine_Tuned_HF_Language_Identification_Model).
The [results page](https://github.com/SylvainSouche/langid-32/tree/benchmark-results) has all figures, and those of smaller tools
such as GlotLID and ELD, which the goals below also count.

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
Occitan, Faroese and Cantonese. It names every score of 0.5 or more. [How well it knows them](#the-8-close-languages).

```python
model.detect_close(["Sutra ćemo ići na more.",
                    "Tijekom sljedećeg tjedna očekuje se kiša u cijeloj zemlji.",
                    "U toku sledeće nedelje očekuje se kiša u celoj zemlji."])
# [{'hr': 0.99, 'bos_Latn': 1.0, 'srp_Latn': 1.0}, {'hr': 1.0}, {'srp_Latn': 1.0}]
```

### Longer texts

B2 works best on sentences. A longer text is not a problem: read it in parts. There are two ways.

**1. Sentence by sentence**, when the text is well punctuated and you need the names of its languages:

```python
import re
from collections import Counter

def detect_long(text):
    sentences = [s for s in re.split(r"(?<=[.!?…])\s+|(?<=[。！？])|\n+", text) if s.strip()]
    return Counter(language for answer in model.detect(sentences) for language in answer)

detect_long("Der Zug hat heute leider Verspätung. Wir warten seit einer Stunde. The next train leaves at noon.")
# Counter({'de': 2, 'en': 1})      number of sentences in each language
```

**2. With [`split_languages`](https://github.com/SylvainSouche/langid-32/blob/main/docs/split-languages.md)**, when you need to know where each language is, or when the language changes inside a sentence or
without punctuation. It uses [A2](https://huggingface.co/SylvainSouche/langid-32-a2), which is fast, to find the changes, and B2 to name the pieces:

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

Measured with the 8-bit files, on texts joined from test sentences in 33 languages (without Croatian), exactly right:

| Text | B2, one call | B2, sentence by sentence | `split_languages`, A2 + B2 |
|---|---:|---:|---:|
| 2 languages, 200 characters or more, within 512 bytes | 78.0 | **96.8** | 94.8 |
| A second language that starts after 512 bytes | 0 | **87.7** | 84.7 |
| One language, 8 sentences | **100.0** | 89.8 | 88.2 |
| 2 to 4 languages, without punctuation between the sentences | – | 2.0 | **84.0** |
| 5 to 8 foreign words inside a sentence | – | 0 | **80.7** |

In the last two rows, the languages must also be in the right order. Each sentence is one more chance of a mistake: in the third row, 10 to 12% of the texts get a wrong language. In a long text,
treat a language found in a single sentence with caution. Two or three foreign words inside a sentence are mostly missed.

In PyTorch, with the [project](https://github.com/SylvainSouche/langid-32) installed:

```python
from langid32.training.inference import LanguageIdentifier
model = LanguageIdentifier("b2-pytorch.pt")
```

**Before relying on it:**

- **Never use it to decide a person's nationality or origin.** Language does not show it.
- Very short text is unreliable: 82.6% exactly right on the first 20 characters of a sentence, 95.1% on the first 50.
- One call reads up to 512 bytes: about 500 letters in Latin script, 170 characters in Chinese. `detect` does not split the text for you:
  give it [longer text](#longer-texts) sentence by sentence, or use `split_languages`.
- When several long sentences are read in one call, it often misses one of their languages, above all English: read them
  [in parts](#longer-texts).
- Close languages outside the 34 are often taken for one of ours in very short text: 13% of the time at 10 to 40 characters.
- Spoken varieties of Arabic are all named `ar`.

## Licence and citation

The model and the code are under the MIT licence. The training texts keep their own licences: see the
[attributions](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/ATTRIBUTION.md). To cite the project, use its
[CITATION.cff](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/CITATION.cff). To have a text removed, see
[notice and takedown](https://github.com/SylvainSouche/langid-32/blob/main/docs/notice-and-takedown.md).
