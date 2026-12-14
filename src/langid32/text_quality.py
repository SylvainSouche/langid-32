"""Text checks shared by acquisition and candidate building: length weights, encoding repair
and one-word rows.

Length weights. Minimum lengths (characters, letters) are set for alphabetic scripts, where
a word is about 5 to 6 characters. A Chinese or Japanese character carries about a word or
half a word, a Korean syllable block about half a word. For *minimums* only, Han, kana and
Hangul therefore count as several characters (effective_length); maximums and byte limits
keep counting real characters. With a 12-character minimum, a 4-character Chinese sentence
passes and a 3-character greeting does not.

Encoding repair. Some sources hold UTF-8 text that was decoded a second time as Windows-1252
(or Latin-1): "astronómia" reads "astronÃ³mia", "—" reads "â€”". repair_encoding reverses that
when the text shows the pattern and the reversal yields clean UTF-8; it reports text that
still shows damage (including ISO-8859-15 "œ" read as "½", as in "s½ur"), which callers drop.

One-word rows. In languages whose script separates words with spaces, a row without a space
is a term, code or heading, not a sentence (unwrapped XBRL codes, glossary entries).
"""
from __future__ import annotations

import re

# Weight of one character for minimum lengths (others count 1).
HAN_KANA_WEIGHT = 3
HANGUL_WEIGHT = 2
HAN_KANA = re.compile(r"[぀-ヿ㐀-䶿一-鿿豈-﫿\U00020000-\U0002fa1f]")
HANGUL = re.compile(r"[가-힣ᄀ-ᇿ㄰-㆏]")

# Languages whose script does not separate words with spaces.
SPACELESS_LANGUAGES = frozenset({"zh", "ja"})

# Signs of UTF-8 decoded as Windows-1252/Latin-1: a lead byte of a UTF-8 sequence shown as a
# Latin-1 letter, followed by continuation bytes shown as U+0080-U+00BF or Windows-1252 specials.
# Accented capitals before a quote or a sign ("SÍ“", "NESCAFÉ®") look the same, so one such
# match alone is not taken as damage; these strict forms are, alone: Ã/Â + continuation
# ("Ã©", "Â°"), "â€"/"â„" (quotes, dashes, ™), and Ð/Ñ + continuation (Cyrillic).
_CP1252_SPECIALS = "€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ"
_CONTINUATION = "[\u0080-\u00bf" + _CP1252_SPECIALS + "]"
MOJIBAKE = re.compile("[\u00c2-\u00df]" + _CONTINUATION + "|[\u00e0-\u00ef]" + _CONTINUATION + "{2}")
STRICT_MOJIBAKE = re.compile("[ÃÂÐÑ]" + _CONTINUATION + "|â[€„]")
# Damage that cannot be reversed: the replacement character, and ISO-8859-15 "œ"/"Œ"/"Ÿ" shown
# as Latin-1 "½"/"¼"/"¾" between letters ("s½ur", "c½ur"; not "42½p").
UNREPAIRABLE = re.compile(r"\ufffd|(?<=[^\W\d_])[¼½¾](?=[^\W\d_])")


def _looks_damaged(text: str) -> bool:
    return bool(STRICT_MOJIBAKE.search(text)) or len(MOJIBAKE.findall(text)) >= 2


def effective_length(text: str) -> int:
    """Length for minimum checks: Han and kana count HAN_KANA_WEIGHT, Hangul HANGUL_WEIGHT."""
    return (len(text) + (HAN_KANA_WEIGHT - 1) * len(HAN_KANA.findall(text))
            + (HANGUL_WEIGHT - 1) * len(HANGUL.findall(text)))


def effective_letters(text: str) -> int:
    """Letter count for minimum checks, weighted as effective_length."""
    letters = sum(char.isalpha() for char in text)
    return (letters + (HAN_KANA_WEIGHT - 1) * len(HAN_KANA.findall(text))
            + (HANGUL_WEIGHT - 1) * len(HANGUL.findall(text)))


def _cp1252_bytes(text: str) -> bytes:
    out = bytearray()
    for char in text:
        try:
            out += char.encode("cp1252")
        except UnicodeEncodeError:
            if ord(char) > 0xFF:
                raise
            out.append(ord(char))      # bytes undefined in Windows-1252 were shown as Latin-1
    return bytes(out)


def repair_encoding(text: str) -> tuple[str, str]:
    """(text, status): status "clean", "repaired" or "damaged" (callers drop damaged text).

    Call before whitespace is collapsed: a non-breaking space can be the second byte of a
    damaged character ("Å" + U+00A0 is "Š").
    """
    if _looks_damaged(text):
        try:
            repaired = _cp1252_bytes(text).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return text, "damaged"
        if _looks_damaged(repaired) or UNREPAIRABLE.search(repaired):
            return text, "damaged"
        return repaired, "repaired"
    if UNREPAIRABLE.search(text):
        return text, "damaged"
    return text, "clean"


def is_one_word(text: str, language: str) -> bool:
    """True for a row without a space in a language whose script separates words."""
    return language not in SPACELESS_LANGUAGES and not any(char.isspace() for char in text.strip())
