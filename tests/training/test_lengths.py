"""Even text lengths: the scale, the redrawn rows and what must not change."""
import random
from collections import Counter

import pytest

from langid32.common.out_of_scope import normalized_hash
from langid32.common.text_lengths import band_of, factor, load_lengths
from langid32.training.lengths import places_for, shape, spread

LENGTHS = load_lengths()
EDGES = LENGTHS["bands"]["edges"]


def sentence(rng, words):
    return " ".join("".join(rng.choice("abcdefg") for _ in range(rng.randint(3, 8))) for _ in range(words)).capitalize() + "."


def rows(short, passages, seed=0):
    rng = random.Random(seed)
    made = [{"id": f"oos:xxx_Latn:s{i}", "text": sentence(rng, rng.randint(3, 25)), "origin": f"src{i % 3}"} for i in range(short)]
    made += [{"id": f"oos:xxx_Latn:p{i}", "text": " ".join(sentence(rng, 10) for _ in range(6)), "origin": "web"} for i in range(passages)]
    return made


def test_factors_follow_the_language_then_a_relative_then_the_script():
    assert factor(LENGTHS, "en") == 1.0
    assert factor(LENGTHS, "zh") < 0.4
    assert factor(LENGTHS, "fit_Latn", ["fi", "sv"]) == factor(LENGTHS, "fi")
    assert factor(LENGTHS, "rue_Cyrl", ["sk", "ru"]) == factor(LENGTHS, "ru")     # same script only
    assert factor(LENGTHS, "che_Cyrl") == LENGTHS["factors"]["script"]["Cyrl"]


def test_bands():
    assert [band_of(x, EDGES) for x in (9, 10, 39.9, 40, 300, 500, 501)] == [-1, 0, 0, 1, 5, 5, 6]


def test_places_sum_to_the_total():
    for total in (0, 1, 7, 803, 28905):
        assert sum(places_for(total, LENGTHS["bands"]["shares"])) == total


def test_spread_is_even_and_limited_by_stock():
    assert spread(10, {"a": 2, "b": 100, "c": 100}) == {"a": 2, "b": 4, "c": 4}
    assert spread(10, {"a": 2, "b": 3}) == {"a": 2, "b": 3}


@pytest.mark.parametrize("short, passages", [(1500, 0), (900, 150)])
def test_every_language_gets_the_target_spread(short, passages):
    data = rows(short, passages)
    places = places_for(1000, LENGTHS["bands"]["shares"])
    out, report = shape(data, LENGTHS, 1.0, places, random.Random(1))
    got = Counter(band_of(len(r["text"]), EDGES) for r in out)
    assert all(abs(got[b] - places[b]) <= 20 for b in range(6)), (got, places)
    assert report["rows"] == len(out)
    assert len({r["id"] for r in out}) == len(out)
    assert all(r["id"].startswith("oos:xxx_Latn:") for r in out)                    # training reads the language there
    joined = [r for r in out if r["made"] == "joined"]
    assert joined and all(len(r["source_ids"]) >= 2 for r in joined)


def test_a_sentence_in_another_language_is_never_cut_out_or_joined():
    data = rows(300, 100)
    bad = data[-1]["text"].split(". ")[2] + "."
    out, _ = shape(data, LENGTHS, 1.0, places_for(700, LENGTHS["bands"]["shares"]), random.Random(1), {normalized_hash(bad)})
    assert not any(r["text"] == bad or (r["made"] == "joined" and bad in r["text"]) for r in out)


def test_same_seed_same_rows():
    data = rows(500, 50)
    places = places_for(400, LENGTHS["bands"]["shares"])
    first = shape(data, LENGTHS, 1.0, places, random.Random(3))[0]
    assert first == shape(list(reversed(data)), LENGTHS, 1.0, places, random.Random(3))[0]


def test_training_never_repeats_a_test_text_not_even_cut_out_of_a_passage():
    from langid32.training.training_data import even_lengths
    rng = random.Random(5)
    base = rows(900, 150)
    held = base[-1]["text"].split(". ")[1] + "."          # inside a training passage and in the test
    data = [dict(r, code="xxx_Latn", split="train") for r in base]
    data.append({"id": "oos:xxx_Latn:t", "text": held, "origin": "web", "code": "xxx_Latn", "split": "test"})
    data += [{"id": f"oos:xxx_Latn:t{i}", "text": sentence(rng, 12), "origin": "web", "code": "xxx_Latn", "split": "test"} for i in range(50)]
    oos = {"languages": {"xxx_Latn": {"near": [], "held_out": False, "group": "distant"}}}
    train, test, _ = even_lengths(data, [], {}, [], oos, LENGTHS)
    seen = {normalized_hash(r["text"]) for r in data if r["split"] == "test"} | {normalized_hash(r["text"]) for r in test}
    assert train and test
    assert not seen & {normalized_hash(r["text"]) for r in train}
