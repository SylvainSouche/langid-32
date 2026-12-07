# Existing language identifiers

This page compares the tools our models are measured against: what they cover, what they
need to run, and what they achieve on our 34 languages. Sources for each tool are in
[references](references.md). Our own results are in [results](results.md).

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
| SLIDE-fast | 0.2 MB | PyTorch (or NumPy) | needs GlotLID v3 (1.7 GB) for its input vectors | Measured only inside our corpus check |

## What they achieve on our 34 languages

Round 1 (2026-12-06), on our frozen test split, FLORES+ devtest and the Wikipedia article
"Wikipedia". Every tool was mapped to our 34 labels plus "other". Two readings per tool:

- **tuned**: every label whose probability reaches a per-language threshold, tuned on our
  validation split exactly as for our models (best case for mixed text);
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
binding does not build on the Mac (see [evaluation policy](../evaluation-policy.md)), so its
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

These are the reference points for the comparative goals in [objectives](objectives.md).

## Not yet in the comparison

- `lid.176.ftz` and GlotLID `v4_small.ftz`: the compressed variants are the fair
  comparison for "with less"; they are next to add.
- OpenLID-v3: used in the corpus check, not yet scored on the test split.
- Transformer identifiers (for example XLM-RoBERTa fine-tuned for language
  identification): hundreds of MB and a GPU-class runtime; outside the "with less" aim.
