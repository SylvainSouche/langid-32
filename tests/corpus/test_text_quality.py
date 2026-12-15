from langid32.corpus.privacy import screen_text
from langid32.corpus.text_quality import effective_length, effective_letters, is_one_word, repair_encoding


def test_cjk_characters_count_several_for_minimums():
    assert effective_length("我今天很高兴。") == 6 * 3 + 1           # passes a 12-character minimum
    assert effective_length("你好。") == 7                         # does not
    assert effective_length("안녕하세요") == 10
    assert effective_letters("abc 我") == 3 + 3
    assert effective_length("Hello there") == len("Hello there")


def test_double_decoded_utf8_is_repaired():
    assert repair_encoding("V stelÃ¡rnej astronÃ³mii") == ("V stelárnej astronómii", "repaired")
    assert repair_encoding("doing this â€” taking part") == ("doing this — taking part", "repaired")
    # A non-breaking space can be the second byte of a damaged character ("Å" + U+00A0 = "Š").
    assert repair_encoding("Å tandardnÃ½m") == ("Štandardným", "repaired")


def test_damage_that_cannot_be_reversed_is_reported():
    assert repair_encoding("ma grande s½ur")[1] == "damaged"
    assert repair_encoding("Adem�s, tienen")[1] == "damaged"


def test_legitimate_text_is_left_alone():
    for text in ("SÃO PAULO É GRANDE", "Âge et sagesse", "formaður SÍ“ Við þökkum",
                 "42½p an bhulóg", "Kleinkläranlagen. „Ü“ steht", "C'est l'été."):
        assert repair_encoding(text) == (text, "clean"), text


def test_one_word_rows_only_in_languages_with_spaces():
    assert is_one_word("DisclosureOfSignificantInvestmentsInAssociatesExplanatory", "en")
    assert is_one_word("Kleinkläranlagen", "de")
    assert not is_one_word("Das ist gut.", "de")
    assert not is_one_word("我今天很高兴。", "zh")
    assert not is_one_word("今日はいい天気です。", "ja")


def test_spaced_and_spelled_out_addresses_are_rejected():
    for text in ("Mon adresse : g.bernard207 @ laposte.net si besoin.",
                 "She can be reached at rmessacar@ pulitzer.net.",
                 "Écrivez à jean [at] exemple [dot] com pour plus d'infos."):
        assert "email" in screen_text(text, uncertain_action="reject").flags, text
    assert screen_text("We meet at the town hall @ noon today.", uncertain_action="reject").accepted


def test_self_introductions_are_rejected():
    for text in ("Bonjour a tous. Je m'appelle philippe NOIRIEL et j'élève des canaris.",
                 "Hi, my name is Anna and I live here.", "Zdravo, zovem se Ivan i živim u Splitu.",
                 "Привет, меня зовут Олег.", "我叫王小明，今年二十岁。"):
        assert "person_name_self_introduction" in screen_text(text, uncertain_action="reject").flags, text
