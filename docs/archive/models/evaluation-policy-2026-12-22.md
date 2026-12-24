> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Training and evaluation policy

This policy fixes, before any result is seen, how the three model routes (A1, A2, B)
are trained, when training stops, which data they are tested on and which results a
model must reach to be accepted. The numbers live in the `[training]` and
`[evaluation]` sections of `config/langid32.toml`; this document explains them.

## 1. What the models predict

Each model outputs 34 independent scores between 0 and 1, one per language. A score is
the model's confidence that the language is **present** in the input; scores do not add
up to 100%. A French/English excerpt should therefore score close to 1 for both French
and English.

Models trained with the out-of-scope set have a **35th column, `other`**: the presence of
some language outside the 34. It follows the same logic as the other columns (independent,
can co-occur: a French sentence followed by a Ukrainian one targets French = 1 and other = 1)
and never overrides them. Text with no language evidence at all (a list of names, numbers or
codes) targets 0 everywhere. Gating decisions such as "mainly out of scope, ignore the rest"
belong to later interpretation heads, not to this presence matrix.

A target cell can also be **-1, not scored**: for out-of-scope varieties that cannot be told
apart reliably in writing from an in-scope language (Scots vs English, written Cantonese and Wu vs Chinese, romanised Hindi and Urdu
vs English), that in-scope column is neither trained nor counted for those rows. Bosnian
and Latin-script Serbian are *not* masked: `hr` means standard Croatian, so they are "other".

**Sentences with two right answers (since 2026-12-22).** Many sentences are correct Croatian and also correct Bosnian or
Serbian, so they are in scope and "other" at once. The test files each under one language. Where the word list
(`[evaluation].shared_words`) finds that a sentence filed as Croatian also fits Bosnian or Serbian, its `other` cell is not
scored; where one filed as Bosnian or Latin-script Serbian also fits Croatian, its Croatian cell is not scored. Naming both is
then right, and the filed language is still required. Mixes and altered copies follow the sentences they are made of. The
list reads the text only, so the rule is the same for every model, and the prepared test is not modified. A mix that really
contains Croatian and an out-of-scope sentence has always been labelled with both.

The reports also give the figures with only the filed language accepted (`shared_text`): figures published before this date
were read that way. The code is `src/langid32/evaluation/shared_text.py`.

A language counts as **detected** when the fixed decision rule of section 4 names it. The rule
is the same for every language and every model, and nothing in it is tuned.

## 2. Acceptance criteria (in-corpus test split)

The criteria are fixed; the test sentences can change from one run to the next. Models are then
compared on the same test only: see [what changes from one run to the next](reproducibility-2026-12-16.md).

| Criterion | Definition | Target |
|---|---|---|
| Detection rate | Share of single-language sentences of ≥ 50 characters in which their language is detected | ≥ 99% for every language |
| Short-text detection | Same, for sentences of 20–49 characters | ≥ 95% (reported, not blocking) |
| False positive rate | Share of test inputs *without* language L in which L is detected | ≤ 0.1% for every language |
| Exact match, single language | Exactly the right language and nothing else is detected (a second right answer is accepted, section 1) | ≥ 98% |
| 2-language mixes | Share of included languages detected | ≥ 95%; exact set ≥ 85% |
| 3–5-language mixes | Share of included languages detected | ≥ 90% |
| Close-language pairs | Confusion between nb/nn, cs/sk, da/nb/sv, es/ca/pt, ru/bg, hr/sl, zh/ja | Reported per pair; nb↔nn correct ≥ 90% |
| Calibration | Expected calibration error of the scores | Reported |
| Out of scope, seen languages | `other` detected on test sentences of out-of-scope languages used in training | ≥ 95% |
| Out of scope, held-out languages | `other` detected on languages never seen in training or validation | ≥ 80% |
| Name-only fragments | Nothing detected on strings of names, numbers and codes | ≥ 95% |
| Names inserted | Exact match on sentences with 1–2 foreign names inserted | ≥ 95% |

The last four apply only to models trained with the out-of-scope set and augmentation.
The false positive rate of `other` (in-scope or name-only text flagged as out of scope) is
held to the same ≤ 0.1% as every language.

**Separation, without a threshold (reported since 2026-12-08, not yet a target).** For every
close pair (`confusion_pairs`, both ways) and every in-scope language against its
out-of-scope neighbours (`separation_out_of_scope`: hr against Bosnian and Serbian, bg
against Macedonian, es against Asturian, zh against Cantonese and Wu…), the report gives the
rank AUC of the language's score: the chance that one of its sentences outranks one of the
neighbour's. 1.0 is a clean separation, 0.5 a coin toss. Any cut-off sits inside the
overlap this measures, so a low value means the model has not learned the difference,
whatever its detection and false-positive rates say. Round 2: hr against Bosnian/Serbian
0.92 for every model, against 0.99+ for hr against Slovene.

**By content (test evaluation, since 2026-12-08, not yet a target).** `by_content` gives each
language's detection rate on sentences without digits, with digits, and, for languages not
written in Latin script, with Latin-script words and with both. On FLORES+, round-3 B
detected about 90% of bg and ru sentences with both digits and Latin words against 98–99%
of plain ones; A1 detected all of them. Round-4 B1 and B2 decide whether bg and ru get a
training-only pool of such sentences in round 5.

Every result is also reported by original source (DGT, Common Voice, FineWeb2, Leipzig…),
by sentence length (< 20, 20–49, 50–99, ≥ 100 characters), and on test sentences cut to
their first 20 and 50 characters.

A model is **accepted** when it meets every blocking target on the test split, scored
once. Out-of-corpus results (section 5) are reported next to it but do not block
acceptance in this first round.

## 3. Training policy

- **Data**: every privacy-treated sentence of the Hugging Face dataset is a
  single-language example (about 881,000 sentences, about 21,000 per language in the
  training split). Train/validation/test assignment is fixed by source-document group
  before anything else (80/10/10).
- **Mixed examples**: training mixes are generated afresh at every epoch from training
  sentences only, so the model sees new combinations each time. They make up 30% of each
  epoch. Each mix joins one complete sentence from each of 2, 3, 4 or 5 different
  languages in random order, in shares of 50/30/15/5%. Only sentences of 20–180
  characters and at most 80 UTF-8 bytes are mixed, so that five of them fit in the byte
  Transformer's 512-byte window. Validation and test use fixed mixes (1,000 per
  language per split). Going beyond five languages is reconsidered only if the 4- and
  5-language targets are met and real data shows longer mixes.
- **Batches and learning rate**: A1 and A2 use batches of 256 and halve the learning
  rate when the validation score stops improving. B uses batches of 128, a linear
  warm-up, then a cosine decay.
- **When to stop**: after each epoch validation is read by the fixed rule (section 4) and the
  macro-F1 (F1 per language, averaged) is computed. Training stops when it has not
  improved by at least 0.001 for 3 epochs, or at the route's epoch limit (A1: 20,
  A2 and B: 30). The checkpoint with the best validation macro-F1 is kept.
- **How many sentences are enough**: a learning curve (25%, 50% and 100% of the
  training sentences) shows whether more than 30,000 sentences per language would still
  help. If the score is still rising at 100%, more data is worth acquiring.

## 4. Decision rule

A language is named when its score is **at least 0.5** and **at least 0.2 above every language
left out**. So 52% Bokmål against 48% Nynorsk is a coin toss and names neither, while a mix in
which both reach 0.9 names both. `other` follows the same rule; where a model has no output of
its own for it (`other` = 1 − the highest score), it does not compete with the languages. A
cluster (nb|nn, hr|bos|srp) is reported by its name when its presence reaches 0.5 and none of its
members is named. The code is `src/langid32/common/decision.py`.

The two values were chosen in advance, for every language, model and outside tool, and are never
adjusted to a result. The 0.1% false-positive figure of section 2 is therefore a **target the
model is measured against**, not something the decision rule is built to reach.

Up to round 14, each language had its own cut-off, the lowest score giving at most 0.1% false
positives on validation, and Croatian had one more against Bosnian and Serbian. That built the
0.1% into the decision instead of measuring it. Those cut-offs were dropped on 2026-12-16;
older checkpoints still contain them and they are ignored. Figures published before that date
were read with them, including the best-tool values behind `config/targets-per-language.json`,
which are unchanged.

## 5. Out-of-corpus tests

1. **Wikipedia article "Wikipedia"**, in the 34 languages and 21 out-of-scope ones,
   fetched through the MediaWiki API at a recorded revision
   (`evaluation/eval_wikipedia.py`). Out-of-scope languages are chosen to probe
   - close relatives of in-scope languages: Galician, Occitan, Luxembourgish,
     Afrikaans, Faroese, Bosnian, Serbian, Macedonian, Ukrainian, Belarusian,
     Scottish Gaelic, Welsh, Cantonese;
   - unrelated languages in an in-scope script: Persian, Urdu, Basque, Albanian,
     Indonesian, Vietnamese;
   - unseen scripts: Hindi, Thai.

   Sentences that also occur in the training corpus are removed (the corpus contains
   Leipzig Wikipedia text). Sentences and paragraphs are both scored.
2. **FLORES+ devtest** (`evaluation/eval_flores.py`): the same 1,012 sentences in every
   language, which makes languages directly comparable. The dataset is gated: accept its
   terms once on Hugging Face before running.

For an in-scope language, the report gives the detection rate, the wrong-language rate
and the no-language rate. For an out-of-scope language, it gives the **rejection rate**
(no language detected) and which in-scope languages the model detected instead.

The models are not trained on any out-of-scope text, so in this first round rejection
is measured, not required. If close relatives are mostly absorbed (for example
Galician detected as Portuguese), the next step is to add out-of-scope sentences to
training with all 34 targets at 0, after which the target becomes ≥ 95% rejection for
unseen scripts and languages with no in-scope relative.

## 6. Comparison with other language-identification tools

The same test split, FLORES+ devtest, Wikipedia article and acceptance criteria are run on
local copies of widely used tools (`src/langid32/baselines.py`):

| Baseline | What it is |
|---|---|
| `fasttext-lid176` | fastText lid.176 (Meta, 2017), 176 languages |
| `glotlid-v4` | GlotLID v4 (CIS LMU), ~2,100 varieties |
| `openlid-v2` | OpenLID v2, ~200 languages |
| `nllb-lid218` | NLLB language identifier (Meta, 2022), 218 languages |
| `langid-py` | langid.py, 97 languages |
| `lingua` | Lingua 2.x, 75 languages (no Maltese) |
| `cld2` | Compact Language Detector 2, up to three languages with text shares |
| `cld3` | Compact Language Detector 3 (Google), 107 languages, up to three languages with text shares |

Each tool's labels are mapped onto our columns (summing a tool's variants of one language,
e.g. Norwegian `no`/`nob` → nb, Arabic varieties → ar); every other language it can name goes
to `other`. Each tool is scored twice: **top-1**, its single best label as normally used, and
**fixed rule**, its full probability vector read by the rule of section 4, as for our models,
which lets it report several languages for a mix.

Caveats: these tools were trained on other data and label sets. FLORES+ is the standard
benchmark several of them were developed against, so their FLORES+ figures may be
optimistic; our test split and the Wikipedia article are new to all of them.

CLD3's Python binding (`gcld3`) has no wheels for current Python versions and needs
protobuf and the Python headers to build. Where it is not installed, CLD3 is scored on another
machine and its answers looked up by text (`src/langid32/cld3_remote.py`): record the texts
with `LANGID32_CLD3_RECORD=<file>`, score them there with `python cld3_remote.py texts.jsonl
table.jsonl`, then rerun the usual commands with `LANGID32_CLD3_TABLE=<table>`. Round 1 was
scored that way on a Windows 10 machine under Cygwin. Its throughput is not taken from
that machine: CLD3's C++ sources are compiled on the reference Mac and timed directly
(`tools/bench/`), and the per-text cost of a Python binding and of our wrapper, measured for
CLD2, is added. `evaluation/speed_probe.py` (tools through Python) and `tools/bench` (pure C++)
time the same texts on several machines; `evaluation/time_models.py` does the same for our
checkpoints on CPU.

    .venv/bin/python evaluation/evaluate_model.py --checkpoint baseline:glotlid-v4 --data runs/training-data --output runs/baselines/glotlid-v4/test-report
    .venv/bin/python evaluation/compare_models.py --reports runs/*/test-report.json runs/baselines/*/test-report.json --output runs/compare/comparison.md

## 7. Checking corpus labels with other tools

The same tools, plus OpenLID v3 and specialised identifiers for the hardest groups, can score
every corpus sentence to find labels that may be wrong:

```sh
.venv/bin/python corpus/score_corpus_with_baselines.py score --data <hf>/data   # one Parquet per tool and language
.venv/bin/python corpus/score_specialised.py --data <hf>/data                   # SLIDE (da/nb/nn/sv), preBIJ (hr)
.venv/bin/python corpus/score_corpus_with_baselines.py build --data <hf>/data   # eval-data/lid-scores/lid-scores.sqlite
.venv/bin/python corpus/consensus_report.py                                     # runs/consensus/consensus.md
.venv/bin/python corpus/score_corpus_with_baselines.py export                   # one CSV row per sentence
```

Only tools able to name a sentence's language vote on it; an "unknown" answer abstains.
RoBERTo-v2 (bs/hr/sr) was tried and dropped: it leans to Serbian on plain Croatian text.
NLLB calls many Chinese and Japanese sentences Cantonese and should not vote on zh or ja.
The pipeline acts on one result of this review: the close-language agreement check for
nb/nn ([configuration](../corpus/configuration-2026-12-22.md#close-language-agreement-check)).
The `Export sentence provenance` workflow recovers each sentence's source URL or document
id from the encrypted candidate checkpoint, for judging labels by where the text came from.

