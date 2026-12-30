# Design of the models

The three models read the same data and answer in the same way. They differ in how much they see of a text: A1 and A2 see
which groups of characters occur, B2 also sees their order. Keys in brackets refer to the [references](references.md).

## What they share

- **One score per language, not a choice between languages.** Each language has its own score between 0 and 1, trained
  with binary cross-entropy, so a French and English text can score high on both. This follows work on texts in several
  languages [Lui2014, Burchell2024] and on sentences that are valid in several close ones [Fedorova2025]. Most
  identifiers instead share 100% between all languages [Joulin2017].
- **Trained on mixes.** 30% of the training texts join sentences in 2 to 5 languages, as CMX did for mixed text
  [Zhang2018].
- **Groups of close languages.** One extra score says "Bokmål or Nynorsk", another "Croatian, Bosnian or Serbian". When no
  member of the group is certain, the answer is the name of the group.
- **Text that shows no language** (names, numbers, codes) is part of the training, a known weakness of models based on
  character groups [Baldwin2010].

The settings are in [`config/models.toml`](../../config/models.toml); [training](../training-pipeline.md) gives the steps.

| | A1 | A2 | B2 |
|---|---|---|---|
| Reads | Groups of 2 to 5 characters | Groups of 2 to 5 characters | Up to 512 bytes per call; split longer text into sentences first |
| Network | One linear layer | Average of 32-number embeddings, one hidden layer of 512 | Transformer: 6 layers, width 224, 7 heads |
| Slots for character groups | 65,536 | 131,072 | – |
| Parameters | about 2.4 million | 4.2 million | 3.2 million |
| `other` | A score of its own | Computed: high when no language scores high | A score of its own |

## A1: counts of character groups

A text is cut into groups of 2 to 5 characters, with marks at both ends. Each group is given a slot by a hash function
(BLAKE2b), so no vocabulary has to be stored [Weinberger2009]. The counts go through one linear layer. The model kept is
the average of several passes around the best one.

Character groups are the oldest method that works for this task [Cavnar1994, Dunning1994], also used by langid.py and CLD2
[Lui2012, CLD2]. A1 is the simplest model possible on them, and the reference the two others must beat.

## A2: embeddings of character groups

The groups are the same, but each slot holds 32 numbers instead of one weight per language. They are averaged over the
text, then go through a hidden layer.

This is close to fastText [Joulin2017], used by lid.176, GlotLID, OpenLID and NLLB, and to CMX and CLD3 [Zhang2018, CLD3].
It is far smaller than the first four, has no features for whole words, and adds the hidden layer.

**With shared labels.** The published A2 is the variant `a2-shared`. It also has scores for eight close languages outside the 34
(Bosnian, Serbian in Latin script, Galician, Asturian, Aragonese, Occitan, Faroese and Cantonese) and learned from
sentences labelled with [every language they fit](../shared-labels.md).

**Limits that come from the design.** Averaging dilutes a single telling word, and the shorter part of a mixed text. As
`other` means "nothing scores high", a clear French sentence hides an unknown language beside it.

## B2: a Transformer that reads bytes

B2 reads the raw UTF-8 bytes, without a vocabulary, as ByT5 and CANINE do [Xue2022, Clark2022]. The same 256 values cover
every script. It is a standard Transformer encoder [Vaswani2017, Xiong2020], trained from nothing on this task only.
It sees order, so it can find where one language stops and another starts. The price is speed.

It is trained in two steps: first on all languages, then for a few passes at a low learning rate, keeping the version that
best separates close languages.

**With shared labels.** The published B2 is the variant `b2-shared`: the same [labels](../shared-labels.md) and the same eight close
languages as `a2-shared`. Unlike A2, it keeps a trained score for `other`, so it can answer `other` beside a known language, and
name nothing in a list of names.

## Running them

`src/langid32/runtime.py` reads the three models with Python and NumPy only. B2 can also run on ONNX Runtime, which is faster
(`training/export_formats.py`). A model is one `safetensors` file: the weights, the
list of languages and the settings. To find where each language is in a text, see
[`split_languages`](../split-languages.md). Weights can be stored in 32 bits, 8 bits, or fewer: 3 for A2, 4 for B2.
