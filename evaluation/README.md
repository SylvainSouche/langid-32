# Evaluation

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

Scores our checkpoints and external tools on the same tests, with the same rules. Start with
`evaluate_model.py` (test split and acceptance checks); the criteria are in the
[evaluation policy](../docs/evaluation-policy.md). `native/` holds C++ speed benchmarks and `js/`
runs JavaScript tools.

Every model is read by one fixed rule (policy, section 4): a language is named when its score is at least
0.5 and at least 0.2 above every language left out. Nothing is tuned.

## Benchmark against other models

List a model in `config/benchmark/models.toml`, or a test in `config/benchmark/tests.toml`, and push.
GitHub Actions computes only the missing results and writes them to the
[`benchmark-results`](https://github.com/SylvainSouche/langid-32/tree/benchmark-results) branch.
Changing an entry (for example its `revision`) recomputes that entry; changing its `about` text does not.

### JavaScript tools

A tool published on npm is an entry of kind `npm`, with its `package`, exact `version`, `integrity` (npm's sha512, checked
at each install) and `module` to import. `js/identify.mjs` runs it in Node. It already knows TinyLD, ELD and CLD3; for
another tool, add a branch to its `load()` that returns:

- `labels`: every language code the tool can give;
- `best(text)`: the tool's own single answer, or an empty string;
- `all(text)`: its `[code, score]` pairs.

The packages are installed on GitHub only, without running their install scripts. Compare tools whose scores are not
probabilities on their `best label` figures: the fixed rule puts them at a disadvantage.

Whenever the workflow has something to compute, its `speed` job times every JavaScript tool, then our A2 in JavaScript and
in Python, on the same 12,000 texts and the same machine. Its table is in the summary of the run, not on the results
page; the reference figures are in [existing identifiers](../docs/models/landscape.md#small-javascript-tools-2026-12-23).

### A test that must not change

A test of kind `corpus` is rebuilt from the published dataset. `code` names the commit whose code prepares it, so that later
changes to the preparation leave it as it was; `sha256` stops the run if its rows differ.

## Benchmark report

```sh
python evaluation/benchmark_report.py
```

This writes `out/benchmark-report/`: `README.md` compares all models, and `models/<name>.md` gives every
figure of one model, on our test and on the public tests. It needs no model and no test data. The
Benchmark workflow runs it after each benchmark and saves the pages on the
[`benchmark-results`](https://github.com/SylvainSouche/langid-32/tree/benchmark-results) branch.

It joins two sets of figures:

| Figures | Measured | Models listed in | Kept in |
|---|---|---|---|
| Other identifiers (transformers, fastText tools), and our models once published | on GitHub | `config/benchmark/models.toml` | `benchmark-results` branch |
| Our models before publication | on our machine | `config/benchmark/local.toml` | `evaluation/results/` |

To report a new version of one of our models, change its `checkpoint` in `config/benchmark/local.toml`
(and `[data]` after a new training round), then run the missing tests and commit `evaluation/results/`:

```sh
python evaluation/benchmark_report.py --measure
```

Models are never downloaded outside GitHub: the code refuses (`src/langid32/common/downloads.py`).
The figures of the fastText tools in `evaluation/results/` were measured on our machine and are kept as they are.

Only missing or outdated results are computed. The tests read `runs/` and `eval-data/`; add
`--data-root <folder>` when these are elsewhere. Only figures are stored, never text.

## Scripts

| Script | Purpose |
|---|---|
| `benchmark_report.py` | Write the benchmark report: one page for all models, one page of details per model. |
| `benchmark.py` | Benchmark the registered models on the registered tests. |
| `bench_onnx.py` | Speed and agreement of a byte-Transformer (B/B2) checkpoint under PyTorch, the NumPy runtime and ONNX Runtime (FP32, and int8 with ONNX Runtime's dynamic quantisation |
| `build_targets.py` | Per-language acceptance targets from the best existing tool on the same test split. |
| `compare_models.py` | Side-by-side comparison of our models and baseline tools on the same tests and metrics. |
| `criteria_table.py` | One row per acceptance criterion, one column per model, on the screening validation sample. |
| `eval_confident.py` | Retired: its comparison led to the fixed decision rule. |
| `eval_external.py` | Score checkpoints and third-party tools on published external test sets. |
| `eval_flores.py` | Out-of-corpus test on FLORES+ devtest |
| `eval_wiki_pairs.py` | Paired Wikipedia test |
| `eval_wikipedia.py` | Out-of-corpus test |
| `evaluate_model.py` | Score a trained checkpoint on the frozen test split and check the acceptance targets. |
| `failure_overlap.py` | Which test sentences each system gets wrong |
| `flores_sentences.py` | FLORES+ devtest as a parquet of (text, language) rows, for evaluation/score_distributions.py. |
| `langid_gui.py` | Small local GUI to try the trained models on any text. |
| `score_distributions.py` | Per-language histograms of the score a model gives a sentence's own language. |
| `screen_models.py` | Fast screening of every saved checkpoint against the acceptance criteria. |
| `speed_probe.py` | Raw single-thread throughput of language-identification tools on one fixed text sample. |
| `summarize_runs.py` | Compare trained routes side by side from their training, test and out-of-corpus reports. |
| `suspect_training_rows.py` | Training rows that a trained model confidently rejects |
| `threshold_sweep.py` | Retired: nothing is tuned any more. |
| `time_models.py` | CPU throughput of trained checkpoints, one thread, on a fixed text sample. |
| `tune_baseline_thresholds.py` | Retired: the tools are read by the fixed decision rule. |
