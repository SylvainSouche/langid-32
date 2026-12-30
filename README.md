# langid-32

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

- **Dataset:** [SylvainSouche/langid-32](https://huggingface.co/datasets/SylvainSouche/langid-32) on Hugging Face.
- **Languages:** the 24 official EU languages, plus Arabic, Catalan, Chinese, Icelandic, Japanese,
  Korean, Norwegian Bokmål, Norwegian Nynorsk, Russian and Turkish. Anything else is `other`.
- **Output:** one independent score per language, so a text that mixes languages can get several.

## Start

```sh
pip install -e ".[train]"
langid32 dataset download
langid32 train
```

[Three ways to work with the project](docs/routes.md): with your own GitHub repository, with a clone
only, or with a fork.

## Where things are

| Folder | What it does | Reads | Produces |
|---|---|---|---|
| [`corpus/`](corpus/README.md) | Acquires, cleans, scores, selects and publishes sentences | public sources | the Hugging Face dataset |
| [`training/`](training/README.md) | Prepares the splits, trains, quantises and exports models | the dataset | checkpoints and runtime files |
| [`evaluation/`](evaluation/README.md) | Scores our models and other tools on the same tests | checkpoints, test sets | reports |
| [`ci/`](ci/README.md) | Tooling for GitHub Actions: encrypted checkpoints, job queue, triggers | | |

These folders hold the commands. The code they share is the Python package in `src/langid32/`,
split the same way (`common`, `corpus`, `training`, `evaluation`), plus `runtime.py`: the
pure-Python inference module, which needs only NumPy, and `segment.py`, which
[finds where each language is](docs/split-languages.md) in a text.

`tests/` follows the same split. `config/` holds the settings of all stages, and `docs/` starts with an
[index](docs/README.md).

Two rules keep the stages apart, checked by `tests/test_boundaries.py`:

- corpus and training meet only through the published dataset: neither imports the other;
- evaluation may load models, but training never imports evaluation.

## Models

| Route | Design |
|---|---|
| A1 | hashed character n-grams, linear classifier |
| A2 | hashed character n-gram embeddings, one hidden layer |
| B2 | byte-level Transformer |

A2 and B2 are published ([A2](https://huggingface.co/SylvainSouche/langid-32-a2), [B2](https://huggingface.co/SylvainSouche/langid-32-b2)). Both run in the
[browser demo](https://huggingface.co/spaces/SylvainSouche/langid-32-live). Results and comparisons with other
identifiers are in the [model documentation](docs/models/README.md).

For long texts and texts that change language, `split_languages` returns the text in pieces of one language each:
[how to use it](docs/split-languages.md).

## Install and test

```sh
python -m pip install -e ".[train,dev]"
python -m pytest -q
```

## Rights and contact

Code is under the [MIT licence](LICENSE). Each source keeps its own licence and attribution; see the
[source register](docs/source-register.md), the
[attributions](https://huggingface.co/datasets/SylvainSouche/langid-32/blob/main/ATTRIBUTION.md) and the
[terms of use](docs/terms-of-use.md). By choice, the project uses no data from the Mozilla Data
Collective.

For questions, and for copyright, privacy or removal requests, write to
[abuse@souche.fr](mailto:abuse@souche.fr); see [notice and takedown](docs/notice-and-takedown.md).
