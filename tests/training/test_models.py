import pytest

torch = pytest.importorskip("torch")

from langid32.training.features import byte_ids, char_ngram_ids
from langid32.training.models import (ByteTransformer, CharEmbeddingBag,
                             SparseNgramLogReg, parameter_count)


def test_feature_encoders_are_deterministic_and_utf8_safe():
    assert char_ngram_ids("été") == char_ngram_ids("été")
    encoded = byte_ids("é", max_bytes=8)
    assert encoded[0] == 1
    assert len(encoded) == 3


def test_sparse_logreg_forward():
    model = SparseNgramLogReg(buckets=64, classes=3)
    x = torch.sparse_coo_tensor(
        torch.tensor([[0, 1], [2, 4]]),
        torch.tensor([1.0, 2.0]), (2, 64)
    ).coalesce()
    assert model(x).shape == (2, 3)
    assert parameter_count(model) == 64 * 3 + 3


def test_embedding_bag_forward():
    model = CharEmbeddingBag(buckets=64, dimension=8, classes=3)
    ids = torch.tensor([1, 2, 3, 4])
    offsets = torch.tensor([0, 2])
    assert model(ids, offsets).shape == (2, 3)


def test_embedding_bag_two_hidden_layers_and_mean_max_pooling():
    model = CharEmbeddingBag(buckets=64, dimension=8, classes=3, hidden=16, hidden_layers=2,
                             pooling="mean_max")
    ids = torch.tensor([1, 2, 3, 4])
    offsets = torch.tensor([0, 2])
    assert model(ids, offsets).shape == (2, 3)
    # One table; mean+max doubles the first layer's input; the second layer is 16 x 16.
    assert parameter_count(model) == 64 * 8 + (16 * 16 + 16) + (16 * 16 + 16) + (16 * 3 + 3)
    with pytest.raises(ValueError):
        CharEmbeddingBag(buckets=64, dimension=8, classes=3, pooling="sum")


def test_embedding_bag_one_hidden_layer_keeps_its_checkpoint_layout():
    model = CharEmbeddingBag(buckets=64, dimension=8, classes=3, hidden=16)
    assert sorted(model.state_dict()) == ["classifier.bias", "classifier.weight", "embedding.weight",
                                          "hidden.0.bias", "hidden.0.weight"]


def test_byte_transformer_forward_and_parameter_count():
    model = ByteTransformer(max_bytes=16, dimension=32, layers=2,
                            heads=4, ff_dimension=64, classes=3, dropout=0)
    x = torch.tensor([[1, 70, 71, 0], [1, 80, 0, 0]])
    assert model(x).shape == (2, 3)
    assert parameter_count(model) > 0


def test_sparse_rows_builds_dense_count_features():
    from langid32.training.features import sparse_rows
    dense = sparse_rows([[1, 1, 3], [2]], 8).to_dense()
    assert dense.tolist() == [
        [0.0, 2.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    ]


def test_default_model_parameter_counts_match_design():
    assert parameter_count(SparseNgramLogReg()) == 2_228_258
    assert parameter_count(CharEmbeddingBag()) == 1_049_698
    assert parameter_count(ByteTransformer()) == 732_194


def test_a2_hidden_layer_option():
    torch = pytest.importorskip("torch")
    from langid32.training.inference import build_model
    plain = build_model("a2", {"ngram_buckets": 64, "embedding_dimension": 8}, 5)
    deep = build_model("a2", {"ngram_buckets": 64, "embedding_dimension": 8, "hidden_dimension": 16}, 5)
    assert parameter_count(deep) - parameter_count(plain) == (8 * 16 + 16) + (16 * 5 + 5) - (8 * 5 + 5)
    ids, offsets = torch.tensor([1, 2, 3]), torch.tensor([0, 2])
    assert deep(ids, offsets).shape == (2, 5)
