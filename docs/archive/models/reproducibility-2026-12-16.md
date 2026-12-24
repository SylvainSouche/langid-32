> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# What changes from one run to the next

Anyone can run the whole process again, from the sources to the models. Two runs do not have to
give the same result: new sources, new filters, new sentences and new test sentences are normal.

| | From one run to the next |
|---|---|
| Sources | Read as they are on the day. The version read is recorded for most of them. |
| Filters and settings | Can change. Each release records the settings it was made with. |
| Sentences, test sentences included | Can change. |
| Random draws | Fixed seeds: the same input and settings give the same selection. |
| Models | Can differ slightly, even on the same data: graphics cards do not always calculate in the same order. |

## Rules that hold in every run

- **No training on the test.** No training text repeats a validation or test text of the same run.
  The training set is built without them. The only exception is a few strings of names,
  which the name examples of both sides can share.
- **The test is not adjusted to the result.** A filter applies to all the data because it makes the
  data better, never because a model fails on some sentences. The criteria of the
  [evaluation policy](evaluation-policy-2026-12-22.md) do not change with the test sentences.
- **Models are compared on the same test.** When the test sentences have changed, the previous
  model is scored again on the new ones. Scores of two runs with different tests are not compared.

## Where we are

Rounds 2 to 15 kept the same single-language test sentences for the 34 languages, so their scores
can be compared. This was a choice for those rounds, not a rule for the next ones. The lists in
`config/frozen-rows/` serve the same purpose for Bosnian and Serbian in round 15.

## Possible later step

One fixed benchmark dataset, published separately, with a check in the pipeline that no training
text is one of its sentences. This is not decided.
