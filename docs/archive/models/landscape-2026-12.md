> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Existing language identifiers

This page compares the tools our models are measured against: what they cover, what they
need to run, and what they achieve on our 34 languages. Sources for each tool are in
[references](../../models/references.md). Our own results are in [results](results-2026-12.md).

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

Sizes are the files that must be shipped. Install size includes the runtime library.

| Tool | Model file | Runtime | Install footprint | Notes |
|---|---|---|---|---|
| lid.176 | 131 MB (`.bin`); 0.9 MB (`.ftz`, quantised) | fastText C++ library or Python wheel | ~5 MB + model | `.ftz` loses about 1 point of accuracy [Joulin2016zip]; not measured here yet |
| GlotLID v4 | 783 MB (`.bin`); 101 MB (`.ftz`); 35 MB (`v4_small.ftz`) | fastText | ~5 MB + model | Loads into ~1 GB of memory (`.bin`) |
| OpenLID-v2 | 1.22 GB | fastText | ~5 MB + model | |
| OpenLID-v3 | 1.23 GB | fastText | ~5 MB + model | |
| NLLB-LID | 1.18 GB | fastText | ~5 MB + model | |
| langid.py | ~5 MB, inside the package | Pure Python + NumPy | ~5 MB + NumPy | |
| Lingua | inside the package | Python bindings to a Rust library | ~305 MB installed (all 75 languages) | Can load only selected languages |
| CLD2 | inside the library | C++ (`pycld2` binding) | ~7 MB | Fastest by far |
| CLD3 | inside the library | C++ with protobuf (`gcld3` binding) | a few MB | No wheels for current Python: building needs protobuf (`protoc` and headers) and the Python headers. Scored on another machine (Windows 10, Cygwin) |
| CLD3 (`cld3-asm`) | 1.1 MB | Node or a browser, WebAssembly | 1.1 MB + a small loader | The build used for the JavaScript comparison below |
| TinyLD | 0.6 MB; 2.1 MB (heavy); 0.07 MB (light, not measured) | Node or a browser | the same file | No dependencies |
| ELD | 1.0 MB (extra small) to 4.5 MB (large) | Node or a browser | the same files | No dependencies |
| SLIDE-fast | 0.2 MB | PyTorch (or NumPy) | needs GlotLID v3 (1.7 GB) for its input vectors | Measured only inside our corpus check |

## What they achieve on our 34 languages

Round 1 (2026-12-06), on our frozen test split, FLORES+ devtest and the Wikipedia article
"Wikipedia". Every tool was mapped to our 34 labels plus "other". Two readings per tool:

The figures on this page were read before the fixed decision rule of 2026-12-16; the benchmark
report has the current ones.

- **tuned**: every label whose probability reaches a per-language threshold, tuned on our
  validation split as our models were then (best case for mixed text);
- **top-1**: only the first label (how the tools are usually used).

The table gives the better of the two readings for each line. The full table, both
readings and every criterion, is `runs/compare/comparison.md`.

| Criterion (target) | lid.176 | GlotLID v4 | OpenLID-v2 | NLLB | langid.py | Lingua | CLD2 | CLD3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Single-language exact match (≥ 98%) | 95.7 | **98.4** | 97.2 | 97.0 | 96.8 | 94.6 | 95.5 | 93.6 |
| Worst-language detection, ≥ 50 chars (≥ 99%) | 51.7 (nn) | **94.0** (nb) | 89.9 (nb) | 77.2 (zh) | 84.7 (nn) | 0.0 (mt) | 72.2 (hr) | 0.0 (nn) |
| Languages passing detection (of 34) | 21 | **30** | 25 | 27 | 22 | 21 | 16 | 17 |
| Languages passing false positives ≤ 0.1% (of 34) | 21 | **32** | 29 | **32** | 26 | 22 | 30 | 24 |
| 2-language mixes: languages detected (≥ 95%) | 47.3 | **64.4** | 61.8 | 60.1 | 40.5 | 46.1 | 63.5 | 53.9 |
| 2-language mixes: exact set (≥ 85%) | 9.9 | 29.0 | 24.9 | 21.2 | 0.6 | 4.6 | **29.6** | 21.5 |
| 3/4/5-language mixes: detected (≥ 90%) | 28/18/12 | 52/46/40 | 50/43/37 | 48/42/39 | 18/7/2 | 27/18/13 | **58/54/48** | 42/34/29 |
| nb/nn pair accuracy (≥ 90%) | 70.1 | 94.5 | 94.1 | **96.3** | 86.8 | 89.4 | 92.1 | 48.4 |
| da/nb pair accuracy | 91.1 | **97.5** | 94.2 | 97.1 | 90.6 | 91.0 | 89.8 | 94.0 |
| hr/sl pair accuracy | 91.2 | 97.9 | 95.8 | **98.1** | 95.3 | 95.7 | 84.3 | 80.4 |
| First 20 characters: exact match | 78.1 | **88.2** | 76.6 | 83.6 | 77.4 | 83.8 | 79.0 | 70.6 |
| FLORES+: 34 languages detected, mean | 97.3 | **99.8** | 99.6 | 99.1 | 98.7 | 96.1 | 97.8 | 95.4 |
| FLORES+: out of scope rejected, mean | 82.7 | **98.2** | 97.8 | 95.0 | 84.1 | 69.8 | 92.3 | 83.6 |
| Wikipedia: out of scope rejected, mean | 76.5 | 92.8 | **93.6** | 91.7 | 76.0 | 67.0 | 85.1 | 79.4 |
| Macro-F1 (test split) | 0.740 | **0.852** | 0.839 | 0.833 | 0.727 | 0.740 | 0.852 | 0.775 |
| Blocking criteria passed (of 75) | 42 | **63** | 51 | 59 | 48 | 43 | 46 | 41 |
| Texts per second, one process on CPU | 9,523 | 1,148 | 1,760 | 254 | 571 | 1,724 | **122,819** | ~22,800* |

Values are percentages unless noted. Lingua's 0% on Maltese and CLD3's 0% on Nynorsk are
coverage gaps (Lingua has no Maltese; CLD3 has one Norwegian label, counted as Bokmål). CLD3's
Croatian (63% detected) suffers from the same split: it often answers Bosnian or Serbian,
which count as "other" here because hr means standard Croatian. Throughput was measured on an Apple M3 laptop, through each tool's Python
binding, including our label mapping; it is a ranking, not a benchmark. \* CLD3's Python
binding does not build on the Mac (see [evaluation policy](evaluation-policy-2026-12-22.md)), so its
accuracy comes from another machine and its speed from CLD3's C++ code compiled on the Mac
(`tools/bench/bench_cld3.cc`): 25,450 texts/s on 20,000 test texts, one thread, plus the
per-text cost of a Python binding and of our wrapper as measured for CLD2 (0.8 and 3.7 µs).

The same benchmarks on a second machine (Intel i7-11800H, Windows 10, programs compiled
natively with MinGW, one thread) give the machine gap: CLD2 runs 1.5 times faster on the M3,
fastText 2.4 times (its 131 MB model makes it memory-bound), our models about 2 times. Run
under Cygwin instead, CLD3 lost a further factor of 3, so Cygwin timings are not used.

## What the comparison shows

- **Single-language text is nearly solved by the large fastText models.** GlotLID v4 is the
  only tool that meets the 98% exact-match target. Its few failures are on nb, nn, hr and
  ga, mostly confusions within those groups.
- **Mixed text is not solved by any of them.** The best tool detects two-thirds of the
  languages in a 2-language excerpt and gets the exact set right less than a third of the
  time. This matches [Burchell2024], who find code-switched identification "harder than you
  think" for the same tools.
- **Close pairs are uneven.** nb/nn is handled well by the newer tools (93–96%) and badly by
  lid.176 and Lingua. hr/sl is handled well by most, except CLD2.
- **Out-of-scope rejection is a strength of the large models.** Covering hundreds of
  languages means a Galician or Bosnian sentence gets its own label, so it is not forced
  into Portuguese or Croatian. Our models must learn the same through the `other` class.
- **Size and accuracy do not move together.** The 1.2 GB models are not more accurate on
  our scope than GlotLID v4, and CLD2 (a few MB, compiled tables) is close to them on mixes.
- **CLD3, the closest published design to A2, sits mid-table.** Its small hashed n-gram
  network is fast (about 23,000 texts/s on one core) and above langid.py and Lingua on macro-F1, but
  its label set costs it here: one Norwegian label (Nynorsk 0%), and Croatian often answered
  as Bosnian or Serbian (63%). On mixes it detects 54% of the languages in 2-language
  excerpts, against 89% for A1 and 88% for A2: the same kind of model, trained on this task and
  label set, does much better, so the architecture is not what holds A2 back.

These are the reference points for the comparative goals in [objectives](objectives-2026-12.md).

## Not yet in the comparison

- `lid.176.ftz` and GlotLID `v4_small.ftz`: the compressed variants are the fair
  comparison for "with less"; they are next to add.
- OpenLID-v3: used in the corpus check, not yet scored on the test split.

## Small JavaScript tools (2026-12-23)

TinyLD 1.3.4, ELD 2.1.1 and CLD3 (`cld3-asm` 4.0.0, a WebAssembly build) against our published A2 (round 18,
int8). All were scored on GitHub runners (runs 51293811895 and 51297129806); every figure, with one page per tool,
is on the [results page](https://github.com/SylvainSouche/langid-32/tree/benchmark-results).

**Texts in one language: right answer (%).** Each cell gives the tool, then A2 on the same texts: those in the
languages the tool knows. Both are read on their single best label.

| Test | TinyLD | TinyLD heavy | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|
| FLORES+ | 96.4 / **99.0** | 93.9 / **99.0** | **99.9** / 98.1 | **99.7** / 98.1 | 98.2 / 98.2 |
| CommonLID (web pages) | 90.5 / **91.5** | 90.8 / **91.5** | **96.2** / 91.6 | **94.7** / 91.6 | 90.8 / **91.5** |
| Nordic DSL (lower-case sentences) | 82.0 / **92.5** | 73.8 / **92.5** | **93.3** / 92.5 | 92.2 / **92.5** | 89.6 / **92.5** |
| Our round-4 test | 94.3 / **98.8** | 92.6 / **98.8** | **99.0** / 98.2 | **98.4** / 98.2 | 95.9 / **98.2** |

**Other abilities (%, unless a unit is given).** Rejected means that the best label is none of our 34 languages.

| | A2 | TinyLD | TinyLD heavy | ELD large | ELD extra small | CLD3 |
|---|---:|---:|---:|---:|---:|---:|
| Languages outside our 34 rejected, FLORES+ | **95.5** | 72.3 | 71.0 | 62.6 | 64.0 | 86.4 |
| Languages outside our 34 rejected, CommonLID | **89.7** | 67.0 | 66.8 | 58.0 | 61.8 | 80.8 |
| 2-language mixes, exact set, fixed rule | **88.2** | 0.7 | 0.8 | 32.0 | 22.5 | 0.3 |
| Our languages it knows | **34** | 29 | 29 | 31 | 31 | 33 |
| Size | 4.5 MB | 0.6 MB | 2.1 MB | 4.5 MB | 1.0 MB | 1.1 MB |
| Texts per second, one core | 9,360 | 6,739 | 8,419 | 17,278 | **18,712** | 12,477 |

TinyLD does not know Catalan, Croatian, Maltese, Nynorsk or Slovenian; ELD lacks Irish, Maltese and Nynorsk; CLD3
lacks Nynorsk. The speeds come from one job (run 51300084411) that times every tool in Node on the same texts. A2 is
the live demo's `huggingface/space/model.js`; its Python runtime reads 2,645 texts per second there. Another run gets
another processor, so only speeds from the same run compare.

What it shows:

- **ELD is the best of the four at naming one known language**, and about twice as fast as A2.
- **More than half of A2's gap to ELD large on FLORES+ is Croatian**: 1.0 of the 1.9 points A2 loses. ELD has no Bosnian,
  so it never hesitates; the best label of A2 is often "other" on a sentence that is also correct Bosnian. ELD's side of
  this choice shows on ParlaSent, where it gave one of our languages to every Bosnian and Serbian sentence. Read by its
  normal rule, which allows several answers, A2 is right on 98.9% of the same texts. Chinese and Bokmål make up most
  of the rest.
- **On web pages the gap is real**: almost 5 points on CommonLID, spread over many languages (Chinese, English,
  Estonian, Spanish and German first), and Croatian is not among the main causes.
- **A2 is ahead of all of them at refusing other languages and on mixes.** It beats TinyLD on every test here, and beats
  or equals CLD3.
- TinyLD's larger profile is not better: it is behind the normal one on three of the four tests.

Limits:

- **Use the best label to compare TinyLD and ELD.** Their scores are not probabilities, so the fixed rule (50%, with a
  lead of 20 points) puts them at a disadvantage. The mix row therefore favours A2: it shows what one gets from these
  tools with that rule, not the best that could be drawn from them.
- **Our round-4 test favours A2**, which was trained on the same kind of data. Of its 187,785 texts, 107 (0.06%) are also in
  round 18's training data; none of the FLORES+ and ParlaSent texts are.
- We do not know what these tools were trained on, so an overlap with the public tests cannot be excluded.

## Transformer identifiers (2026-12-14)

Six public XLM-RoBERTa-base fine-tunes (dinalzein and Joshi-Aryan added 2026-12-15, GitHub run 49510275212) (278 M parameters, 1.1 GB each), scored on our round-4
test split rebuilt from the public dataset (revision `0755dfaf611e`, checked by hash) on GitHub
runners (`scripts/bench_transformer_lid.py`, `.github/workflows/benchmark-transformer-lid.yml`,
branch `bench/transformer-lid`). Each is limited to its own languages: kept rows are original
sentences and mixes whose languages it knows, with no out-of-scope rows; decisions are read on
those languages only, for every tool. "Tuned" thresholds use our rule (false positive rate at most
0.1% on the same rows of the validation split), which lets a single-label model report a mix. Our
models (B2 r10, A2 r11, A1 r7, int8) were scored on the same rows locally with their own
thresholds.

| Rows | Tool | Size | Macro-F1 | Single-language exact | 2-language mixes exact | 5-language mixes exact |
|---|---|---|---:|---:|---:|---:|
| 33 languages (no nn), 115,429 texts | polyglot-tagger multi-label | 1.1 GB | 98.11 | 97.8 | 93.5 | 77.3 |
| | polyglot-tagger per-token | 1.1 GB | 96.99 | 98.4 | 90.4 | 47.9 |
| | **our B2** | 3.3 MB | **98.56** | **98.3** | **95.3** | **87.0** |
| | our A2 | 4.5 MB | 97.22 | 98.0 | 87.6 | 48.1 |
| | our A1 | 2.4 MB | 95.08 | 95.9 | 80.5 | 27.5 |
| 24 languages, 75,267 texts | qanastek 51-languages | 1.1 GB | 89.02 | 99.2 | 6.6 | 0.0 |
| | **our B2** | 3.3 MB | **99.12** | 99.0 | 96.0 | 86.2 |
| 15 languages, 43,303 texts | papluca xlm-roberta-base | 1.1 GB | 94.23 | 98.9 | 10.1 | 0.0 |
| | dinalzein xlm-roberta-base (same 20 languages as papluca) | 1.1 GB | 93.79 | 98.95 | 2.0 | 0.0 |
| | **our B2** | 3.3 MB | **99.38** | **99.2** | 96.7 | – |
| 5 languages (en fr de ru ar), 13,600 texts | Joshi-Aryan xlm-roberta-base | 1.1 GB | 98.44 | **99.55** | 4.3 | – |
| | **our B2** | 3.3 MB | **99.60** | 99.32 | **97.0** | – |
| | our A2 | 4.5 MB | 99.29 | 98.85 | 89.7 | – |
| | our A1 | 2.4 MB | 98.39 | 97.15 | 85.4 | – |

### Text in other languages (FLORES+, 2026-12-15)

Does the tool stay silent when the text is in none of its languages? 189 FLORES+ devtest languages
outside our 34, 200 sentences each (37,800 texts, revision `cc95975e3c0c`, GitHub run 49517905484).
A text counts as rejected when the tool names none of the languages it shares with ours. Our models
(B2-ft r10, A2 r11, A1 r7, int8) are read on the same languages. Mean over languages, in percent:

| Languages read | Tool | Top label | Tuned thresholds | our B2 | our A2 | our A1 |
|---:|---|---:|---:|---:|---:|---:|
| 33 | polyglot-tagger per-token | 91.8 | 89.9 | **95.4** | 94.9 | 93.4 |
| 33 | polyglot-tagger multi-label | 91.4 | 86.8 | **95.4** | 94.9 | 93.4 |
| 24 | qanastek 51-languages | 77.8 | 75.4 | **96.1** | 95.5 | 94.7 |
| 15 | papluca | 64.4 | 53.2 | **97.5** | 95.8 | 95.1 |
| 15 | dinalzein | 63.7 | 62.5 | **97.5** | 95.8 | 95.1 |
| 5 | Joshi-Aryan | 0.0 | 14.0 | **98.7** | 98.1 | 98.0 |

Our weak spots are languages in scripts or spellings the models rarely saw: Meitei, Chakma and
Arabic-script Kanuri (B2), Arabic-script Kanuri and Banjar (A1, A2), and Bosnian (B2 68.5, A1 55.5).
Ten further files, spoken Arabic varieties and romanised Arabic, are left out of the means: every
tool rejects 10% of them or less, which is expected since they are close to our `ar`.

### Speed

Speed, one GitHub runner (AMD EPYC 9V45, 4 vCPUs), texts per second, one text per call:

| Tool | 1 thread | 4 threads | Processes, one per core* |
|---|---:|---:|---:|
| XLM-RoBERTa identifiers (all four) | 9 | 14 | – |
| our B2, ONNX Runtime int8 | 166 | 244 | – |
| our B2, PyTorch FP32 | 52 | 86 | – |
| our A2, NumPy runtime | 2,670 | 2,599 | 4,838* |
| our A1, NumPy runtime | 3,089 | 2,967 | 5,897* |

\* Benchmark only: one worker process per core, each scoring its share of a large batch. A
single request runs at the one-thread speed, and a multithreaded service on standard Python stays
near one core for A1 and A2, whose n-gram hashing holds the interpreter lock.

Joshi-Aryan knows only five languages and always answers one of them, so its single-language
exact rate is measured on a closed choice of five; ours must also stay silent on the 28 other
languages. Its card states no license (benchmark only), and its card table (precision 1.0000 for
every language with recall below 1) cannot come from a single-label confusion matrix.

Our timings use random weights of the published shapes (speed does not depend on the values).
GitHub assigns different processors to different runs, so only figures from one run compare.

What it shows: B2 is ahead of the best transformer on every measure, at 1/340 of its size and
about 17 times its speed on one thread. The single-label classifiers are accurate on
one-language sentences but cannot report mixes. The polyglot-tagger training data is not
documented; any overlap with our test sentences would favour it.
