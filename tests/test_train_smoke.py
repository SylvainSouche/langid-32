import json
from argparse import Namespace

import pytest

torch = pytest.importorskip("torch")

from langid32.settings import load_config
from langid32.train import train


@pytest.mark.parametrize("route", ["a1", "a2", "b"])
def test_each_training_route_completes_one_cpu_epoch(tmp_path, route):
    languages = load_config()["project"]["languages"]
    data = tmp_path / "data"
    data.mkdir()
    for split in ("train", "validation"):
        with (data / f"{split}.jsonl").open("w", encoding="utf-8") as stream:
            for index, language in enumerate(languages):
                stream.write(json.dumps({
                    "text": f"Example sentence for language {language} with sample {index}",
                    "language": language,
                    "id": f"{split}-{language}",
                }) + "\n")
    output = tmp_path / route
    args = Namespace(
        seed=7, device="cpu", languages="config/languages.txt", data=str(data),
        route=route, epochs=1, batch_size=len(languages), learning_rate=0.001,
        max_bytes=16, ngram_buckets=128, embedding_dimension=8, dimension=32,
        layers=1, heads=4, feedforward_dimension=64, dropout=0.0,
        output=str(output),
    )
    train(args)
    assert (output / "best.pt").is_file()
    report = json.loads((output / "training-report.json").read_text())
    assert report["route"] == route
    assert len(report["history"]) == 1
    assert report["history"][0]["validation"]["loss"] is not None
