import json
import random
from argparse import Namespace

import numpy as np
import pytest

from langid32.training import adaptive


def test_monitor_takes_clean_rows_per_language_and_always_trained_neighbours():
    classes = ["hr", "sl", "other"]
    labels = np.array([[1, 0, 0]] * 4 + [[0, 1, 0]] * 4 + [[0, 0, 1]] * 4 + [[1, 1, 0], [-1, 1, 0]], dtype=np.int8)
    ids = ([f"hr-{i}" for i in range(4)] + [f"sl-{i}" for i in range(4)]
           + ["oos:bos_Latn:a", "oos:bos_Latn:b", "oos:deu_Latn:c", "oos:deu_Latn:d", "mix", "ignored"])
    sources = ["s"] * 3 + ["names_only"] + ["s"] * 10
    picked = adaptive.monitor_indices(labels, ids, sources, classes, 2, 2, ("bos_Latn",), 1, ("names_only",))
    chosen = [ids[i] for i in picked]
    assert sum(i.startswith("hr-") for i in chosen) == 2 and "hr-3" not in chosen     # augmented row skipped
    assert sum(i.startswith("sl-") for i in chosen) == 2
    assert {i for i in chosen if i.startswith("oos:")} == {"oos:bos_Latn:a", "oos:bos_Latn:b"}
    assert "mix" not in chosen and "ignored" not in chosen
    again = adaptive.monitor_indices(labels, ids, sources, classes, 2, 2, ("bos_Latn",), 1, ("names_only",))
    assert picked.tolist() == again.tolist()                                            # deterministic


def test_cluster_neighbours_follow_their_member_and_other_rows_stay():
    classes = ["hr", "sl", "other"]
    labels = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 1], [0, 0, 0]], dtype=np.int8)
    ids = ["hr-1", "sl-1", "oos:bos_Latn:x", "oos:deu_Latn:y", "names"]
    clusters = [{"name": "hr|bos_Latn", "public": [0], "internal": [0], "oos": ["bos_Latn"]}]
    assert adaptive.owners(labels, ids, classes, 2, clusters).tolist() == [0, 1, 0, -1, -1]


def test_next_weights_favour_errors_keep_the_budget_and_bounds():
    f1 = {0: 0.80, 1: 0.99, 2: 0.995, 3: 0.95}
    loss = {0: 0.10, 1: 0.010, 2: 0.0050, 3: 0.03}
    before = {0: 0.12, 1: 0.0101, 2: 0.0050, 3: 0.04}
    counts = {0: 100, 1: 100, 2: 100, 3: 100}
    weights, saturated = adaptive.next_weights(f1, loss, before, {}, counts)
    assert weights[0] > weights[3] > weights[1] >= weights[2]
    assert set(saturated) == {1, 2}                           # below median error and no progress
    assert sum(weights[c] * counts[c] for c in counts) == pytest.approx(400, rel=1e-3)
    assert all(adaptive.FLOOR <= w <= adaptive.CAP for w in weights.values())
    extreme, _ = adaptive.next_weights({0: 0.0, 1: 1.0, 2: 1.0, 3: 1.0}, loss, None, {}, counts)
    assert extreme[0] == pytest.approx(adaptive.CAP) and min(extreme.values()) >= adaptive.FLOOR


def test_resample_scales_each_language_and_keeps_unowned_rows():
    owner = np.array([0] * 10 + [1] * 10 + [-1] * 3)
    picked = adaptive.resample(owner, {0: 0.3, 1: 1.5}, random.Random(1))
    assert (owner[picked] == 0).sum() == 3
    assert (owner[picked] == 1).sum() == 15 and set(picked[owner[picked] == 1]) == set(range(10, 20))
    assert (owner[picked] == -1).sum() == 3


def test_training_reports_monitor_progress_and_next_epoch_weights(tmp_path):
    pytest.importorskip("torch")
    import pyarrow as pa
    import pyarrow.parquet as pq
    from langid32.common.settings import load_config
    from langid32.training.train import train

    languages = load_config()["project"]["languages"]
    data = tmp_path / "data"
    data.mkdir()
    mono = [{"id": f"{split}-{language}-{index}-{k}",
             "text": f"Example sentence for {language} number {index} variant {k}",
             "split": split, "languages": [language], "labels": [int(item == language) for item in languages],
             "source_ids": [f"{split}-{language}"], "language_count": 1}
            for split in ("train", "validation", "test") for index, language in enumerate(languages)
            for k in range(3 if split == "train" else 1)]
    pq.write_table(pa.Table.from_pylist(mono), data / "monolingual.parquet")
    (data / "dataset-manifest.json").write_text(json.dumps({"language_order": languages}))
    for cardinality in (2, 3, 4, 5):
        pq.write_table(pa.Table.from_pylist([{"id": f"{split}-{cardinality}", "text": " ".join(languages[:cardinality]),
                                              "split": split, "languages": languages[:cardinality],
                                              "labels": [int(x in languages[:cardinality]) for x in languages],
                                              "source_ids": languages[:cardinality], "language_count": cardinality}
                                             for split in ("train", "validation", "test")]),
                       data / f"multilingual_{cardinality}.parquet")
    args = Namespace(seed=7, device="cpu", data=str(data), route="a2", max_epochs=2, batch_size=32,
                     learning_rate=0.01, schedule="constant", ngram_buckets=256, embedding_dimension=8,
                     hidden_dimension=16, threshold=0.5, patience=5, min_delta=0.0, fresh_mixing=False,
                     mix_share=0.0, target_fpr=0.001, threshold_min=0.05, threshold_max=0.95,
                     monitor_rows_per_language=1, adaptive_sampling=True, output=str(tmp_path / "run"))
    result = train(args)
    assert result["train_single_language_rows"] == 2 * len(languages)      # one row each went to the monitor
    assert result["monitor"]["rows_per_language"] == 1 and result["monitor"]["adaptive_sampling"] is True
    first, second = result["history"][0], result["history"][1]
    assert set(first["monitor_f1"]) == set(languages) and set(first["next_epoch_weights"]) == set(languages)
    assert "saturated" in second
    with pytest.raises(ValueError, match="monitor-rows-per-language"):
        train(Namespace(**{**vars(args), "monitor_rows_per_language": 0, "output": str(tmp_path / "bad")}))
