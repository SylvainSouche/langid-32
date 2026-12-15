# Federated B trial (Flower 1.46, PyTorch)

A Flower App: `langid32_fl.client_app:app` (client side, done here) and `langid32_fl.server_app:app`
(a minimal server, only to test the clients locally; the real server side is built separately).

## Federated rule

A client (a CI matrix cell running one SuperNode) **reads only its own partition and keeps no copy
of any other**. The training rows are split once into non-overlapping files
(`training/make_fl_partitions.py`, 256 partitions of about 5,000 rows, every language in each);
a client downloads `partition-<id>.parquet` and `partitions.json`, nothing else. It builds its mixed-
language examples from its own rows. Only weights and figures leave a client, never text.
Validation stays with the server; the frozen test split is used once, on the final model.

## Environment

`.venv-flower/` (kept apart from `.venv/`: Flower would downgrade `rich` and `typer` there):
`flwr[simulation]==1.46.0`, `torch==2.15.0`, `pyarrow==19.0.1`, and this project installed editable.

## Contract between server and clients

**Run config** (`[tool.flwr.app.config]`, shared by both sides): the model size
(`max-bytes`, `dimension`, `layers`, `heads`, `feedforward-dimension`, `dropout`) must be the same
on both sides; `langid32_fl.task.new_model(hyper_from(config), classes)` builds the model, with
`classes` from `partitions.json` (35: 34 languages + "other").

**Node config** (per SuperNode, e.g. `flower-supernode --node-config "partition-id=17 partitions-dir='/work/part'"`):

| Key | Meaning |
|---|---|
| `partition-id` | this client's partition, 0..255 (in CI: the matrix cell index) |
| `partitions-dir` | local folder holding only this client's partition file and `partitions.json` |

**Train message, server → client** (`RecordDict`):

| Key | Content |
|---|---|
| `arrays` | `ArrayRecord` of the global model's `state_dict` |
| `config` | `ConfigRecord`: `lr`, `local-seconds`, `local-steps` (optional, fall back to the run config); `server-round` (set by FedAvg-based strategies) |

**Reply, client → server**:

| Key | Content |
|---|---|
| `arrays` | `ArrayRecord` of the locally trained `state_dict` |
| `metrics` | `num-examples` (texts trained, the default aggregation weight), `bytes`, `steps`, `train-loss`, `seconds`, `bf16` (1 if trained with CPU bfloat16), `passes` (share of the local data seen this round) |

Local training per round: a fresh AdamW, one pass over the client's rows plus fresh mixes (30 %),
cut at `local-seconds` or `local-steps`, whichever comes first. bfloat16 autocast only if the run
config has `bf16 = 1` **and** the CPU has `avx512_bf16` or `amx_bf16`; the CI workflow should run
its probe before starting a SuperNode, so unqualified runners never join.

**Final model**: save it in the checkpoint format of `langid32.training.inference.LanguageIdentifier`
(`route` "b2", `classes`, `hyper`, `thresholds` tuned on validation at 0.1 % false positives,
`model_state`), as `server_app.py` does, so `evaluation/evaluate_model.py` scores it with the
unchanged criteria.

## Local test (simulation)

    cd training/federated && PATH=../../.venv-flower/bin:$PATH flwr run . --stream

4 simulated clients (partitions 0-3), a small B (width 64, 2 layers), FedAvgM; per-round
validation is logged to `<output-dir>/rounds.jsonl` and the global model saved as `global.pt`.
