# Training

From the published dataset to models. Typical order: `prepare_training_dataset.py`, the
`langid32-train` command, `quantize_checkpoint.py`, then `export_model.py`. See the
[training pipeline](../docs/training-pipeline.md). `federated/` is a separate Flower project.

| Script | Purpose |
|---|---|
| `average_checkpoints.py` | Average the weights of several epoch checkpoints of one run (stochastic weight averaging, after the fact) and score the result on validation, with thresholds re-tuned as in training. |
| `check_runtime_parity.py` | Check that an exported model (langid32.runtime) gives PyTorch's scores and decisions. |
| `dashboard.py` | Local dashboard |
| `export_model.py` | Export a trained checkpoint (.pt) to the PyTorch-free format read by langid32.runtime. |
| `make_fl_partitions.py` | Split the training rows into N non-overlapping client partitions for federated training. |
| `prepare_training_dataset.py` | CLI wrapper for langid32.training.training_data. |
| `quantize_checkpoint.py` | Symmetric int8 (or 2-7 bit, --bits) quantization of a checkpoint's weight matrices, measured as accuracy and size. |
| `tune_lean_cutoffs.py` | Re-tune a cluster checkpoint's thresholds on validation with a lean allowance; no retraining. |
| `validation_cluster_f1.py` | Validation cluster-member F1 and macro-F1 of a checkpoint, computed as training does. |
