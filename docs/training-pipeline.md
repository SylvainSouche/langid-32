# Training pipeline

Training is downstream of the JQL-selected, privacy-treated per-language Parquets. It is not part of acquisition or JQL scoring and does not publish a dataset.

## Stage 1 — build training Parquets

Input: exactly one Parquet per configured language plus the matching post-treatment-manifest.json. The manifest is mandatory: preparation refuses an unfiltered selection directory.

    python -m pip install -e ".[train]"
    python scripts/prepare_training_dataset.py --input-dir ./privacy-treated-languages --output-dir ./training-data

The builder first assigns source-document groups to train, validation or test using the configured deterministic split. It then extracts short sentences from each split and writes exactly five Parquets:

- `monolingual.parquet`: original single-language examples with one-hot presence labels.
- `multilingual_2.parquet` through `multilingual_5.parquet`: synthetic excerpts made by concatenating one complete short sentence from each included language, with randomized sentence order. Sentences are bounded by both character and UTF-8 byte limits so all five components fit inside the byte Transformer context without silently truncating an included language.

The four multilingual files contain excerpts with exactly 2, 3, 4 or 5 languages. The configured mixture shares are 50%, 30%, 15% and 5%, respectively. Mixtures are generated independently inside each split; source rows never cross train/validation/test boundaries. Each language is used as an anchor to balance representation. Source IDs are retained for auditability. The manifest records row counts, split counts and SHA-256 hashes.

## Multi-label target

Each record has a 34-dimensional binary `labels` vector in the configured language order. A language is 1 when it contributes a complete sentence to the excerpt, otherwise 0. Outputs are independent language-presence probabilities: they do not sum to 100%. A 50/50 French-English excerpt therefore targets French=1 and English=1.

## Stage 2 — train one of three comparable routes

All routes use the same five Parquets, label vectors, optimizer and multi-label metrics.

| Route | Model | Features |
|---|---|---|
| A1 | Sparse character n-gram logistic regression | Hashed 2–5 character n-gram counts |
| A2 | Character n-gram EmbeddingBag | Hashed n-grams, 32-dimensional mean pooling |
| B | Byte-level Transformer | UTF-8 bytes, CLS token, four encoder blocks |

Training uses independent sigmoid outputs and binary cross-entropy with logits. Validation reports per-language precision, recall and F1, micro-F1, exact-set accuracy and loss. A fixed configured threshold converts independent scores to presence/absence decisions. The test split is frozen and is not used for model selection.

    langid32-train --route a1 --data ./training-data --output ./runs/a1
    langid32-train --route a2 --data ./training-data --output ./runs/a2
    langid32-train --route b --data ./training-data --output ./runs/b

## Profiles and safety

Test, debug and release use the same builder, data schema, models and training code; only centrally validated TOML values differ. Privacy filtering occurs before the input Parquets are produced. This stage does not restore rows removed by privacy treatment, and prepared data is not automatically release-cleared. The training workflow encrypts checkpoints before artifact upload and removes plaintext workspaces.
