import json
from argparse import Namespace

import numpy as np
import pytest

from langid32.training import clusters

CLASSES = ["en", "hr", "nb", "nn", "other"]


def test_resolve_maps_public_and_internal_columns():
    found = clusters.resolve(["nb,nn", "hr,bos_Latn,srp_Latn"], CLASSES, "none", 4)
    assert found[0] == {"name": "nb|nn", "public": [2, 3], "internal": [2, 3], "oos": []}
    assert found[1]["oos"] == ["bos_Latn", "srp_Latn"] and found[1]["internal"] == [1]
    with pytest.raises(ValueError):
        clusters.resolve(["nb"], CLASSES, "none", 4)
    with pytest.raises(ValueError):
        clusters.resolve(["nb,nn", "nn,hr"], CLASSES, "none", 4)
    with pytest.raises(ValueError):
        clusters.resolve(["nb,xx"], CLASSES, "none", 4)


def test_row_codes_strip_crop_and_balance_prefixes():
    assert clusters.row_oos_codes(["oos:bos_Latn:ab", "crop:balance:oos:srp_Latn:cd", "hr-1", "abcdef"]) == [
        "bos_Latn", "srp_Latn", None, None]


def test_targets_presence_and_lean():
    found = clusters.resolve(["nb,nn", "hr,bos_Latn,srp_Latn"], CLASSES, "none", 4)
    labels = np.array([
        [0, 0, 1, 0, 0],   # nb
        [0, 0, 1, 1, 0],   # nb + nn mix: present, lean unknown
        [0, 1, 0, 0, 0],   # hr
        [0, 0, 0, 0, 1],   # bos_Latn (out of scope)
        [0, 1, 0, 0, 1],   # hr + unknown out-of-scope sentence (mix)
        [1, 0, 0, 0, 1],   # en + unknown out-of-scope sentence (mix)
        [1, 0, 0, 0, 0],   # en
        [0, -1, -1, -1, 0],  # name-only row: cells not trained
    ], dtype=np.int8)
    codes = [None, None, None, "bos_Latn", None, None, None, None]
    base = np.delete(labels, 4, axis=1)
    out = clusters.targets(base, labels, codes, found, 4)
    # columns: en hr nb nn | nb|nn hr|bs|sr
    assert out.tolist() == [
        [0, -1, 1, 0, 1, 0],
        [0, -1, -1, -1, 1, 0],
        [0, 1, -1, -1, 0, 1],
        [0, 0, -1, -1, 0, 1],
        [0, -1, -1, -1, 0, 1],
        [1, -1, -1, -1, 0, -1],
        [1, -1, -1, -1, 0, 0],
        [0, -1, -1, -1, -1, -1],
    ]


def test_public_scores_multiply_presence_and_lean():
    from langid32.training.inference import output_count, public_scores
    found = clusters.resolve(["nb,nn"], CLASSES, "none", 4)
    hyper = {"oos_output": "none", "other_index": 4, "oos_groups": [], "clusters": found}
    assert output_count(hyper, len(CLASSES)) == 5
    raw = np.array([[0.1, 0.2, 0.8, 0.3, 0.5]], dtype=np.float32)
    assert np.allclose(public_scores(raw, hyper), [[0.1, 0.2, 0.4, 0.15, 0.6]])


@pytest.mark.parametrize("route", ["a1", "a2"])
def test_cluster_training_and_fine_tune_growth(tmp_path, route):
    pytest.importorskip("torch")
    import pyarrow as pa
    import pyarrow.parquet as pq
    from langid32.training.inference import LanguageIdentifier
    from langid32.common.settings import load_config
    from langid32.training.train import train

    languages = load_config()["project"]["languages"]
    data = tmp_path / "data"
    data.mkdir()
    mono = []
    for split in ("train", "validation", "test"):
        for index, language in enumerate(languages):
            mono.append({"id": f"{split}-{language}", "text": f"Example sentence for {language} with sample {index}",
                         "split": split, "languages": [language],
                         "labels": [int(item == language) for item in languages],
                         "source_ids": [f"{split}-{language}"], "language_count": 1})
    pq.write_table(pa.Table.from_pylist(mono), data / "monolingual.parquet")
    (data / "dataset-manifest.json").write_text(json.dumps({"language_order": languages}))
    for cardinality in (2, 3, 4, 5):
        rows = [{"id": f"{split}-{cardinality}", "text": " ".join(languages[:cardinality]), "split": split,
                 "languages": languages[:cardinality],
                 "labels": [int(language in languages[:cardinality]) for language in languages],
                 "source_ids": languages[:cardinality], "language_count": cardinality}
                for split in ("train", "validation", "test")]
        pq.write_table(pa.Table.from_pylist(rows), data / f"multilingual_{cardinality}.parquet")

    def args(output, **extra):
        return Namespace(seed=7, device="cpu", data=str(data), route=route, max_epochs=1, batch_size=len(languages),
                         learning_rate=0.001, schedule="plateau", warmup_steps=0, max_bytes=32, ngram_buckets=128,
                         embedding_dimension=8, threshold=0.5, patience=1, min_delta=0.0, fresh_mixing=True,
                         mix_share=0.3, target_fpr=0.001, threshold_min=0.05, threshold_max=0.95,
                         output=str(output), **extra)

    train(args(tmp_path / "plain"))
    result = train(args(tmp_path / "clustered", clusters=["nb,nn"], init_from=str(tmp_path / "plain" / "best.pt")))
    assert result["clusters"] == ["nb|nn"]
    model = LanguageIdentifier(tmp_path / "clustered" / "best.pt", device="cpu")
    scores, presence = model.scores_and_presence(["Example sentence for nb"])
    assert scores.shape == (1, len(languages)) and presence.shape == (1, 1)
    assert isinstance(model.detect(["Example sentence for nb"])[0], dict)


def test_presence_labels_use_sources_for_out_of_scope_rows():
    found = clusters.resolve(["nb,nn", "hr,bos_Latn"], CLASSES, "none", 4)
    labels = np.array([[0, 0, 1, 0, 0], [0, 0, 0, 0, 1], [1, 0, 0, 0, 1], [0, -1, -1, -1, 0]], dtype=np.int8)
    sources = ["x", "oos:bos_Latn", "mix", "names"]
    assert clusters.presence_labels(labels, sources, found, 4).tolist() == [[1, 0], [0, 1], [0, -1], [-1, -1]]


def test_a_member_scores_presence_times_lean():
    found = clusters.resolve(["hr,bos_Latn"], CLASSES, "none", 4)
    raw = np.zeros((2, 5), dtype=np.float32)
    raw[:, 1], raw[:, 4] = [0.5, 0.9], [0.8, 0.1]
    scores, presence = clusters.split(raw, {"clusters": found})
    assert np.allclose(scores[:, 1], [0.4, 0.09]) and np.allclose(presence[:, 0], [0.8, 0.1])


def test_plateau_alternates_averaging_and_halving(tmp_path, monkeypatch):
    pytest.importorskip("torch")
    import pyarrow as pa
    import pyarrow.parquet as pq
    from langid32.common.settings import load_config
    from langid32.training.train import train

    languages = load_config()["project"]["languages"]
    data = tmp_path / "data"
    data.mkdir()
    mono = [{"id": f"{split}-{language}", "text": f"Example sentence for {language} number {index}",
             "split": split, "languages": [language], "labels": [int(item == language) for item in languages],
             "source_ids": [f"{split}-{language}"], "language_count": 1}
            for split in ("train", "validation", "test") for index, language in enumerate(languages)]
    pq.write_table(pa.Table.from_pylist(mono), data / "monolingual.parquet")
    (data / "dataset-manifest.json").write_text(json.dumps({"language_order": languages}))
    for cardinality in (2, 3, 4, 5):
        pq.write_table(pa.Table.from_pylist([{"id": f"{split}-{cardinality}", "text": " ".join(languages[:cardinality]),
                                              "split": split, "languages": languages[:cardinality],
                                              "labels": [int(x in languages[:cardinality]) for x in languages],
                                              "source_ids": languages[:cardinality], "language_count": cardinality}
                                             for split in ("train", "validation", "test")]),
                       data / f"multilingual_{cardinality}.parquet")
    # A flat validation score: only epoch 1 improves, so the schedule plateaus repeatedly.
    import langid32.training.train as training
    monkeypatch.setattr(training, "macro_f1", lambda *a, **k: 0.5)
    args = Namespace(seed=7, device="cpu", data=str(data), route="a1", max_epochs=7, batch_size=len(languages),
                     learning_rate=0.01, schedule="plateau", warmup_steps=0, max_bytes=32, ngram_buckets=128,
                     threshold=0.5, patience=20, min_delta=0.0, fresh_mixing=False, mix_share=0.0,
                     target_fpr=0.001, threshold_min=0.05, threshold_max=0.95, plateau_action="alternate",
                     output=str(tmp_path / "run"))
    history = train(args)["history"]
    averaged = [row for row in history if "averaged_epochs" in row]
    assert [row["averaged_epochs"] for row in averaged] == [[1, 3], [1, 7]]   # average, halve (epoch 5), average
    rates = [row["learning_rate"] for row in history if "averaged_epochs" not in row]
    assert rates[2] == 0.01 and rates[4] == 0.005   # average at epoch 3 keeps the rate; epoch 5 halves
    assert (tmp_path / "run" / "epoch-03-averaged.pt").exists()


def test_targets_without_leans_leave_members_untrained():
    classes = ["nb", "nn", "sv", "other"]
    found = clusters.resolve(["nb,nn"], classes, "single", 3)
    labels = np.array([[1, 0, 0, 0], [0, 0, 1, 0]], dtype=np.int8)
    out = clusters.targets(labels.astype(np.float32), labels, [None, None], found, 3, leans=False)
    assert (out[:, [0, 1]] == -1).all()                   # nb, nn leans untrained
    assert out[:, -1].tolist() == [1.0, 0.0]               # presence still trained
    assert out[1, 2] == 1.0                                # other languages unchanged


def test_branch_supplies_only_the_lean_columns():
    torch = pytest.importorskip("torch")
    from langid32.training.models import BranchedByteTransformer
    torch.manual_seed(0)
    model = BranchedByteTransformer(max_bytes=32, dimension=16, layers=3, heads=2, ff_dimension=32, classes=6,
                                    branch_taps=(1, 3), lean_columns=(1, 2)).eval()
    ids = torch.randint(3, 259, (4, 20))
    before = model(ids)
    with torch.no_grad():
        model.branch.head.bias.add_(5.0)
    after = model(ids)
    assert torch.allclose(after[:, [1, 2]], before[:, [1, 2]] + 5.0, atol=1e-5)
    assert torch.equal(after[:, [0, 3, 4, 5]], before[:, [0, 3, 4, 5]])
    with pytest.raises(ValueError):
        BranchedByteTransformer(layers=3, branch_taps=(4,), lean_columns=(1,))


def test_two_stage_training_freezes_the_trunk(tmp_path):
    torch = pytest.importorskip("torch")
    import pyarrow as pa
    import pyarrow.parquet as pq
    from langid32.training.inference import LanguageIdentifier
    from langid32.common.settings import load_config
    from langid32.training.train import train

    languages = load_config()["project"]["languages"]
    data = tmp_path / "data"
    data.mkdir()
    mono = [{"id": f"{split}-{language}-{index}", "text": f"Example sentence for {language} number {index}",
             "split": split, "languages": [language], "labels": [int(item == language) for item in languages],
             "source_ids": [f"{split}-{language}"], "language_count": 1}
            for split in ("train", "validation", "test") for index, language in enumerate(languages)]
    pq.write_table(pa.Table.from_pylist(mono), data / "monolingual.parquet")
    (data / "dataset-manifest.json").write_text(json.dumps({"language_order": languages}))
    for cardinality in (2, 3, 4, 5):
        pq.write_table(pa.Table.from_pylist([{"id": f"{split}-{cardinality}", "text": " ".join(languages[:cardinality]),
                                              "split": split, "languages": languages[:cardinality],
                                              "labels": [int(x in languages[:cardinality]) for x in languages],
                                              "source_ids": languages[:cardinality], "language_count": cardinality}
                                             for split in ("train", "validation", "test")]),
                       data / f"multilingual_{cardinality}.parquet")

    def args(output, max_epochs=1, **extra):
        return Namespace(seed=7, device="cpu", data=str(data), route="b2", max_epochs=max_epochs, batch_size=16,
                         learning_rate=0.001, schedule="warmup_cosine", warmup_steps=2, max_bytes=64, dimension=16,
                         layers=2, heads=2, feedforward_dimension=32, dropout=0.1, threshold=0.5, patience=1,
                         min_delta=0.0, fresh_mixing=False, mix_share=0.0, target_fpr=0.001, threshold_min=0.05,
                         threshold_max=0.95, clusters=["nb,nn"], output=str(output), **extra)

    stage1 = train(args(tmp_path / "stage1", cluster_leans=False))
    assert stage1["cluster_leans"] is False and stage1["branch"] is None
    result = train(args(tmp_path / "stage2", init_from=str(tmp_path / "stage1" / "best.pt"),
                        branch_taps=[1, 2], branch_layers=1, freeze_trunk=True, max_epochs=2,
                        stop_metric="cluster_f1"))
    assert result["stop_metric"] == "cluster_f1" and 0.0 <= result["best_validation_cluster_f1"] <= 1.0
    assert all("validation_cluster_f1" in row for row in result["history"])
    assert result["branch"] == {"taps": [1, 2], "layers": 1, "frozen_trunk": True,
                                "init_from": str(tmp_path / "stage1" / "best.pt")}
    first = torch.load(tmp_path / "stage1" / "best.pt", weights_only=False)["model_state"]
    second = torch.load(tmp_path / "stage2" / "epoch-02.pt", weights_only=False)["model_state"]
    assert all(torch.equal(first[k], second[k]) for k in first)              # trunk untouched
    assert any(k.startswith("branch.") for k in second)
    model = LanguageIdentifier(tmp_path / "stage2" / "epoch-02.pt", device="cpu")
    assert model.scores(["Example sentence for nb"]).shape == (1, len(languages))



def test_member_f1_counts_only_rows_where_the_cluster_is_present():
    import numpy as np
    from langid32.training.clusters import member_f1
    clusters = [{"name": "nb|nn", "public": [0, 1], "internal": [0, 1], "oos": []}]
    labels = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=np.float32)
    presence = np.array([[1], [1], [0]], dtype=np.float32)
    scores = np.array([[0.9, 0.1, 0], [0.8, 0.3, 0], [0.9, 0, 1]], dtype=np.float32)   # nn row called nb
    # nb: tp 1, fp 1 -> 2/3; nn: tp 0, fn 1 -> 0. Row 3 (cluster absent) is not counted.
    assert abs(member_f1(scores >= 0.5, labels, presence, clusters) - 1 / 3) < 1e-6


def test_shared_leans_train_every_valid_member():
    found = clusters.resolve(["nb,nn", "hr,bos_Latn,srp_Latn"], CLASSES, "none", 4)
    labels = np.array([[0, 0, 1, 1, 0],      # valid in Bokmål and Nynorsk
                       [0, 1, 0, 0, 1],      # Croatian and Bosnian
                       [0, 0, 0, 0, 1]],     # Bosnian and Serbian, not Croatian
                      dtype=np.int8)
    codes = clusters.row_oos_codes(["nb-nn", "oos:bos_Latn:x", "oos:bos_Latn+srp_Latn:y"])
    assert codes[2] == "bos_Latn+srp_Latn"
    base = np.delete(labels, 4, axis=1)
    off = clusters.targets(base, labels, codes, found, 4)
    on = clusters.targets(base, labels, codes, found, 4, shared=True)
    # columns: en, hr, nb, nn, presence nb|nn, presence hr|bs|sr
    assert off[:, [1, 2, 3, 4, 5]].tolist() == [[-1, -1, -1, 1, 0], [-1, -1, -1, 0, 1], [-1, -1, -1, 0, 1]]
    assert on[:, [1, 2, 3, 4, 5]].tolist() == [[-1, 1, 1, 1, 0], [1, -1, -1, 0, 1], [0, -1, -1, 0, 1]]
