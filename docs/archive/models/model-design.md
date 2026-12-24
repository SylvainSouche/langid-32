> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Model routes

All routes consume the same corpus splits and emit one presence logit per class in the
same fixed order: the 34 languages of `config/languages.txt`, plus a 35th class, `other`,
when the prepared data includes the out-of-scope set (`config/out-of-scope.toml`). The model definitions are
independent of any particular trainer so CPU, CUDA and Apple MPS runners can
use the same architectures. Training derives the output class count from the
selected language file; the default model constructors also use 34 classes.

## A1 — sparse character n-gram logistic regression

- Unicode character n-grams of lengths 2–5, with ^ and $ boundaries.
- Stable BLAKE2b hashing into 65,536 buckets.
- Count features and a 34-way linear layer.
- 2,228,258 trainable parameters (about 8.50 MiB in FP32); 2,293,795 with `other`.

The PyTorch implementation accepts a coalesced sparse COO feature matrix.

## A2 — character n-gram EmbeddingBag

- Same n-gram extraction, hashed into 32,768 buckets.
- 32-dimensional mean-pooled EmbeddingBag.
- Linear 32-to-34 classifier.
- 1,049,698 trainable parameters (about 4.00 MiB in FP32); 1,049,731 with `other`.

## B — byte-level Transformer

- UTF-8 bytes, truncated to 512 bytes (`[training] max_bytes`), with a CLS token and padding.
- Byte vocabulary: 259 IDs (padding, CLS, reserved ID, then 256 byte values).
- Learned position embeddings for 513 positions.
- Four pre-LayerNorm bidirectional encoder blocks.
- Hidden size 128, four attention heads, feed-forward size 384.
- CLS representation followed by a linear head (34 or 35 classes).
- 764,962 trainable parameters at 512 bytes (about 2.92 MiB in FP32); 765,091 with `other`.
  (732,194 at the constructor's default of 256 bytes.)

The architecture parameter counts are asserted by unit tests. Checkpoint size
will be measured from the saved file rather than inferred from parameter count.

## Shared evaluation contract

- One ordered class list for every route.
- Same source-document-level train/validation/test assignments.
- Binary cross-entropy per class (independent sigmoid presence scores, not a softmax);
  one fixed decision rule, and model selection on validation only.
- Report accuracy, macro-F1, per-class precision/recall/F1, confusion matrix,
  parameter count, checkpoint bytes, and CPU/device inference latency.
- Keep the frozen test split out of training and hyperparameter selection.

Design rationale, lineage and comparisons with existing tools: [docs/models](overview-2026-12-07.md).
