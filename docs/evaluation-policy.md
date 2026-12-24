# Evaluation policy

How the models are judged: what they must predict, how their answers are read, and the results they must reach. The
criteria are fixed before the results are seen and are never changed to suit a model. The numbers are in the
`[evaluation]` section of the [configuration](configuration.md); how the models are trained is in
[training](training-pipeline.md).

## 1. What the models predict

Each model outputs 34 independent scores between 0 and 1, one per language. A score is
the model's confidence that the language is **present** in the input; scores do not add
up to 100%. A French/English excerpt should therefore score close to 1 for both French
and English.

A 35th answer, **`other`**, stands for any language outside the 34. It follows the same logic: a French sentence followed
by a Ukrainian one is French and `other`. Text that shows no language, such as a list of names, numbers or codes, should
get no answer at all.

Some varieties cannot be told apart reliably in writing: Scots from English, Hindi and Urdu in Latin script from English.
For those texts the English answer is neither trained nor scored. Bosnian and Latin-script Serbian are not in this case:
`hr` means standard Croatian, so they are `other`. So are written Cantonese and Wu.

**Sentences with two right answers.** Many sentences are correct Croatian and also correct Bosnian or
Serbian, so they are in scope and "other" at once. The test files each under one language. Where the word list
(`[evaluation].shared_words`) finds that a sentence filed as Croatian also fits Bosnian or Serbian, its `other` cell is not
scored; where one filed as Bosnian or Latin-script Serbian also fits Croatian, its Croatian cell is not scored. Naming both is
then right, and the filed language is still required. Mixes and altered copies follow the sentences they are made of. The
list reads the text only, so the rule is the same for every model, and the prepared test is not modified. A mix that really
contains Croatian and an out-of-scope sentence has always been labelled with both.

The reports also give the figures with only the filed language accepted (`shared_text`). The code is
`src/langid32/evaluation/shared_text.py`.

A language counts as **detected** when the fixed decision rule of section 3 names it. The rule
is the same for every language and every model, and nothing in it is tuned.

## 2. Acceptance criteria

The criteria and their target values are in the [objectives](models/objectives.md). They cover one-language text, short
text, false answers, mixes of 2 to 5 languages, close pairs, other languages, names and calibration. A model is **accepted**
when it meets every blocking target on the test, scored once.

The test sentences can change from one run to the next. Models are then compared on the same test only: see
[what changes from one run to the next](reproducibility.md).

The reports add measures that have no target:

- **Separation, without a threshold.** For each close pair, and for each of our languages against its neighbours outside
  the 34 (Croatian against Bosnian and Serbian, Chinese against Cantonese and Wu…), the chance that a sentence of the
  language scores higher than a sentence of the neighbour. 1.0 is a clean separation, 0.5 a coin toss. A low value means
  that the model has not learned the difference, wherever the limit is placed.
- **By content.** Detection on sentences with and without digits and, for languages in other scripts, with Latin words.
- **By source and by length**, and on the first 20 and 50 characters of each sentence.

## 3. Decision rule

A language is named when its score is **at least 0.5** and **at least 0.2 above every language
left out**. So 52% Bokmål against 48% Nynorsk is a coin toss and names neither, while a mix in
which both reach 0.9 names both. `other` follows the same rule; where a model has no output of
its own for it (`other` = 1 − the highest score), it does not compete with the languages. A
cluster (nb|nn, hr|bos|srp) is reported by its name when its presence reaches 0.5 and none of its
members is named. The code is `src/langid32/common/decision.py`.

The two values were chosen in advance, for every language, model and outside tool, and are never adjusted to a result. The
0.1% limit on false answers is therefore a **target the model is measured against**, not something the rule is built to
reach.

## 4. Tests

| Test | What it measures |
|---|---|
| **The project's test** | One tenth of the sentences, separated by source document before training: single sentences, mixes of 2 to 5 languages, other languages, names |
| **FLORES+ devtest** | The same 1,012 sentences in every language, so that languages can be compared; also about 190 languages outside the 34 |
| **CommonLID** | Lines of web pages, in ours and other languages |
| **Nordic DSL** | Danish, Swedish, Bokmål, Nynorsk, Icelandic and Faroese |
| **ParlaSent** | Croatian, Bosnian and Serbian, labelled by the country of the speaker |
| **Wikipedia** | The article "Wikipedia" in the 34 languages and 21 others |

Only the first decides acceptance. The others are public tests, used for testing only: never for training, and not
published again by the project. FLORES+ and CommonLID ask you to accept their terms first. Sentences of the Wikipedia test
that also occur in the training data are removed.

On text in another language, the result is the share of texts where none of our languages is named.

## 5. Comparison with other tools

The same tests are run on other identifiers. Their labels are mapped to ours: variants of one language are summed (for
example the varieties of Arabic), and any other language counts as `other`. Each tool is read twice:

- **fixed rule**: its scores, read by the rule of section 3, like our models;
- **best label**: its single best answer, as it is normally used. Tools whose scores are not probabilities are compared
  on this one.

A tool that knows fewer languages is scored on those it knows, and our models are then read on the same languages and
the same texts. How to add a tool is in [evaluation](../evaluation/README.md#benchmark-against-other-models), and what
the comparison shows is in [existing identifiers](models/landscape.md).

These tools were trained on other data. Several were developed with FLORES+, which may favour them there. Our own test
comes from the same sources as our training data, which favours our models.
