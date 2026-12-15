import random

import numpy as np

from langid32.common.prepared import Rows
from langid32.training.train import balance_source_lengths, short_crops


def rows():
    texts = ["Dette er en ganske lang norsk setning om været i dag og i morgen.",
             "这是一个很长的中文句子，用来测试按字符截取的短文本片段。",
             "Kort.",
             "Paris Oslo Berlin"]
    labels = np.array([[1, 0, 0], [0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=np.int8)
    return Rows(texts, labels, ["a", "b", "c", "d"], ["leipzig_news", "leipzig_news", "x", "names_only"])


def test_crops_keep_labels_and_length_bounds():
    source = rows()
    crops = short_crops(source, 10.0, 10, 30, random.Random(1))
    assert len(crops) == 40 and set(crops.sources) == {"short_crop"}
    for text, label, row_id in zip(crops.texts, crops.labels, crops.ids):
        original = source.texts[source.ids.index(row_id.removeprefix("crop:"))]
        assert row_id in ("crop:a", "crop:b")   # too-short and name-only rows are never cropped
        assert text in original and 10 <= len(text) <= 30
        np.testing.assert_array_equal(label, source.labels[source.ids.index(row_id[5:])])


def test_spaced_text_is_cut_at_word_boundaries():
    source = rows()
    words = source.texts[0].split()
    crops = short_crops(source, 20.0, 10, 30, random.Random(2))
    spaced = [text for text, row_id in zip(crops.texts, crops.ids) if row_id == "crop:a"]
    assert spaced
    for text in spaced:
        assert text.split()[0] in words   # starts at a word
        assert any(" ".join(words[i:i + len(text.split())]) == text for i in range(len(words)))


def test_zero_share_adds_nothing():
    crops = short_crops(rows(), 0.0, 10, 60, random.Random(0))
    assert len(crops) == 0 and crops.labels.shape == (0, 3)


def long_source_rows():
    sentence = "Ovo je duga hrvatska rečenica o vremenu u Zagrebu danas i sutra ujutro. "
    long_texts = [sentence * 4 for _ in range(20)]          # about 290 characters each
    short_texts = ["Kratka rečenica iz novina ovdje i sada, dosta."] * 20  # 46 characters
    texts = long_texts + short_texts + ["Paris Oslo Berlin " * 10]
    labels = np.array([[1, 0]] * 41, dtype=np.int8)
    sources = ["fineweb2"] * 20 + ["leipzig_news"] * 20 + ["names_only"]
    return Rows(texts, labels, [f"r{i}" for i in range(41)], sources)


def test_length_balance_shortens_long_only_sources():
    source = long_source_rows()
    balanced, report = balance_source_lengths(source, [(10, 50, 0.15), (51, 150, 0.40)],
                                              random.Random(3), ["hr", "other"])
    assert len(balanced) == len(source)
    np.testing.assert_array_equal(balanced.labels, source.labels)
    fine = [t for t, s in zip(balanced.texts, source.sources) if s == "fineweb2"]
    assert sum(10 <= len(t) <= 50 for t in fine) == 3      # ceil(0.15 x 20)
    assert sum(51 <= len(t) <= 150 for t in fine) == 8     # ceil(0.40 x 20)
    assert report == {"hr/fineweb2": [3, 8]}   # sources already balanced are not listed
    for old, new, row_id in zip(source.texts, balanced.texts, balanced.ids):
        if new != old:
            assert new in old and row_id.startswith("balance:")
    # a short-only source cannot be lengthened, and augmented rows are never touched
    assert balanced.texts[20:] == source.texts[20:]


def test_length_balance_without_bands_is_a_no_op():
    source = long_source_rows()
    balanced, report = balance_source_lengths(source, [], random.Random(0), ["hr", "other"])
    assert balanced is source and report == {}


def test_word_features_and_b1_word_dropout():
    import torch
    from langid32.training.features import word_feature_ids
    from langid32.training.models import WordByteTransformer
    ids = word_feature_ids("Tisuću ljudi je došlo", 65536)
    assert len(ids) == 4 + 3 and ids == word_feature_ids("tisuću LJUDI je došlo", 65536)
    assert all(0 <= i < 65536 for i in ids) and word_feature_ids("", 16) == []
    model = WordByteTransformer(max_bytes=32, dimension=16, layers=1, heads=2, ff_dimension=32,
                                classes=3, word_buckets=64, word_dimension=4, word_dropout=0.5)
    model.eval()
    bytes_in = torch.ones((2, 5), dtype=torch.long)
    words, offsets = torch.tensor([1, 2, 3, 0]), torch.tensor([0, 3])
    expected = torch.stack([model.words.weight[[1, 2, 3]].mean(0), model.words.weight[0]])
    got = model.words(words, offsets, per_sample_weights=torch.tensor([1 / 3] * 3 + [1.0]))
    torch.testing.assert_close(got, expected)                 # eval: plain mean of the features
    first, second = model(bytes_in, words, offsets), model(bytes_in, words, offsets)
    torch.testing.assert_close(first, second)                 # no dropout outside training
    model.train()
    assert model(bytes_in, words, offsets).shape == (2, 3)


def test_out_of_scope_output_modes_targets_and_public_scores():
    import numpy as np
    from langid32.training.train import internal_targets
    from langid32.training.inference import public_scores, output_count
    # columns: en, fr, other (other at index 2); rows: en, oos group 1, oos unknown (mix), masked
    labels = np.array([[1, 0, 0], [0, 0, 1], [1, 0, 1], [-1, 0, 1]], dtype=np.int8)
    groups = np.array([-1, 1, -2, 0])
    assert (internal_targets(labels, groups, "single", 2, 0) == labels).all()
    assert internal_targets(labels, groups, "none", 2, 0).tolist() == [[1, 0], [0, 0], [1, 0], [-1, 0]]
    assert internal_targets(labels, groups, "groups", 2, 2).tolist() == [
        [1, 0, 0, 0], [0, 0, 0, 1], [1, 0, -1, -1], [-1, 0, 1, 0]]
    hyper = {"oos_output": "groups", "other_index": 2, "oos_groups": ["a", "b"]}
    assert output_count(hyper, 3) == 4
    raw = np.array([[0.9, 0.1, 0.2, 0.7]], dtype=np.float32)
    assert np.allclose(public_scores(raw, hyper), [[0.9, 0.1, 0.7]])
    none = {"oos_output": "none", "other_index": 2}
    assert output_count(none, 3) == 2
    assert np.allclose(public_scores(raw[:, :2], none), [[0.9, 0.1, 0.1]])


def test_out_of_scope_groups_follow_near_and_script(tmp_path):
    from langid32.training.train import out_of_scope_groups
    cfg = tmp_path / "oos.toml"
    cfg.write_text('[languages]\nbos_Latn = { group = "neighbour", near = ["hr"] }\n'
                   'hin_Deva = { group = "distant" }\nkat_Geor = { group = "distant" }\n')
    groups = out_of_scope_groups(cfg, {"near": {"hr": "bcms"}, "script": {"Deva": "brahmic"}})
    assert groups == {"bos_Latn": "bcms", "hin_Deva": "brahmic", "kat_Geor": "distant-other-script"}
