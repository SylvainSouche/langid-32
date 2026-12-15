"""ClientApp: one client = one partition, trained locally, only weights and figures go back.

Node config (per SuperNode; Flower's simulation sets the first two itself):
  partition-id     this client's partition (in CI: the matrix cell index)
  num-partitions   set by the simulation (number of simulated nodes); not used
  partitions-dir   local folder holding this client's partition-<id>.parquet and partitions.json
                   (default: the run config's partitions-dir)
"""
from __future__ import annotations

import os
from pathlib import Path

import torch
from flwr.app import ArrayRecord, Context, Message, MetricRecord, RecordDict
from flwr.clientapp import ClientApp

from langid32_fl.task import LocalData, bf16_capable, hyper_from, load_partition, new_model, partition_info, train_locally

app = ClientApp()
_cache: dict = {}


def _local(context: Context) -> tuple[LocalData, list[str], int]:
    """This client's data, loaded once per process."""
    partition = int(context.node_config["partition-id"])
    directory = Path(str(context.node_config.get("partitions-dir", context.run_config["partitions-dir"])))
    if partition not in _cache:
        info = partition_info(directory)
        if not 0 <= partition < info["partitions"]:
            raise ValueError(f"partition-id {partition} outside 0..{info['partitions'] - 1}")
        rows = load_partition(directory, partition)
        _cache[partition] = (LocalData(rows, info["classes"], info.get("builder", {}),
                                       float(context.run_config["mix-share"])), info["classes"])
    data, classes = _cache[partition]
    return data, classes, partition


@app.train()
def train(msg: Message, context: Context) -> Message:
    data, classes, partition = _local(context)
    hyper = hyper_from(context.run_config)
    model = new_model(hyper, classes)
    model.load_state_dict(msg.content["arrays"].to_torch_state_dict())
    config = msg.content["config"]
    torch.set_num_threads(int(os.environ.get("LANGID32_FL_THREADS", os.cpu_count() or 1)))
    use_bf16 = bool(int(context.run_config["bf16"])) and bf16_capable()
    server_round = int(config.get("server-round", 0))
    metrics = train_locally(model, data, hyper,
                            learning_rate=float(config.get("lr", context.run_config["learning-rate"])),
                            batch_size=int(context.run_config["batch-size"]),
                            max_batch_bytes=int(context.run_config["max-batch-bytes"]),
                            seconds=float(config.get("local-seconds", context.run_config["local-seconds"])),
                            max_steps=int(config.get("local-steps", context.run_config["local-steps"])),
                            seed=partition * 100_003 + server_round, use_bf16=use_bf16)
    content = RecordDict({"arrays": ArrayRecord(model.state_dict()), "metrics": MetricRecord(metrics)})
    return Message(content=content, reply_to=msg)
