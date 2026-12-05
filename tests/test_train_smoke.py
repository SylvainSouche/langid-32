import json
from argparse import Namespace

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

torch = pytest.importorskip("torch")

from langid32.settings import load_config
from langid32.train import train


@pytest.mark.parametrize("route", ["a1", "a2", "b"])
def test_each_training_route_completes_one_cpu_epoch_with_multilabel_targets(tmp_path, route):
    languages = load_config()["project"]["languages"]
    data = tmp_path / "data"
    data.mkdir()
    mono = []
    for split in ("train", "validation", "test"):
        for index, language in enumerate(languages):
            labels = [int(item == language) for item in languages]
            mono.append({"id": f"{split}-{language}", "text": f"Example sentence for {language} with sample {index}",
                         "split": split, "languages": [language], "labels": labels,
                         "source_ids": [f"{split}-{language}"], "language_count": 1})
    pq.write_table(pa.Table.from_pylist(mono), data / "monolingual.parquet")
    (data / "dataset-manifest.json").write_text(json.dumps({"language_order": languages}))
    for cardinality in (2, 3, 4, 5):
        rows = []
        for split in ("train", "validation", "test"):
            selected = languages[:cardinality]
            labels = [int(language in selected) for language in languages]
            rows.append({"id": f"{split}-{cardinality}", "text": " ".join(selected),
                         "split": split, "languages": selected, "labels": labels,
                         "source_ids": selected, "language_count": cardinality})
        pq.write_table(pa.Table.from_pylist(rows), data / f"multilingual_{cardinality}.parquet")
    output = tmp_path / route
    args = Namespace(
        seed=7, device="cpu", languages="config/languages.txt", data=str(data),
        route=route, epochs=1, batch_size=len(languages), learning_rate=0.001,
        max_bytes=32, ngram_buckets=128, embedding_dimension=8, dimension=32,
        layers=1, heads=4, feedforward_dimension=64, dropout=0.0,
        threshold=0.5, output=str(output),
    )
    train(args)
    assert (output / "best.pt").is_file()
    report = json.loads((output / "training-report.json").read_text())
    assert report["route"] == route
    assert report["target_type"] == "multi_label_language_presence_independent_sigmoid"
    assert len(report["history"]) == 1
    assert "exact_set_accuracy" in report["history"][0]["validation"]
