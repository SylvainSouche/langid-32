import pytest

from langid32.language_check import LanguageCheck, agreed_other, iso3_class, from_config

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
    from langid32.settings import load_config

    rule = load_config()["acquisition"]["language_check"]
    assert rule["enabled"] is True
    assert set(rule["languages"]) == {"nb", "nn"}
    assert rule["detectors"] == ["glotlid-v4", "openlid-v3", "slide-fast"]
