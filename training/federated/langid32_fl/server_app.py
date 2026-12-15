"""Minimal ServerApp for local tests of the clients (the real server side is built separately).

Strategy from the run config (fedavg, fedavgm, fedadam); after every round, validation scored on
the server's own data (a fixed sample of the validation split, macro-F1 at 0.5). At the end, the
global model is saved as a regular checkpoint (thresholds tuned on validation as in central
training) so evaluation/evaluate_model.py can score it with the unchanged criteria.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from flwr.app import ArrayRecord, ConfigRecord, Context, MetricRecord
from flwr.serverapp import Grid, ServerApp
from flwr.serverapp.strategy import FedAdam, FedAvg, FedAvgM

from langid32.common.metrics import macro_f1, tune_thresholds
from langid32.training.inference import predict_outputs
from langid32.common.prepared import load_prepared
from langid32_fl.task import ROUTE, hyper_from, new_model

app = ServerApp()


@app.main()
def main(grid: Grid, context: Context) -> None:
    rc = context.run_config
    hyper = hyper_from(rc)
    _, classes, splits = load_prepared(Path(str(rc["validation-data"])))
    valid = splits["validation"]
    del splits
    pick = np.random.default_rng(0).permutation(len(valid))[:int(rc["validation-rows"])]
    valid = valid.take(np.sort(pick))
    model = new_model(hyper, classes)
    log_path = Path(str(rc["output-dir"]))
    log_path.mkdir(parents=True, exist_ok=True)

    def evaluate(server_round: int, arrays: ArrayRecord) -> MetricRecord:
        model.load_state_dict(arrays.to_torch_state_dict())
        scores = predict_outputs(model, valid.texts, ROUTE, hyper, torch.device("cpu"), 256)
        score = macro_f1(scores, valid.labels, 0.5)
        with (log_path / "rounds.jsonl").open("a") as out:
            out.write(json.dumps({"round": server_round, "validation_macro_f1_at_0.5": score}) + "\n")
        return MetricRecord({"validation-macro-f1": score})

    nodes = int(rc["min-nodes"])
    common = dict(fraction_train=float(rc["fraction-train"]), fraction_evaluate=0.0,
                  min_train_nodes=nodes, min_available_nodes=nodes)
    name = str(rc["strategy"])
    strategy = (FedAvg(**common) if name == "fedavg" else
                FedAvgM(**common, server_learning_rate=float(rc["server-lr"]),
                        server_momentum=float(rc["server-momentum"])) if name == "fedavgm" else
                FedAdam(**common, eta=float(rc["server-lr"])))
    result = strategy.start(grid=grid, initial_arrays=ArrayRecord(model.state_dict()),
                            num_rounds=int(rc["num-rounds"]),
                            train_config=ConfigRecord({"lr": float(rc["learning-rate"]),
                                                       "local-seconds": float(rc["local-seconds"]),
                                                       "local-steps": int(rc["local-steps"])}),
                            evaluate_fn=evaluate)
    model.load_state_dict(result.arrays.to_torch_state_dict())
    scores = predict_outputs(model, valid.texts, ROUTE, hyper, torch.device("cpu"), 256)
    thresholds = tune_thresholds(scores, valid.labels, 0.001, 0.05, 0.95)
    torch.save({"route": ROUTE, "classes": classes, "hyper": hyper, "thresholds": thresholds.tolist(),
                "cluster_thresholds": [], "lean_cutoffs": {}, "epoch": int(rc["num-rounds"]),
                "validation_macro_f1": macro_f1(scores, valid.labels, thresholds),
                "target_type": "multi_label_language_presence", "model_state": model.state_dict(),
                "federated": {"strategy": name, "rounds": int(rc["num-rounds"])}},
               log_path / "global.pt")
