import json
from argparse import Namespace

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

torch = pytest.importorskip("torch")

from langid32.common.settings import load_config
from langid32.training.train import train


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
        seed=7, device="cpu", data=str(data), route=route, max_epochs=2, batch_size=len(languages),
        learning_rate=0.001, schedule="warmup_cosine" if route == "b" else "plateau", warmup_steps=2,
        max_bytes=32, ngram_buckets=128, embedding_dimension=8, dimension=32,
        layers=1, heads=4, feedforward_dimension=64, dropout=0.0, threshold=0.5,
        patience=1, min_delta=0.0, fresh_mixing=True, mix_share=0.3, target_fpr=0.001,
        threshold_min=0.05, threshold_max=0.95, output=str(output),
    )
    result = train(args)
    assert (output / "best.pt").is_file()
    report = json.loads((output / "training-report.json").read_text())
    assert report["route"] == route
    assert report["target_type"] == "multi_label_language_presence_independent_sigmoid"
    assert 1 <= len(report["history"]) <= 2
    assert report["history"][0]["train_mixes"] > 0
    assert "thresholds" not in report                  # nothing is tuned on validation
    assert result["best_epoch"] in (1, 2)

    from langid32.training.inference import LanguageIdentifier
    model = LanguageIdentifier(output / "best.pt", device="cpu")
    assert model.route == route and model.classes == languages
    assert model.scores(["Example sentence for fr"]).shape == (1, len(languages))
