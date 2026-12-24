> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Training pipeline

Training is downstream of the JQL-selected, privacy-treated per-language Parquets. It is not part of acquisition or JQL scoring and does not publish a dataset.

## Stage 1 — build training Parquets

Input: the 34 per-language Parquets and `post-treatment-manifest.json` published in the
`data/` folder of the Hugging Face dataset. The manifest is mandatory: preparation
refuses an unfiltered directory.

    python -m pip install -e ".[train]"
    hf download SylvainSouche/langid-32 --repo-type dataset --include "data/*" --include "extra/*" --local-dir hf-dataset
    python training/prepare_training_dataset.py --input-dir hf-dataset/data --output-dir runs/training-data

The builder assigns source-document groups to train, validation or test (80/10/10), then
writes five Parquets:

- `monolingual.parquet`: every sentence, one-hot target, with its original source.
- `multilingual_2.parquet` … `multilingual_5.parquet`: fixed excerpts joining one complete
  sentence from each of 2–5 languages, used for validation and test. Only sentences of
  20–180 characters and ≤ 80 UTF-8 bytes are mixed, so five fit in the byte model's window.

### Out-of-scope set and augmentation

With `--out-of-scope-dir` (the `out_of_scope/` folder of the Hugging Face dataset), the
builder adds a 35th label, `other`, and these rows:

- **Out-of-scope sentences**: ~100 languages outside the 34 (`config/out-of-scope.toml`),
  close neighbours first (Faroese, Galician, Ukrainian, Bosnian, Afrikaans, Scots…) and
  distant languages and scripts. Labelled other = 1; columns listed in a language's `mask`
  are -1 (not trained or scored). Seen languages are split by source document; **held-out**
  languages go to the test split only, to measure whether `other` generalises. Since round 4
  only distant languages are held out: a neighbour that the evaluation would count as a false
  positive for an in-scope language (Asturian for es, Wu for zh) is trained.
- **Name-only fragments** (`config/name-fragments.txt`, plus numbers, dates and codes):
  every label 0. **Names inserted**: copies of 3% of the sentences with one or two names
  inserted, keeping their label. **Accents removed**: copies of 2% of the Latin-script
  sentences with diacritics stripped, keeping their label. Names are split between training
  and evaluation by hash, so test fragments use names never seen in training.

Mixes may include an out-of-scope sentence (labelled other = 1). Rows with a masked column
are never mixed.

**Length balance (round 4, every route).** No source may be long text only, or its length
becomes a shortcut for its language. Each epoch, every (language, source) group with fewer
than 15% of its rows at 10-50 characters, or 40% at 51-150, gets enough of its longer rows
replaced by an excerpt of that length, cut at word boundaries
(`[training.length_balance]`). FineWeb-2 paragraphs (99% over 150 characters) end up about
15% / 40% / 45% long; sentence sources such as Leipzig are barely touched.

The out-of-scope set is built by the `Out-of-scope corpus to Hugging Face` workflow:
FineWeb-2 (ODC-BY 1.0) documents are split into sentences, filtered for length and noise,
screened for privacy (only clean sentences kept), de-duplicated, and each sentence must be
identified as its document's language by GlotLID, which drops English or other in-scope
sentences embedded in those pages. Per language: 4,000 sentences for neighbours, 1,000 for
distant languages, 1,000 for held-out ones, at most three per document.

    python corpus/acquire_out_of_scope.py acquire --out work/oos      # or --chunk i/n
    python corpus/acquire_out_of_scope.py assemble --inputs work/oos --out hf-dataset/out_of_scope
    python training/prepare_training_dataset.py --input-dir hf-dataset/data \
        --out-of-scope-dir hf-dataset/out_of_scope --output-dir runs/training-data

## Multi-label target

Each record has a `labels` vector in the manifest's `language_order` (34 languages, plus
`other` when the out-of-scope set is used): 1 for every language present, 0 for absent,
-1 for a column not trained or scored on that row. The loss averages over known cells only. Outputs are independent presence probabilities and do not sum to
100%: a French/English excerpt targets French = 1 and English = 1.

## Stage 2 — train a route

    langid32-train --route a1 --data runs/training-data --output runs/a1
    langid32-train --route a2 --data runs/training-data --output runs/a2
    langid32-train --route b  --data runs/training-data --output runs/b

| Route | Model | Features |
|---|---|---|
| A1 | Sparse character n-gram logistic regression | Hashed 2–5 character n-gram counts |
| A2 | Character n-gram EmbeddingBag | Hashed n-grams, 32-dimensional mean pooling |
| B | Byte-level Transformer | UTF-8 bytes, CLS token, four encoder blocks |

Training follows [the evaluation policy](evaluation-policy-2026-12-22.md): training mixes are
regenerated every epoch (30% of each epoch), validation is read by the fixed decision rule
after every epoch, and training stops when validation macro-F1 has not improved
by 0.001 for three epochs. `best.pt` holds the best epoch;
`training-report.json` holds the history and the validation report.
`--train-fraction 0.25` (or 0.5) trains on a share of the sentences for learning curves.

## Stage 3 — evaluate

    python evaluation/evaluate_model.py --checkpoint runs/a1/best.pt --data runs/training-data --output runs/a1/test-report
    python evaluation/eval_wikipedia.py --checkpoints runs/*/best.pt --corpus-dir hf-dataset/data --output runs/wikipedia
    python evaluation/eval_flores.py --checkpoints runs/*/best.pt --corpus-dir hf-dataset/data --output runs/flores

`evaluate_model.py` scores the frozen test split and checks every acceptance target.
The two out-of-corpus scripts report detection for the 34 languages and rejection for
the out-of-scope ones. FLORES+ is gated: accept its terms on Hugging Face first.

## On GitHub Actions

`Prepare dataset and train three language-ID routes` downloads the Hugging Face dataset
at a chosen revision, runs stages 1–3 and uploads encrypted checkpoints plus
metadata-only reports. Prepared data is not release-cleared, and this workflow does not
publish models.
