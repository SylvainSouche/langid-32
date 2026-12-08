import random

import numpy as np

from langid32.train import Rows, short_crops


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
