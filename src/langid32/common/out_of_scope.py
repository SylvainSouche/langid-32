"""Out-of-scope ("other") data and the augmentations that teach what is not a language.

* Out-of-scope sentences: languages outside the 34, labelled other = 1 (config/out-of-scope.toml).
* Name-only fragments: places, organisations, products, given names, numbers and codes,
  labelled with no language present (all targets 0).
* Name injection: an ordinary sentence with one or two such names inserted keeps its own label.
* Diacritic stripping: a Latin-script sentence written without accents keeps its own label.
"""
from __future__ import annotations

import hashlib
import random
import re
import tomllib
import unicodedata
from pathlib import Path

from langid32.common import near_languages

OTHER = "other"

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = ROOT / "config" / "out-of-scope.toml"
DEFAULT_NAMES = ROOT / "config" / "name-fragments.txt"

_SENTENCE_END = re.compile(r"(?<=[.!?。！？])\s+|(?<=[。！？।۔])")
_LETTER = re.compile(r"[^\W\d_]", re.UNICODE)
_REPEAT = re.compile(r"(.)\1{5,}")
_SPECIAL = {"þ": "th", "Þ": "Th", "ð": "d", "Ð": "D", "æ": "ae", "Æ": "Ae", "ø": "o", "Ø": "O",
            "ß": "ss", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ı": "i", "œ": "oe", "Œ": "Oe"}


def _resolve(path: Path | str | None, default: Path) -> Path:
    """Relative paths in the configuration are relative to the repository root."""
    if not path:
        return default
    path = Path(path)
    return path if path.is_absolute() or path.exists() else ROOT / path


def load_config(path: Path | None = None) -> dict:
    with _resolve(path, DEFAULT_CONFIG).open("rb") as stream:
        config = tomllib.load(stream)
    for code, entry in config["languages"].items():
        if entry.get("group") not in ("neighbour", "distant"):
            raise ValueError(f"{code}: group must be neighbour or distant")
        entry.setdefault("mask", [])
        entry.setdefault("near", [])
        entry.setdefault("held_out", False)
        entry.setdefault("require_any", "")
    sizes = near_languages.outside(near_languages.load_groups(config["near_languages"])) if config.get("near_languages") else {}
    if unknown := set(sizes) - set(config["languages"]):
        raise ValueError(f"near-languages: not in the out-of-scope set: {sorted(unknown)}")
    for code, entry in config["languages"].items():
        if code in sizes:
            if entry["group"] != "neighbour" or "target" in entry:
                raise ValueError(f"{code}: a near language is a neighbour, with its size in near-languages only")
            entry["target"] = sizes[code]["sentences"]
            entry["every_epoch"], entry["tested"] = sizes[code]["every_epoch"], sizes[code]["tested"]
        elif entry["group"] == "neighbour" and sizes:
            raise ValueError(f"{code}: a neighbour needs a group and a size in near-languages")
        if isinstance(entry.get("sources"), list):          # the same number from each
            share, left = divmod(target_for(config, code), len(entry["sources"]))
            entry["sources"] = {name: share + (i < left) for i, name in enumerate(entry["sources"])}
    for code in config.get("plain_text_check", {}).get("pairs", {}):
        if code not in config["languages"]:
            raise ValueError(f"plain_text_check: {code} is not an out-of-scope language")
    return config


def target_for(config: dict, code: str) -> int:
    entry = config["languages"][code]
    if "target" in entry:   # per-language override
        return int(entry["target"])
    targets = config["targets"]
    return int(targets["held_out"] if entry["held_out"] else targets[entry["group"]])


def has_required_marker(sentence: str, markers: str) -> bool:
    """True when no markers are configured, or the sentence contains at least one of them."""
    return not markers or any(character in sentence for character in markers)


def split_sentences(text: str) -> list[str]:
    """Sentences of a web document: split on lines, then on sentence-final punctuation."""
    result = []
    for line in str(text or "").splitlines():
        line = " ".join(line.split())
        if line:
            parts = (part.strip().lstrip("-–—•*·>").strip() for part in _SENTENCE_END.split(line))
            result.extend(part for part in parts if part)
    return result


def plausible_sentence(text: str, min_chars: int, max_chars: int) -> bool:
    """Cheap web-noise filter: length, mostly letters, no runs of one character."""
    if not min_chars <= len(text) <= max_chars:
        return False
    letters = len(_LETTER.findall(text))
    if letters < 0.6 * len(text.replace(" ", "")):
        return False
    if _REPEAT.search(text) or text.count("|") > 1 or "{" in text or "}" in text:
        return False
    return True


def normalized_hash(text: str) -> str:
    folded = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
    return hashlib.sha256(folded.encode("utf-8")).hexdigest()


class GlotLID:
    """Sentence-level check that a sentence is in the language its document was filed under."""

    def __init__(self, repo: str, filename: str, revision: str | None = None):
        import fasttext

        from langid32.common.downloads import hub_file

        fasttext.FastText.eprint = lambda *args, **kwargs: None
        self.path = hub_file(repo, filename, revision)
        self.model = fasttext.load_model(self.path)

    def predict(self, texts: list[str]) -> list[tuple[str, float]]:
        # The low-level call avoids fasttext's NumPy 2 incompatibility in predict().
        result = []
        for text in texts:
            labels = self.model.f.predict(text.replace("\n", " "), 1, 0.0, "strict")
            if labels:
                probability, label = labels[0]
                result.append((label.removeprefix("__label__"), float(probability)))
            else:
                result.append(("", 0.0))
        return result


# --- Serbian script ---------------------------------------------------------------------

_SR_LATIN = dict(zip("абвгдђежзијклмнопрстћуфхцчшАБВГДЂЕЖЗИЈКЛМНОПРСТЋУФХЦЧШ",
                     "abvgdđežzijklmnoprstćufhcčšABVGDĐEŽZIJKLMNOPRSTĆUFHCČŠ"))
_SR_DIGRAPHS = {"љ": "lj", "њ": "nj", "џ": "dž", "Љ": "Lj", "Њ": "Nj", "Џ": "Dž"}
_CYRILLIC = re.compile("[\u0400-\u04FF]")


def serbian_to_latin(text: str) -> str | None:
    """Serbian Cyrillic to the standard Latin alphabet (one letter or digraph per letter, the
    mapping sr.wikipedia uses for its Latin view). None when Cyrillic letters outside the
    Serbian alphabet remain (Russian, Ukrainian, Macedonian ...): those are not Serbian text."""
    out = []
    for index, char in enumerate(text):
        if char in _SR_DIGRAPHS:
            latin = _SR_DIGRAPHS[char]
            following = text[index + 1:index + 2]
            preceding = text[index - 1:index] if index else ""
            if char.isupper() and (following.isupper() or (not following.isalpha() and preceding.isupper())):
                latin = latin.upper()   # ЉУБАВ -> LJUBAV
            out.append(latin)
        else:
            out.append(_SR_LATIN.get(char, char))
    result = "".join(out)
    return None if _CYRILLIC.search(result) else result


TRANSFORMS = {"serbian_to_latin": serbian_to_latin}


# --- name fragments ---------------------------------------------------------------------

def load_names(path: Path | None = None) -> list[str]:
    names = []
    for line in _resolve(path, DEFAULT_NAMES).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            names.append(line)
    if len(set(names)) != len(names):
        raise ValueError("name-fragments.txt has duplicate entries")
    return names


def split_names(names: list[str], seed: str, held_fraction: float = 0.25) -> dict[str, list[str]]:
    """Train names vs names kept for validation/test, by a stable hash of each entry."""
    parts = {"train": [], "evaluation": []}
    for name in names:
        value = int.from_bytes(hashlib.sha256((seed + "\0" + name).encode()).digest()[:8], "big") / 2**64
        parts["evaluation" if value < held_fraction else "train"].append(name)
    return parts


def _code(rng: random.Random) -> str:
    kind = rng.randrange(6)
    if kind == 0:
        return str(rng.randrange(1, 10**rng.randint(1, 6)))
    if kind == 1:
        return f"{rng.randint(1, 28)}.{rng.randint(1, 12)}.{rng.randint(1950, 2030)}"
    if kind == 2:
        return f"{rng.randint(1950, 2030)}–{rng.randint(1950, 2030)}"
    if kind == 3:
        return f"v{rng.randint(0, 9)}.{rng.randint(0, 20)}.{rng.randint(0, 9)}"
    if kind == 4:
        letters = "ABCDEFGHJKLMNPRSTUVWXYZ"
        return "".join(rng.choice(letters) for _ in range(rng.randint(2, 4))) + "-" + str(rng.randint(1, 999))
    return f"{rng.randint(1, 99)},{rng.randint(0, 99):02d} %"


def name_only_fragment(names: list[str], rng: random.Random) -> str:
    """A short string of names, numbers and codes with no language evidence."""
    parts = [rng.choice(names) if rng.random() < 0.75 else _code(rng) for _ in range(rng.randint(1, 5))]
    separator = rng.choice([" ", ", ", " · ", " – ", " / ", "; "])
    return separator.join(parts)


def inject_names(text: str, names: list[str], rng: random.Random) -> str:
    """Insert one or two names at word boundaries; the sentence keeps its own language."""
    words = text.split(" ")
    for _ in range(rng.randint(1, 2)):
        name = rng.choice(names)
        if rng.random() < 0.3:
            name = rng.choice(["«", "“", "\"", "("]) + name + rng.choice(["»", "”", "\"", ")"])
        words.insert(rng.randint(0, len(words)), name)
    return " ".join(words)


def strip_diacritics(text: str) -> str:
    text = "".join(_SPECIAL.get(c, c) for c in text)
    return unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", text)
                                                if unicodedata.category(c) != "Mn"))


def is_latin_with_diacritics(text: str) -> bool:
    """True when stripping would change the text and it is written in Latin script."""
    if strip_diacritics(text) == text:
        return False
    letters = [c for c in text if c.isalpha()]
    latin = sum(1 for c in letters if "LATIN" in unicodedata.name(c, ""))
    return bool(letters) and latin / len(letters) > 0.9
