# langid-32

A small, reproducible language identifier for 34 languages, with the corpus it is trained on
and the tests it is judged by.

- **Dataset:** [SylvainSouche/langid-32](https://huggingface.co/datasets/SylvainSouche/langid-32) on Hugging Face.
- **Languages:** the 24 official EU languages, plus Arabic, Catalan, Chinese, Icelandic, Japanese,
  Korean, Norwegian Bokmål, Norwegian Nynorsk, Russian and Turkish. Anything else is `other`.
- **Output:** one independent score per language, so a text that mixes languages can get several.

## Where things are

| Folder | What it does | Reads | Produces |
|---|---|---|---|
| [`corpus/`](corpus/README.md) | Acquires, cleans, scores, selects and publishes sentences | public sources | the Hugging Face dataset |
| [`training/`](training/README.md) | Prepares the splits, trains, quantises and exports models | the dataset | checkpoints and runtime files |
| [`evaluation/`](evaluation/README.md) | Scores our models and other tools on the same tests | checkpoints, test sets | reports |
| [`ci/`](ci/README.md) | Tooling for GitHub Actions: encrypted checkpoints, job queue, triggers | | |

These folders hold the commands. The code they share is the Python package in `src/langid32/`,
split the same way (`common`, `corpus`, `training`, `evaluation`), plus `runtime.py`: the
pure-Python inference module, which needs only NumPy.

`tests/` follows the same split. `config/` holds the settings of all stages, and `docs/` has an
[index by stage](docs/README.md).

Two rules keep the stages apart, checked by `tests/test_boundaries.py`:

- corpus and training meet only through the published dataset: neither imports the other;
- evaluation may load models, but training never imports evaluation.

## Models

| Route | Design |
|---|---|
| A1 | hashed character n-grams, linear classifier |
| A2 | hashed character n-gram embeddings, one hidden layer |
| B2 | byte-level Transformer |

Results and comparisons with other identifiers are in the [model documentation](docs/models/README.md).

## Install and test

```sh
python -m pip install -e ".[train,dev]"
python -m pytest -q
```

## Rights and contact

Code is under the [MIT licence](LICENSE). Each source keeps its own licence and attribution; see the
[source register](docs/source-register.md), the
[attribution register](docs/source-attribution-register.md) and the
[terms of use](docs/terms-of-use.md). By choice, the project uses no data from the Mozilla Data
Collective.

For questions, and for copyright, privacy or removal requests, write to
[abuse@souche.fr](mailto:abuse@souche.fr); see [notice and takedown](docs/notice-and-takedown.md).
