# GitHub Actions tooling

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

Scripts that the workflows call but that are not a step of the corpus, training or evaluation
work. The workflow files stay in `.github/workflows/`, where GitHub requires them.

While a scoring run is active, its job queue is a file on the `jql-queue` branch, so its many
updates stay out of the history of `main`.

| Script | Purpose |
|---|---|
| `check_runtime_budget.py` | Fail a pipeline stage when the shared run deadline or safety reserve is reached. |
| `checkpoint.py` | Chunked AES-256-GCM authenticated encryption for large stage checkpoints. |
| `emit_jql_matrix.py` | Emit the JQL worker matrix and all runtime settings from the selected TOML. |
| `emit_runtime_config.py` | Emit runtime settings for GitHub Actions from the authoritative TOML file. |
| `jql_queue_worker.py` | Lease individual JQL shards; monitor progress and return slow work for reassignment. |
| `jql_supervisor.py` | Monitor JQL shard ownership and matrix-worker completion outside the matrix. |
| `resolve_pipeline_config.py` | Resolve the allowlisted policy profile selected by the guarded pipeline command. |
| `validate_pipeline_trigger.py` | Validate the guarded push-to-run command before any acquisition begins. |
