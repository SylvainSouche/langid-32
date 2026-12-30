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

Three small models that identify 34 languages: the 24 official EU languages, plus Arabic, Catalan, Icelandic, Japanese, Korean, Russian, Turkish, Chinese, and Norwegian Bokmål and Nynorsk as two languages. They can name several languages in one text, and answer `other`
for a language outside the 34.

| Model | How it works | Size, 8-bit | Best for |
|---|---|---:|---|
| **A1** | Counts groups of characters; one layer | 2.4 MB | Speed and size |
| **A2** | Groups of characters, with one hidden layer | 4.5 MB | Texts in one language; a balance of speed and accuracy |
| **B2** | Reads bytes in order; a small Transformer | 3.3 MB | Accuracy, above all on mixes of short sentences; slower |

**A2 and B2 are published**: [langid-32-a2](https://huggingface.co/SylvainSouche/langid-32-a2) and
[langid-32-b2](https://huggingface.co/SylvainSouche/langid-32-b2). You can try both in the
[browser demo](https://huggingface.co/spaces/SylvainSouche/langid-32-live). You can train all three yourself:
see [the guide](../routes.md#choosing-and-changing-a-model).

| Page | What it covers |
|---|---|
| [Objectives](objectives.md) | What the models must do, with the target values |
| [Design](design.md) | How each model works, and what it takes from earlier work |
| [Results](results.md) | The three models on the same test |
| [Existing identifiers](landscape.md) | The other tools, what they need, and how A2 compares |
| [References](references.md) | Works cited |

For long texts and texts that change language, [`split_languages`](../split-languages.md) uses A2 and B2 together to find where each
language is.

How the models are judged is in the [evaluation policy](../evaluation-policy.md), and how they are trained in
[training](../training-pipeline.md).
