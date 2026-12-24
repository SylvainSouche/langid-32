> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# The three models: design, training, lineage

Three model families ("routes") are trained on the same data with the same objective and
evaluated identically. They are deliberately different in kind, from a linear model to a
small Transformer, to see how much model is needed for 34 languages. Literature keys refer
to [references](../../models/references.md).

## What all three share

**Task: language presence, not language choice.** Each model outputs one independent score
per language (34 columns, plus `other` from the 2026-12-07 release), trained with a sigmoid
and binary cross-entropy, instead of one softmax over languages. A French/English excerpt
should score high on both. This follows the multi-label view of mixed text in [Lui2014]
(languages present in a document) and [Burchell2024] (sentence-level multi-label tagging),
and SLIDE's argument that one sentence can be valid in several close languages
[Fedorova2025]. Most deployed identifiers ([Joulin2017], GlotLID, OpenLID, NLLB) use a
softmax; this is the main departure from them.

**Data.** The published corpus: about 25,000 sentences per language from curated sources
(Leipzig news and Wikipedia, ParlaMint, DGT, FineWeb-2 and others), selected by a quality
score (JQL), split 80/10/10 by source document so that no document spans two splits. From
the 2026-12-07 release: Bokmål/Nynorsk mislabels removed by detector agreement, plus 96
out-of-scope languages for `other`.

**Mixed-language training.** 30% of each epoch is made of excerpts that join 2 to 5
sentences of different languages (shares 50/30/15/5%), each sentence 20–180 characters,
regenerated every epoch from training sentences only. Validation and test mixes are fixed.
Training on synthetic mixes follows CMX [Zhang2018], which was trained for code-mixed text.

**Augmentation** (from the 2026-12-07 release): name-only fragments (places, products, given
names, numbers) labelled with no language; 3% of sentences with 1–2 such names inserted;
2% of Latin-script sentences without diacritics. This teaches what is not language
evidence, a known failure of n-gram identifiers on short text [Baldwin2010].

**Out of scope.** Sentences from 96 other languages (FineWeb-2, each re-identified by
GlotLID) are labelled `other` only. Close neighbours (Galician, Bosnian, Faroese, Ukrainian,
Scots…) are emphasised: 4,000 sentences each, against 1,000 for distant languages. Where
writing cannot tell two varieties apart (Scots/English), the in-scope column is left
untrained instead of being taught a wrong "no". Ten distant languages are held out of
training to measure generalisation; since round 4 no neighbour is, because a neighbour the
evaluation counts as a false positive must be trained. OpenLID-v3's "not a language" class [Fedorova2026] is the closest
precedent; the large identifiers instead give each neighbour its own label.

**Decision rule.** A language is named when its score is at least 0.5 and at least 0.2 above every
language left out, for every language and model ([policy](evaluation-policy-2026-12-22.md), section 4).
Up to round 14 each language had its own cut-off, tuned on validation.

**Selection and stopping.** AdamW; the checkpoint with the best validation macro-F1
is kept; training stops after 3 epochs without a gain of 0.001. The test split
is scored once, after training.

## A1 — hashed character n-grams, linear model

| | |
|---|---|
| Input | Character n-grams of length 2–5 with `^`/`$` boundaries, counted |
| Features | BLAKE2b hash into 65,536 buckets (no vocabulary file) |
| Model | One linear layer, 65,536 × 34 (+ bias) |
| Parameters | 2,228,258 (2,293,795 with `other`); 8.9 MB FP32 |
| Training | Learning rate 0.002, batch 256, up to 20 epochs, halved on plateau |

**Lineage.** Character n-gram profiles are the oldest working method for language
identification [Cavnar1994, Dunning1994]; langid.py and CLD2 are refined versions with
selected features and naive Bayes or lookup tables [Lui2012, CLD2]. The hashing trick
[Weinberger2009] removes the vocabulary.

**How it follows.** Same features as these tools: short character sequences, which carry
most of the signal for European languages and work on any script.

**How it diverges.** Discriminatively trained (logistic regression), not generative like
naive Bayes; independent sigmoid outputs; trained on mixes. It is the simplest possible
model on this input, and therefore the baseline that the other two must beat to justify
themselves.

## A2 — hashed n-gram embeddings (fastText-like)

| | |
|---|---|
| Input | Same n-grams as A1 |
| Features | BLAKE2b hash into 32,768 buckets |
| Model | 32-dimensional embedding per bucket, averaged (EmbeddingBag), then a linear layer 32 → 34 |
| Parameters | 1,049,698 (1,049,731 with `other`); 4.2 MB FP32 |
| Training | Learning rate 0.01, batch 256, up to 30 epochs, halved on plateau |

**Lineage.** This is the fastText classifier [Joulin2017] restricted to character n-grams,
and very close to CMX and CLD3 [Zhang2018, CLD3], which also embed hashed character
n-grams and pool them. It is the architecture behind lid.176, GlotLID, OpenLID and
NLLB-LID.

**How it follows.** Same structure: hashed n-grams, a small embedding, averaging, linear
output. Same reason: speed and robustness.

**How it diverges.** Much smaller: 32,768 buckets of 32 dimensions for 34 languages, against millions of
n-gram buckets plus a word vocabulary for 176–2,000 languages.
No word features (words do not generalise across the spelling variation of close
languages, and they cost the most memory). Sigmoid presence outputs and mixed training
instead of a softmax. The question it answers: how much of GlotLID's accuracy on 34
languages survives at 1/200th of the size?

## B — byte-level Transformer

| | |
|---|---|
| Input | Raw UTF-8 bytes, first 512 bytes, with a CLS token |
| Model | Byte embedding (259 ids) + learned positions; 4 pre-LayerNorm encoder blocks, width 128, 4 heads, feed-forward 384, GELU, dropout 0.1; linear head on CLS |
| Parameters | 764,962 (765,091 with `other`); 3.1 MB FP32 |
| Training | Learning rate 5e-4, warm-up 1,000 steps then cosine, batch 128 capped at 16,384 bytes, up to 30 epochs |

**Lineage.** The Transformer encoder [Vaswani2017] with pre-LayerNorm blocks [Xiong2020],
reading bytes instead of tokens as in ByT5 and CANINE [Xue2022, Clark2022].

**How it follows.** No tokeniser and no vocabulary: every script is covered by the same
256 byte values, which suits a set that includes Arabic, Chinese, Japanese and Korean.

**How it diverges.** Tiny (0.76 M parameters against hundreds of millions for ByT5) and
trained from scratch on this task only, without pre-training. Unlike the n-gram models, it
sees order and position, so it can in principle find where one language stops and another
starts. That is the bet: better mixes and boundaries in exchange for more compute per text.

## What round 1 says about the routes

From [results](results-2026-12.md): A1 has the best macro-F1 and mixes; A2 is close at half the size
and the best on close pairs; B is not yet comparable (stopped at a third of its schedule).
Round 2 retrains all three on the cleaned release with `other` and augmentation. A route is
dropped from publication if another route is better on every blocking criterion and not
larger.

## What will be published for each model

- The weights (`safetensors`), the class list and the
  feature settings (n-gram range, buckets, hash key).
- A model card: intended use, the 34 languages and `other`, the full test report, the
  targets met and missed, the comparison table, and the known weak points (nb/nn, short
  text).
- Code to run it, and from round 2 on, a version that runs without PyTorch
  ([evolution](evolution.md)).
