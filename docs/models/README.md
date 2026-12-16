# langid-32 models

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

Three small language identifiers for 34 languages (the 24 official EU languages plus
Arabic, Catalan, Icelandic, Japanese, Korean, Russian, Turkish, Chinese, and Bokmål and
Nynorsk separately), trained on the public langid-32 corpus.

**The aim is to do better with less**: on these 34 languages, match the best general
identifiers on single-language text, clearly beat them on mixed-language text, and say
"other language" when the text is none of the 34, with a model of a few megabytes that
runs without a deep learning framework, under the MIT licence.

| Page | What it covers |
|---|---|
| [Objectives](objectives.md) | Acceptance targets with their values, measurement precision, how far each target may move and under which rules, and the comparative "better with less" goals |
| [Landscape](landscape.md) | The existing identifiers: coverage, method, licence, what they need to run and what they achieve on our 34 languages |
| [Results](results.md) | Our three models against those tools, on accuracy and on resources, round by round |
| [Routes](routes.md) | The three models (A1, A2, B): design, training, the literature and precursor models they follow, and where they diverge |
| [History](history.md) | Every training run from round 1 to round 7: what changed, why, and what it gave |
| [Synthesis](synthesis.md) | Rounds 1 to 13 in one page, the candidates, and what to publish |
| [Evolution](evolution.md) | Making them lighter: no PyTorch, quantisation, pruning, distillation, and the evaluation still to add |
| [References](references.md) | Bibliography |

## Status (2026-12-07)

- **Round 1** (2026-12-06 release): the three models beat every tool on mixed-language
  text by more than 20 points and on overall macro-F1, but miss the single-language,
  nb/nn and out-of-scope targets. See [results](results.md#reading-round-1).
- **Round 2**: retraining on the 2026-12-07 release, with the Bokmål/Nynorsk cleanup, the
  `other` class and augmentation.
- The comparative goals and the leeway bands in [objectives](objectives.md) are
  **proposals** until confirmed.

## Related

- [Evaluation policy](../evaluation-policy.md): definitions of every criterion.
- [Training pipeline](../training-pipeline.md): commands to prepare data, train and evaluate.
- [Model design](../model-design.md): the architectures' exact shapes and parameter counts.
- Dataset card: on [Hugging Face](https://huggingface.co/datasets/SylvainSouche/langid-32), written at each publication from [its template](../../huggingface/README.template.md).
