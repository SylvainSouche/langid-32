# Training

From the published dataset to a model. `langid32 train` does all of this ([guide](routes.md)); this page describes the
steps and how to run them one by one. The models themselves are described in [their design](models/design.md).

## 1. Prepare the data

Input: the 34 per-language Parquets and `post-treatment-manifest.json` published in the
`data/` folder of the Hugging Face dataset. The manifest is mandatory: preparation
refuses an unfiltered directory.

    python -m pip install -e ".[train]"
    hf download SylvainSouche/langid-32 --repo-type dataset --include "data/*" --include "extra/*" --local-dir hf-dataset
    python training/prepare_training_dataset.py --input-dir hf-dataset/data --output-dir runs/training-data

Sentences are assigned to training, validation or test (80/10/10) **by source document**, so that no document is on two
sides. The builder then writes:

- `monolingual.parquet`: every sentence, with its language and source;
- `multilingual_2.parquet` to `multilingual_5.parquet`: fixed mixes for validation and test, one complete sentence from
  each of 2 to 5 languages. Only sentences of 20 to 180 characters and at most 80 bytes are mixed, so that five fit in
  the 512 bytes the byte model reads.

### Other languages and altered copies

With `--out-of-scope-dir` (the `out_of_scope/` folder of the dataset), the builder adds the label `other` and these rows:

- **Sentences in other languages** (`config/out-of-scope.toml`): close neighbours of ours first, such as Faroese,
  Galician, Ukrainian and Bosnian, then distant languages and scripts. Ten distant languages are kept for the test only,
  to measure whether `other` works on a language never seen. Every neighbour is trained.
- **Names only** (`config/name-fragments.txt`, with numbers, dates and codes): no language is right.
- **Names inserted:** copies of 3% of the sentences with one or two names added, and the same label.
- **Accents removed:** copies of 2% of the sentences in Latin script, and the same label.

Names are divided between training and evaluation, so the test uses names never seen in training.

```sh
python corpus/acquire_out_of_scope.py acquire --out work/oos      # or --chunk i/n
python corpus/acquire_out_of_scope.py assemble --inputs work/oos --out hf-dataset/out_of_scope
python training/prepare_training_dataset.py --input-dir hf-dataset/data \
    --out-of-scope-dir hf-dataset/out_of_scope --output-dir runs/training-data
```

### Labels

Each row has one value per language of the manifest's `language_order`, `other` included: 1 when the language is present,
0 when it is not, and -1 when it is neither trained nor scored for that row. Optionally, Croatian, Bosnian and Serbian
sentences get [every language they fit](shared-labels.md).

## 2. Train

```sh
langid32-train --route a2 --data runs/training-data --output runs/a2
```

- **Mixes:** 30% of each pass over the data are mixes of 2 to 5 languages, made afresh each time from training sentences
  (50, 30, 15 and 5% of them).
- **Lengths:** no source may have long texts only, or its length would give its language away. A source and language with
  too few short texts gets some of its long ones replaced by an excerpt (`[training.length_balance]`). The stricter
  [even lengths](text-lengths.md) need extra material.
- **Other languages:** each pass draws up to 160,000 of their sentences, besides those that
  [near languages](near-languages.md) always use.
- **Loss:** binary cross-entropy for each language separately, over the known values.
- **Stopping:** after each pass, validation is read with the [fixed rule](evaluation-policy.md#3-decision-rule).
  Training stops when the score has not improved by 0.001 for a few passes (three by default), and the best pass is kept in
  `best.pt`. `training-report.json` has the history.

`--train-fraction 0.25` trains on a share of the sentences, to see whether more data would still help.

Long trainings on several machines can go through the [task runner](tasks.md).

## 3. Compress and export

```sh
python training/quantize_checkpoint.py --checkpoint runs/a2/best.pt --data runs/training-data \
    --output runs/a2/best-int8.pt
python training/export_model.py --checkpoint runs/a2/best-int8.pt --output runs/a2/a2-int8.safetensors
```

The exported file is read by `src/langid32/runtime.py`, which needs NumPy only.

## 4. Evaluate

```sh
python evaluation/evaluate_model.py --checkpoint runs/a2/best.pt --data runs/training-data --output runs/a2/test-report
```

This scores the test and checks every target. The other tests are in [evaluation](../evaluation/README.md).

## On GitHub Actions

The workflow *Prepare dataset and train three language-ID routes*, started by hand, runs the preparation, the training
and the evaluation, and keeps the models encrypted. The machines have no graphics card and stop after six hours. It
publishes nothing.
