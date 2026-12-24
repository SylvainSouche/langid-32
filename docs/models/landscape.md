# Existing language identifiers

The tools our models are measured against: what they cover, what they need, and how our published model, A2, compares.
Sources are in the [references](references.md).

## The tools

| Tool | Method | Languages | Output | Licence |
|---|---|---|---|---|
| **fastText lid.176** (Meta, 2017) [Joulin2017] | fastText: averaged word and character n-gram embeddings, linear softmax | 176 | Top-k labels with probabilities | CC BY-SA 3.0 |
| **GlotLID v4** (LMU Munich, 2023–2025) [Kargaran2023] | fastText | about 2,100 language/script labels | Top-k labels | Apache-2.0 |
| **OpenLID-v2** (Edinburgh, 2023) [Burchell2023] | fastText, audited open training data | 201 | Top-k labels | GPL-3.0 |
| **OpenLID-v3** (HPLT, 2026) [Fedorova2026] | fastText, extra close-language data and a "not a language" class | about 200 | Top-k labels | GPL-3.0 |
| **NLLB-LID** (Meta, 2022) [NLLB2022] | fastText | 218 | Top-k labels | CC BY-NC 4.0 (no commercial use) |
| **langid.py** (Melbourne, 2012) [Lui2012] | Multinomial naive Bayes over selected byte n-grams | 97 | One label with a score | BSD-2-Clause |
| **Lingua** (2.x) [Lingua] | Rule filters plus character n-gram models (1–5) | 75 | Ranked confidences for all languages | Apache-2.0 |
| **CLD2** (Google, 2013) [CLD2] | Quadgram tables compiled into C++ | 83 (160+ with the extended table) | Up to 3 languages with text shares | Apache-2.0 |
| **CLD3** (Google, 2016) [CLD3] | Hashed character n-gram embeddings, small feed-forward network | 107 | Top language, or per-span results | Apache-2.0 |
| **TinyLD** (Komodo) [TinyLD] | Character n-gram and word statistics, JavaScript | 62 | Ranked list with an accuracy score | MIT |
| **ELD** (Nito-ELD) [ELD] | N-gram statistics, JavaScript, four sizes | 60 | One language, with scores for the others | Apache-2.0 |
| **SLIDE-fast** (Oslo, 2025) [Fedorova2025] | Small MLP over GlotLID v3 sentence vectors, multi-label | 4 (da, nb, nn, sv) | Independent sigmoid per language | see model card |

Only CLD2 (up to three languages) and SLIDE (four Nordic languages) report more than one
language by design. The others give one ranked list whose probabilities sum to 1, so
detecting two languages means reading a second label from a list built for one.

## What they need to run

Sizes are the files to ship. The footprint includes the runtime library.

| Tool | Model file | Runtime | Install footprint | Notes |
|---|---|---|---|---|
| lid.176 | 131 MB (`.bin`); 0.9 MB (`.ftz`, quantised) | fastText C++ library or Python wheel | ~5 MB + model | `.ftz` loses about 1 point of accuracy [Joulin2016zip] |
| GlotLID v4 | 783 MB (`.bin`); 101 MB (`.ftz`); 35 MB (`v4_small.ftz`) | fastText | ~5 MB + model | Loads into ~1 GB of memory (`.bin`) |
| OpenLID-v2 | 1.22 GB | fastText | ~5 MB + model | |
| OpenLID-v3 | 1.23 GB | fastText | ~5 MB + model | |
| NLLB-LID | 1.18 GB | fastText | ~5 MB + model | |
| langid.py | ~5 MB, inside the package | Pure Python + NumPy | ~5 MB + NumPy | |
| Lingua | inside the package | Python bindings to a Rust library | ~305 MB installed (all 75 languages) | Can load only selected languages |
| CLD2 | inside the library | C++ (`pycld2` binding) | ~7 MB | Fastest by far |
| CLD3 | inside the library | C++ with protobuf (`gcld3` binding) | a few MB | No ready-made package for current Python versions: it has to be built |
| CLD3 (`cld3-asm`) | 1.1 MB | Node or a browser, WebAssembly | 1.1 MB + a small loader | The build used for the JavaScript comparison below |
| TinyLD | 0.6 MB; 2.1 MB (heavy); 0.07 MB (light, not measured) | Node or a browser | the same file | No dependencies |
| ELD | 1.0 MB (extra small) to 4.5 MB (large) | Node or a browser | the same files | No dependencies |
| SLIDE-fast | 0.2 MB | PyTorch (or NumPy) | needs GlotLID v3 (1.7 GB) for its input vectors | Measured only inside our corpus check |

## Compared with A2

Every tool is read with the [same rule](../evaluation-policy.md#3-decision-rule) on the same texts, and ran on GitHub.
Percentages. All the figures, with one page per tool, are on the
[results page](https://github.com/SylvainSouche/langid-32/tree/benchmark-results), made automatically.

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

- † These rows use an earlier version of the project's test, the one every tool was scored on. It favours A2,
  trained on the same sources. The other rows do not.
- An added `other` is not counted as an error, for any tool, in the rows on our own languages.
- polyglot-multilabel is a much larger Transformer (XLM-RoBERTa-base).

What it shows:

- **The best large models have nearly solved text in one language.** A2 is level with GlotLID v4 there, with a file of
  4.5 MB instead of 783.
- **They cannot name a mix**, because they share 100% between all languages. That takes a model trained for it.
- **Knowing many languages helps to refuse them.** GlotLID gives a Galician or Bosnian sentence its own label. A2 has to
  learn it through `other`, and stays behind.
- **Size and accuracy do not go together.** The 1.2 GB models are not better than GlotLID v4 on our languages.

<a id="small-javascript-tools-2026-12-23"></a>
## Small JavaScript tools

TinyLD 1.3.4, ELD 2.1.1 and CLD3 (`cld3-asm` 4.0.0, a WebAssembly build) against our published A2,
in 8 bits. All were scored on GitHub; every figure, with one page per tool, is on the [results page](https://github.com/SylvainSouche/langid-32/tree/benchmark-results).

**Texts in one language: right answer (%).** Each tool is read on its single best label.

| Text in one language, right answer | A2, all 34 languages | TinyLD | TinyLD heavy | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|---:|
| FLORES+ | 98.2 | 96.4 (99.0) | 93.9 (99.0) | **99.9** (98.1) | **99.7** (98.1) | 98.2 (98.2) |
| CommonLID, web pages | 91.5 | 90.5 (91.5) | 90.8 (91.5) | **96.2** (91.6) | **94.7** (91.6) | 90.8 (91.5) |
| Nordic DSL | 93.1 | 82.0 (92.5) | 73.8 (92.5) | **93.3** (92.5) | 92.2 (92.5) | 89.6 (92.5) |
| Project's test† | 98.3 | 94.3 (98.8) | 92.6 (98.8) | **99.0** (98.2) | **98.4** (98.2) | 95.9 (98.2) |

**Figures in parentheses:** each tool is only scored on texts in the languages it supports. The figure in parentheses is A2
restricted to those same languages, on the same texts, so it is the one to compare with the tool. It changes from one tool to the next
because their languages differ: TinyLD supports 29 of the 34 (not Catalan, Croatian, Maltese, Nynorsk or Slovenian), ELD 31 (not
Irish, Maltese or Nynorsk) and CLD3 33 (not Nynorsk). **Bold**: the tool does better than A2 on the same texts.
† An earlier version of the project's test, which favours A2.

**Other abilities (%, unless a unit is given).** Rejected means that the best label is none of our 34 languages.

| | A2 | TinyLD | TinyLD heavy | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|---:|
| Languages outside our 34 rejected, FLORES+ | **95.5** | 72.3 | 71.0 | 62.6 | 64.0 | 86.4 |
| Languages outside our 34 rejected, CommonLID | **89.7** | 67.0 | 66.8 | 58.0 | 61.8 | 80.8 |
| 2-language mixes, exact set, fixed rule | **88.2** | 0.7 | 0.8 | 32.0 | 22.5 | 0.3 |
| Our languages it knows | **34** | 29 | 29 | 31 | 31 | 33 |
| Size | 4.5 MB | 0.6 MB | 2.1 MB | 4.5 MB | 1.0 MB | 1.1 MB |
| Texts per second, one core | 9,360 | 6,739 | 8,419 | 17,278 | **18,712** | 12,477 |

The speeds come from one job that times every tool in Node on the same texts. A2 is
the live demo's `huggingface/space/model.js`; its Python runtime reads 2,645 texts per second there. Another run gets
another processor, so only speeds from the same run compare.

What it shows:

- **ELD is the best of the four at naming one known language**, and about twice as fast as A2.
- **Croatian widens the gap.** With the 31 languages ELD knows, Croatian included, A2 is at 98.1 on FLORES+ and ELD large at
  99.9: 1.0 of these 1.8 points is Croatian. ELD has no Bosnian,
  so it never hesitates; the best label of A2 is often "other" on a sentence that is also correct Bosnian. ELD's side of
  this choice shows on ParlaSent, where it gave one of our languages to every Bosnian and Serbian sentence. Read by its
  normal rule, which allows several answers, A2 is right on 98.9% of the same texts. Chinese and Bokmål make up most
  of the rest.
- **On web pages the gap is real**: almost 5 points on CommonLID, spread over many languages (Chinese, English,
  Estonian, Spanish and German first), and Croatian is not among the main causes.
- **A2 is ahead of all of them at refusing other languages and on mixes.** On text in one
  language, on the same texts, it beats TinyLD on every test here, and beats or equals CLD3.
- TinyLD's larger profile is not better: it is behind the normal one on three of the four tests.

Limits:

- **Use the best label to compare TinyLD and ELD.** Their scores are not probabilities, so the fixed rule (50%, with a
  lead of 20 points) puts them at a disadvantage. The mix row therefore favours A2: it shows what one gets from these
  tools with that rule, not the best that could be drawn from them.
- **The project's test favours A2**, trained on the same kind of data. None of the FLORES+ and ParlaSent texts are in its
  training data.
- We do not know what these tools were trained on, so an overlap with the public tests cannot be excluded.

## Transformer identifiers

Six public models built on XLM-RoBERTa-base (278 million parameters, 1.1 GB each), read with the fixed rule.
Percentages of texts exactly right, on the earlier version of the project's test, which favours A2 (8 bits, 4.5 MB).

| Test | A2, all 34 languages | polyglot-multilabel | polyglot-tokens | qanastek | papluca | dinalzein | Joshi-Aryan |
|---|---:|---:|---:|---:|---:|---:|---:|
| Text in one language | 98.0 | 97.3 (98.1) | **98.5** (98.1) | **99.2** (98.3) | **98.8** (98.4) | **98.7** (98.4) | **99.7** (98.9) |
| Mix of 2 | 88.2 | **91.1** (88.7) | 5.2 (88.7) | 0 (90.1) | 0 (90.3) | 0 (90.3) | 0 (93.4) |
| Mix of 5 | 42.9 | **66.3** (43.6) | 0 (43.6) | 0 (49.6) | 0 (62.5) | 0 (62.5) | – |

**Figures in parentheses:** A2 restricted to the languages that tool supports, on the same texts: 33 languages for the two polyglot
models (no Nynorsk), 24 for qanastek, 15 for papluca and dinalzein, and 5 for Joshi-Aryan.

- **On text in one language they are slightly ahead**, by 0.3 to 0.9 points, except polyglot-multilabel. They also choose
  between fewer languages.
- **Only polyglot-multilabel can name a mix**, and it does so better than A2.
- **They are far slower:** 9 texts per second on one thread of a GitHub machine, against 2,670 for A2.
- Those that know few languages rarely refuse the others: on FLORES+ texts in other languages, Joshi-Aryan names one of
  its five in 92% of cases.
- What they were trained on is not always documented, so an overlap with the tests cannot be excluded.
