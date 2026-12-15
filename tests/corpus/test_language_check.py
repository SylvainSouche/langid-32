import pytest

from langid32.corpus.language_check import LanguageCheck, agreed_other, iso3_class, from_config

GROUP = {"da", "nb", "nn", "sv"}


def test_iso3_class_maps_only_group_languages():
    assert iso3_class("__label__nob_Latn", GROUP) == "nb"
    assert iso3_class("__label__nor_Latn", GROUP) == "nb"
    assert iso3_class("__label__nno_Latn", GROUP) == "nn"
    assert iso3_class("__label__dan_Latn", GROUP) == "da"
    assert iso3_class("__label__swe_Latn", GROUP) == "sv"
    assert iso3_class("__label__eng_Latn", GROUP) is None
    assert iso3_class("__label__fao_Latn", GROUP) is None


@pytest.mark.parametrize("language, votes, expected", [
    ("nn", ["nb", "nb", "nb"], "nb"),     # unanimous other language: drop
    ("nn", ["nb", "nb", "nn"], None),     # one detector agrees with the label: keep
    ("nn", ["nb", "nb", None], None),     # one detector abstains or says outside the group: keep
    ("nn", ["nb", "da", "nb"], None),     # detectors disagree on the other language: keep
    ("nn", ["nn", "nn", "nn"], None),     # agrees with the label: keep
    ("nn", [], None),
])
def test_agreed_other(language, votes, expected):
    assert agreed_other(language, votes) == expected


def stub(answers):
    return lambda texts: [answers.get(t) for t in texts]


def test_language_check_with_stub_detectors():
    answers = {"bokmål": "nb", "nynorsk": "nn"}
    detectors = {name: stub(answers) for name in ("glotlid-v4", "openlid-v3", "slide-fast")}
    check = LanguageCheck({"languages": sorted(GROUP)}, detectors=detectors)
    assert check.applies("nn") and not check.applies("hr")
    assert check.check(["bokmål", "nynorsk", "english"], "nn") == ["nb", None, None]
    assert check.check([], "nn") == []


def test_unknown_detector_is_rejected():
    with pytest.raises(ValueError):
        LanguageCheck({"languages": ["nb"], "detectors": ["cld2"]}, detectors={})


def test_disabled_or_missing_config_returns_none():
    assert from_config({}) is None
    assert from_config({"acquisition": {"language_check": {"enabled": False}}}) is None


def test_release_profile_enables_the_nordic_check():
    from langid32.common.settings import load_config

    rule = load_config()["acquisition"]["language_check"]
    assert rule["enabled"] is True
    assert set(rule["languages"]) == {"nb", "nn"}
    assert rule["detectors"] == ["glotlid-v4", "openlid-v3", "slide-fast"]


def test_segments_split_on_punctuation_dashes_and_halves():
    from langid32.corpus.language_check import segments

    text = "Baby Girl mix is the perfect gift for a shower. Le mélange est un cadeau parfait pour les mères."
    parts = segments(text, 5)
    assert "Baby Girl mix is the perfect gift for a shower." in parts
    assert "Le mélange est un cadeau parfait pour les mères." in parts
    assert len(parts) == 4                                      # two sentences and two halves
    assert segments("Trop court pour être coupé.", 5) == []


def test_segment_check_finds_a_second_language():
    from langid32.corpus.language_check import SegmentCheck

    def detector(texts):
        return [("en", 0.99) if "gift" in t else ("sv", 0.95) if "hej" in t else ("fr", 0.99) for t in texts]
    rule = {"min_words": 5, "min_probability": 0.9, "skip_languages": ["zh", "ja"],
            "close_pairs": [["fr", "sv"]]}
    check = SegmentCheck(rule, ["fr", "en", "sv", "zh"],
                         detectors={"glotlid-v4": detector, "openlid-v3": detector})
    mixed = "This mix is the perfect gift for a shower. Le mélange est un cadeau parfait pour les mères."
    plain = "Le mélange est un cadeau parfait. Les saveurs sont fraise et kiwi pour la fête."
    close = "hej hej hej hej hej hej. Le mélange est un cadeau parfait pour les mères."
    assert check.check([mixed, plain, close], "fr") == ["en", None, None]
    assert not check.applies("zh") and check.applies("fr")


def test_segment_check_needs_both_detectors_and_enough_probability():
    from langid32.corpus.language_check import SegmentCheck

    sure = lambda texts: [("en", 0.99) if "gift" in t else ("fr", 0.99) for t in texts]
    unsure = lambda texts: [("en", 0.6) if "gift" in t else ("fr", 0.99) for t in texts]
    other = lambda texts: [("de", 0.99) if "gift" in t else ("fr", 0.99) for t in texts]
    mixed = ["This mix is the perfect gift for a shower. Le mélange est un cadeau parfait pour les mères."]
    for second in (unsure, other):
        check = SegmentCheck({}, ["fr", "en", "de"], detectors={"glotlid-v4": sure, "openlid-v3": second})
        assert check.check(mixed, "fr") == [None]


def test_release_profiles_enable_the_segment_check():
    from langid32.common.settings import load_config

    for path in ("config/langid32.toml", "config/langid32-40k.toml"):
        rule = load_config(path)["acquisition"]["segment_check"]
        assert rule["enabled"] is True and rule["detectors"] == ["glotlid-v4", "openlid-v3"]
        assert rule["min_words"] == 5 and rule["min_probability"] == 0.9
        assert set(rule["skip_languages"]) == {"zh", "ja"}


def whole_check(*probabilities, rule=None):
    from langid32.corpus.language_check import WHOLE_DETECTORS, WholeSentenceCheck

    def detector(probability):
        return lambda texts: [("en", probability) if "fail" in t else ("sv", 0.99) if "hej" in t
                              else (None, 0.99) if "frp" in t else ("es", 0.99) for t in texts]
    return WholeSentenceCheck(rule or {"close_pairs": [["es", "sv"]]}, ["es", "en", "sv"],
                              detectors=dict(zip(WHOLE_DETECTORS, map(detector, probabilities))))


def test_whole_sentence_check_reads_short_rows():
    check = whole_check(0.6, 0.9, 1.0, 0.5)
    texts = ["We cannot fail!", "No podemos perder", "hej", "frp"]      # last: outside our languages
    assert check.check(texts, "es") == ["en", None, None, None]
    assert check.check(["We cannot fail!"], "en") == [None]
    assert check.check([], "es") == []


def test_whole_sentence_check_needs_every_detector():
    assert whole_check(0.9, 0.9, 0.9, 0.49).check(["We cannot fail!"], "es") == [None]
    with pytest.raises(ValueError):
        whole_check(1, 1, 1, 1, rule={"detectors": ["cld2", "lid176"]})


def test_lid176_labels():
    assert iso3_class("__label__no", GROUP) == "nb"
    assert iso3_class("__label__sv", GROUP) == "sv"
    assert iso3_class("__label__sh", {"hr"}) is None       # Serbo-Croatian says nothing about hr
    assert iso3_class("__label__oc", GROUP) is None


def test_release_profiles_enable_the_whole_sentence_check():
    from langid32.common.settings import load_config

    for path in ("config/langid32.toml", "config/langid32-40k.toml"):
        rule = load_config(path)["acquisition"]["whole_sentence_check"]
        assert rule["enabled"] is True and len(rule["detectors"]) == 4 and rule["min_probability"] == 0.5
