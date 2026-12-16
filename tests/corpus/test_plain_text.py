"""Plain national-language sentences filed under a related regional language."""
import importlib.util
import random
from collections import Counter
from pathlib import Path

import pytest

from langid32.common.out_of_scope import load_config
from langid32.corpus import plain_text

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("acquire_out_of_scope", ROOT / "corpus/acquire_out_of_scope.py")
acquire = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acquire)

# Two invented languages that share half of their words.
SHARED = [f"mot{a}" for a in "abcdefghij"]
PLAIN = SHARED + [f"le{a}" for a in "abcdefghij"]
VARIETY = SHARED + [f"lo{a}" for a in "abcdefghij"]


def sentences(vocabulary, count, seed, topic=0.0):
    rng = random.Random(seed)
    return [" ".join(rng.choices(vocabulary, k=8) + (["topique"] if rng.random() < topic else []))
            for _ in range(count)]


def test_words_keep_elisions_and_leave_out_names():
    assert plain_text.words("L’arpitan de Savoie, aujourd'hui (2009)") == ["l'", "arpitan", "de", "aujourd'", "hui"]


def test_plain_sentences_are_found_even_about_the_topic():
    reference = plain_text.word_counts(sentences(PLAIN, 500, 1))
    variety, plain = sentences(VARIETY, 400, 2, topic=0.1), sentences(PLAIN, 30, 3, topic=1.0)
    assert "topique" not in reference                # the word is unknown to the published language
    found = plain_text.plain_language(variety + plain, {"fr": reference}, 0.9, 3)
    assert found[400:].count("fr") >= 28
    assert found[:400].count("fr") <= 4


def test_short_sentences_are_kept():
    reference = plain_text.word_counts(sentences(PLAIN, 500, 1))
    assert plain_text.plain_language(["lea leb"], {"fr": reference}, 0.0, 3) == [None]


def test_acquisition_drops_and_counts_them(monkeypatch):
    reference = plain_text.word_counts(sentences(PLAIN, 500, 1))
    monkeypatch.setattr(acquire, "reference_profile", lambda language, check: reference)
    candidates = [{"sentence": s} for s in sentences(VARIETY, 400, 2) + sentences(PLAIN, 30, 3)]
    config = {"plain_text_check": {"enabled": True, "min_probability": 0.9, "min_words": 3, "pairs": {"frp_Latn": ["fr"]}}}
    reasons = Counter()
    kept = acquire.drop_plain("frp_Latn", candidates, config, reasons)
    assert reasons["plain_fr"] >= 28 and len(kept) == len(candidates) - reasons["plain_fr"]
    assert acquire.drop_plain("bos_Latn", candidates, config, reasons) is candidates
    config["plain_text_check"]["enabled"] = False
    assert acquire.drop_plain("frp_Latn", candidates, config, reasons) is candidates


def test_configured_pairs():
    config = load_config()
    pairs = config["plain_text_check"]["pairs"]
    assert pairs["frp_Latn"] == ["fr", "it"]
    assert not {"bos_Latn", "fit_Latn"} & set(pairs)   # too close, or not found reliably
    assert "hr" not in pairs["srp_Latn"]


def test_unknown_language_in_pairs_is_refused(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text('[plain_text_check.pairs]\nzzz_Latn = ["fr"]\n[languages]\n')
    with pytest.raises(ValueError, match="zzz_Latn"):
        load_config(path)


def test_removal_counts_are_reported():
    assert acquire.plain_removed({"reasons": {"accepted": 9, "plain_fr": 3, "plain_es": 1, "duplicate": 2}}) == {"es": 1, "fr": 3}


def test_published_sentences_are_selected_first():
    published = {"b" * 24, "d" * 24}
    order = sorted([c * 64 for c in "abcd"], key=lambda digest: acquire.published_first(digest, published))
    assert [digest[0] for digest in order] == ["b", "d", "a", "c"]
    rows = [{"id": "oos:frp_Latn:" + c * 24} for c in "ab"]
    assert acquire.published_counts(rows, published) == {"published": 2, "kept": 1, "new": 1}
    assert acquire.published_digests("frp_Latn", {}) == set()


def test_acquisition_keeps_published_sentences(monkeypatch, tmp_path):
    texts = [f"Cen est una frâsa numerô {'x' * n} por l'èprôva." for n in range(1, 6)]
    documents = [("f", {"id": str(i), "text": text + "\n" + text}) for i, text in enumerate(texts)]
    monkeypatch.setattr(acquire, "documents", lambda *args: iter(documents))
    monkeypatch.setattr(acquire, "published_digests",
                        lambda code, settings: {acquire.normalized_hash(t)[:24] for t in texts[3:]})

    class Lid:
        def predict(self, sentences):
            return [("frp_Latn", 0.9)] * len(sentences)
    config = load_config()
    config["plain_text_check"]["enabled"] = False
    config["languages"]["frp_Latn"]["target"] = 3
    config["acquisition"]["oversample"] = 10
    report = acquire.acquire_language("frp_Latn", config, Lid(), "r", tmp_path)
    assert report["selection"] == {"published": 2, "kept": 2, "new": 1}
    assert report["reasons"]["duplicate"] == 5        # each sentence stands twice in its document
