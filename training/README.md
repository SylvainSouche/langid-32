# Training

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

From the published dataset to models. `langid32 train` does every step ([guide](../docs/routes.md)). One by one: `prepare_training_dataset.py`, the
`langid32-train` command, `quantize_checkpoint.py`, then `export_model.py`. See the
[training steps](../docs/training-pipeline.md). `federated/` is a separate Flower project.

| Script | Purpose |
|---|---|
| `average_checkpoints.py` | Average the weights of several epoch checkpoints of one run (stochastic weight averaging, after the fact) and score the result on validation, read by the fixed decision rule. |
| `check_runtime_parity.py` | Check that an exported model (langid32.runtime) gives PyTorch's scores and decisions. |
| `dashboard.py` | Local dashboard |
| `export_formats.py` | Export a B2 checkpoint for PyTorch and for ONNX Runtime (the NumPy file is made by export_model.py). |
| `export_model.py` | Export a trained checkpoint (.pt) to the PyTorch-free format read by langid32.runtime. |
| `make_fl_partitions.py` | Split the training rows into N non-overlapping client partitions for federated training. |
| `prepare_training_dataset.py` | CLI wrapper for langid32.training.training_data. |
| `quantize_checkpoint.py` | Symmetric int8 (or 2-7 bit, --bits) quantization of a checkpoint's weight matrices, measured as accuracy and size. |
| `tune_lean_cutoffs.py` | Retired: nothing is tuned any more. |
| `validation_cluster_f1.py` | Validation cluster-member F1 and macro-F1 of a checkpoint, computed as training does. |
