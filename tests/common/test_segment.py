"""langid32.segment with a small stand-in model that knows a few words."""
import numpy as np
import pytest

from langid32.segment import breaks, split_languages, words

KNOWN = {"fr": {"il", "est", "parti", "sans", "attendre", "ma", "réponse", "bonjour", "à", "tous"},
         "en": {"see", "you", "tomorrow", "at", "the", "office", "good", "morning"}, "zh": {"大家", "好"}}


class Model:
    classes, clusters = ["fr", "en", "zh"], []

    def scores(self, texts):
        rows = []
        for text in texts:
            found = [text[a:b].strip(".,:!?，。\"").lower() for a, b in words(text)]
            rows.append([sum(w in KNOWN[c] for w in found) / max(1, len(found)) * .98 + .005 for c in self.classes])
        return np.array(rows, dtype=np.float32)

    def scores_and_presence(self, texts):
        return self.scores(texts), np.zeros((len(texts), 0))


@pytest.mark.parametrize("text, expected", [
    ("Il est parti sans attendre ma réponse.", ["fr"]),
    ("Il est parti sans attendre. See you tomorrow at the office.", ["fr", "en"]),
    ("il est parti sans attendre see you tomorrow at the office", ["fr", "en"]),
    ("Good morning 大家好，大家好。", ["en", "zh"]),
    ("Bonjour à tous\nGood morning", ["fr", "en"]),
    ("Bonjour à tous\n12:30\nGood morning", ["fr", "en"]),
    ("12:30, 45, 78 %", [None]), ("", []), ("   ", [None])])
def test_pieces(text, expected):
    pieces = split_languages(text, Model())
    assert "".join(p for p, _, _ in pieces) == text
    assert [language for _, language, _ in pieces] == expected


def test_change_inside_a_sentence_falls_between_the_right_words():
    pieces = split_languages("il est parti sans attendre see you tomorrow at the office", Model())
    assert pieces[0][0] == "il est parti sans attendre "


def test_breaks():
    text = "Un, deux. Three четыре"
    assert breaks(text, words(text)).tolist() == [0, 1, 2, 2]


def test_a_model_is_needed(monkeypatch):
    monkeypatch.delenv("LANGID32_MODEL", raising=False)
    with pytest.raises(ValueError):
        split_languages("Bonjour")


def test_a_second_model_names_the_pieces_and_unnamed_words_join_a_neighbour():
    class Namer(Model):
        def scores(self, texts):
            return np.array([[.9, .1, .0] if "parti" in t else [.1, .2, .0] for t in texts], dtype=np.float32)

    text = "il est parti sans attendre see you tomorrow at the office"
    assert [(p, c) for p, c, _ in split_languages(text, Model(), Namer())] == [(text, "fr")]


def test_a_piece_inside_a_clear_sentence_needs_both_models():
    text = "il est parti sans attendre ma réponse see you tomorrow at the office"

    class Sure(Model):
        """Finds the sentence French; names the English piece only when told to."""
        def __init__(self, english):
            self.english = english

        def scores(self, texts):
            return np.array([[.95, .01, 0] if "parti" in t else [.05, self.english, 0] for t in texts], dtype=np.float32)

    assert [c for _, c, _ in split_languages(text, Model(), Sure(.95))] == ["fr", "en"]
    assert [c for _, c, _ in split_languages(text, Model(), Sure(.7))] == ["fr"]
