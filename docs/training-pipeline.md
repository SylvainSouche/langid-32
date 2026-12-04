# Training pipeline

Training is downstream of the JQL-selected, privacy-treated per-language Parquets. It is not part of acquisition or JQL scoring and does not publish a dataset.

## Stage 1 — prepare the training dataset

Input: exactly one Parquet per configured language plus the matching post-treatment-manifest.json. The manifest is mandatory: preparation refuses an unfiltered selection directory.

    python -m pip install -e ".[train]"
    python scripts/prepare_training_dataset.py --input-dir ./privacy-treated-languages --output-dir ./training-data

The command validates the language inventory, Parquet row counts against the privacy manifest, language labels and stable IDs. It writes shared train.jsonl, validation.jsonl and test.jsonl files plus a hash/count manifest. Every route consumes these exact same files.

Splits are deterministic from the configured seed. If a source-document/group identifier is present, all rows from that group stay in one split. Otherwise the stable row ID is used. The test split is frozen and must not be used for model selection. No records are added to replace privacy removals.

## Stage 2 — train one of three comparable routes

All routes use the same labels, prepared splits, optimizer/training loop and evaluation metrics.

| Route | Model | Features |
|---|---|---|
| A1 | Sparse character n-gram logistic regression | Hashed 2–5 character n-gram counts |
| A2 | Character n-gram EmbeddingBag | Hashed n-grams, 32-dimensional mean pooling |
| B | Byte-level Transformer | UTF-8 bytes, CLS token, four encoder blocks |

Run one route at a time:

    langid32-train --route a1 --data ./training-data --output ./runs/a1
    langid32-train --route a2 --data ./training-data --output ./runs/a2
    langid32-train --route b --data ./training-data --output ./runs/b

Each run writes best.pt (selected on validation loss only) and training-report.json. The trainer reports accuracy, macro-F1, per-class precision/recall/F1 and confusion matrix on validation. The frozen test split is not used by the current trainer; a separate final evaluation must be run only after model and hyperparameter choices are locked.

## Reproducibility and boundaries

- Split fractions, seed and training hyperparameters live in the selected central TOML profile.
- Test/debug/release select profile values only; preparation and training implementation is shared.
- Preparing data does not launch training automatically.
- Corpus privacy review and source-rights clearance remain separate gates; a prepared dataset is not a public release.
