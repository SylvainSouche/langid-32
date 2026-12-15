import json
from argparse import Namespace

import numpy as np
import pytest


def _data(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from langid32.common.settings import load_config

    languages = load_config()["project"]["languages"] + ["other"]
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
    return data, languages


def test_a2_student_learns_from_a_b2_teacher_with_an_other_output(tmp_path):
    pytest.importorskip("torch")
    from langid32.training.train import train

    data, _ = _data(tmp_path)
    common = dict(seed=7, device="cpu", data=str(data), max_epochs=1, batch_size=32, schedule="constant",
                  threshold=0.5, patience=5, min_delta=0.0, fresh_mixing=False, mix_share=0.0,
                  target_fpr=0.001, threshold_min=0.05, threshold_max=0.95)
    train(Namespace(**common, route="b2", learning_rate=0.001, dimension=16, heads=2, feedforward_dimension=32,
                    layers=1, max_bytes=64, dropout=0.1, out_of_scope_output="single", output=str(tmp_path / "teacher")))
    student = dict(common, route="a2", learning_rate=0.01, ngram_buckets=256, embedding_dimension=8,
                   hidden_dimension=16, out_of_scope_output="none", output=str(tmp_path / "student"))
    result = train(Namespace(**student, teacher=str(tmp_path / "teacher" / "best.pt"), distill_weight=0.5))
    assert result["distillation"]["teacher_route"] == "b2" and result["distillation"]["distill_weight"] == 0.5
    plain = train(Namespace(**{**student, "output": str(tmp_path / "plain")}))
    assert plain["distillation"] is None
    with pytest.raises(ValueError, match="distill-weight"):
        train(Namespace(**student, teacher=str(tmp_path / "teacher" / "best.pt"), distill_weight=0.0))
