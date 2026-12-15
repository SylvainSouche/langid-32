"""Conservative multilingual PII screening shared by all acquisition adapters.

High-confidence identifiers are rejected. Ambiguous person-name candidates and
source-provided privacy flags are quarantined before any acquisition quota.
This deterministic screen is intentionally conservative, not a claim of
perfect multilingual named-entity recognition.
"""
from __future__ import annotations

import ipaddress
import re
import unicodedata
from dataclasses import dataclass

# Addresses written with a space around "@" ("name @ example.net", a common way past
# address harvesters) or with the "@" spelled out ("name [at] example [dot] net"). A full stop
# right after the address ends the sentence, not the address.
EMAIL = re.compile(r"(?i)(?<![\w.+-])[\w.+-]+ ?@ ?[\w-]+(?:\.[\w-]+)*\.[A-Z]{2,}(?![A-Za-z0-9_-]|\.[A-Za-z0-9])")
OBFUSCATED_EMAIL = re.compile(
    r"(?i)[\w.+-]+\s*[\[({<]\s*(?:at|arobase|chez|ät|kropka|pikk)\s*[\])}>]\s*[\w-]+"
    r"|[\w-]+\s*[\[({<]\s*(?:dot|point|punkt|pisteet|piste|tečka|bodka|pika)\s*[\])}>]\s*[A-Z]{2,}\b"
)
URL = re.compile(r"(?i)(?:https?://|www\.)\S+")
IPV4 = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")
IPV6_CANDIDATE = re.compile(r"(?<![\w:])(?:[0-9A-Fa-f]{0,4}:){2,7}[0-9A-Fa-f]{0,4}(?![\w:])")
LONG_NUMBER = re.compile(r"(?<!\w)\d{9,}(?!\w)")
PHONE_CANDIDATE = re.compile(r"(?<!\w)\+?\d[\d\s()./-]{6,}\d(?!\w)")

STREET = re.compile(
    r"(?i)\b(?:street|st\.?|road|rd\.?|avenue|ave\.?|boulevard|blvd\.?|"
    r"lane|drive|way|strasse|straße|platz|rue|chemin|route|calle|carrer|"
    r"via|viale|ulica|ul\.?|cesta|ulice|utca|gata|gatan|veg(?:en)?|"
    r"gade|kadun|tie|katu|улица|проспект|شارع)\b"
)
HOUSE_NUMBER = re.compile(
    r"(?i)\b\d{1,5}\s+(?:[\wÀ-ž.'’-]+\s+){0,4}"
    r"(?:street|st\.?|road|rd\.?|avenue|ave\.?|boulevard|blvd\.?|lane|drive|way|"
    r"strasse|straße|platz|rue|chemin|route|calle|carrer|via|viale|ulica|ul\.?|"
    r"cesta|ulice|utca|gata|gatan|veg(?:en)?|gade|kadun|tie|katu|улица|проспект|شارع)\b"
)
STREET_TRAILING_NUMBER = re.compile(
    r"(?i)\b(?:street|st\.?|road|rd\.?|avenue|ave\.?|boulevard|blvd\.?|lane|drive|rue|chemin|route|calle|"
    r"carrer|via|viale|ulica|ul\.?|cesta|utca|gata|gatan|veg(?:en)?|gade|"
    r"kadun|tie|katu|улица|проспект|شارع)\s+(?:[\wÀ-ž.'’-]+\s+){0,4}\d{1,5}\b"
)
CJK_ADDRESS = re.compile(
    r"(?:〒\s*\d{3}-?\d{4}|"
    r"[一-龯]{2,}(?:都|道|府|県|市|区|町|村)[一-龯ぁ-んァ-ヶー0-9-]{0,20}\d{1,5}(?:[-丁目番地号]\d{0,5})*|"
    r"[一-龯]{2,}(?:省|市|区|县|縣|镇|鎮|路|街|大道|弄|巷)[一-龯0-9-]{0,20}\d{1,5}(?:号|號|弄|巷|室)?|"
    r"[\uac00-\ud7a3]{2,}(?:로|길)\s*\d{1,5}(?:번길|번지)?)"
)
HONORIFIC = re.compile(
    r"(?i)\b(?:mr|mrs|ms|miss|dr|prof|professor|herr|frau|monsieur|"
    r"madame|signor|signora|señor|señora|señorita|sir|dame)\.?\s+"
    r"[A-ZÀ-ÖØ-Þ][\wÀ-ÖØ-öø-ÿ'’-]+(?:\s+[A-ZÀ-ÖØ-Þ][\wÀ-ÖØ-öø-ÿ'’-]+){0,2}"
)
PERSON_CONTEXT = re.compile(
    r"(?i)\b(?:contact|ask for|call|email|phone|written by|author|"
    r"submitted by|signed by|prepared by|according to|spoke to|"
    r"patient|customer|employee|recipient)\s*[:,-]?\s*"
    r"([A-ZÀ-ÖØ-Þ][\wÀ-ÖØ-öø-ÿ'’-]+(?:\s+[A-ZÀ-ÖØ-Þ][\wÀ-ÖØ-öø-ÿ'’-]+){0,2})"
)
# A person introducing themselves ("je m'appelle …", "my name is …"): the next words are
# almost always a name, whatever their capitalisation ("philippe NOIRIEL").
SELF_INTRODUCTION = re.compile(
    r"(?i)(?<!\w)(?:"
    r"je m['’]appelle|mon nom est|je me nomme|my name is|my name['’]s|"
    r"ich hei(?:ß|ss)e|mein name ist|me llamo|mi nombre es|em dic|el meu nom és|"
    r"mi chiamo|il mio nome è|(?:o )?meu nome é|chamo-me|eu me chamo|"
    r"mijn naam is|ik heet|jeg hedder|mit navn er|jag heter|mitt namn är|jeg heter|"
    r"mitt navn er|eg heiter|namnet mitt er|ég heiti|nafn mitt er|(?:minun )?nimeni on|"
    r"minu nimi on|mu nimi on|mani sauc|mans vārds ir|mano vardas|mane vadina|"
    r"nazywam się|mam na imię|jmenuji se|jmenuju se|mé jméno je|volám sa|menujem sa|"
    r"moje meno je|moje ime je|ime mi je|zovem se|a nevem|numele meu este|mă numesc|"
    r"is ainm dom|jisimni|ονομάζομαι|με λένε|το όνομά μου είναι|казвам се|името ми е|"
    r"меня зовут|мо[её] имя|benim adım|ismim|اسمي"
    r")\s+\w"
)
CJK_SELF_INTRODUCTION = re.compile(r"我叫|我的名字(?:是|叫)|私の名前は|と申します|제 이름은|저의 이름은")
CJK_PERSON_CONTEXT = re.compile(
    r"(?:氏名|名前|担当者|著者|連絡先|申請者|患者|顧客)\s*[:：]?\s*[一-龯]{2,4}|"
    r"(?:姓名|名字|联系人|聯絡人|作者|申请人|患者|客户)\s*[:：]?\s*[一-龯]{2,4}|"
    r"(?:성명|이름|담당자|작성자|연락처|환자|고객)\s*[:：]?\s*[가-힣]{2,4}"
)
CAPITALIZED_PAIR = re.compile(
    r"\b([A-ZÀ-ÖØ-ÞΑ-ΩΆΈΉΊΌΎΏА-ЯЁ][\wÀ-ÖØ-öø-ÿ'’-]+)\s+"
    r"([A-ZÀ-ÖØ-ÞΑ-ΩΆΈΉΊΌΎΏА-ЯЁ][\wÀ-ÖØ-öø-ÿ'’-]+)\b"
)
# Compact multilingual given-name lexicon; contextual and source-provided flags
# cover names not present here. Place names such as New York/United States are
# not treated as people merely because they are capitalized.
GIVEN_NAMES = {
    "aaron", "adam", "adrian", "agata", "agnes", "alain", "alberto", "alex",
    "alexander", "alexandra", "alice", "alicia", "amanda", "ana", "andrea",
    "andreas", "andrew", "anna", "anne", "anton", "antonio", "aria", "arno",
    "arthur", "barbara", "ben", "benjamin", "bruno", "carlos", "caroline",
    "catherine", "charles", "christian", "christina", "claire", "daniel",
    "david", "elena", "elias", "elise", "elisabeth", "ella", "emil", "emilia",
    "emma", "erik", "eva", "fabian", "felix", "francesca", "francisco",
    "frank", "frederik", "gabriel", "george", "giulia", "greta", "hanna",
    "hannah", "henri", "henrik", "hugo", "isabel", "isabella", "ivan",
    "jacob", "james", "jan", "jane", "jean", "johan", "johann", "john",
    "jonas", "jose", "julia", "julian", "karen", "karl", "katarina", "kate",
    "laura", "leon", "liam", "linda", "lisa", "luca", "lucas", "lucia",
    "lucy", "luis", "luka", "maria", "marie", "marina", "mark", "marta",
    "martin", "matej", "mathias", "matthew", "max", "michael", "michal",
    "mila", "miriam", "natalia", "nicolas", "nikola", "noah", "olga",
    "oliver", "oscar", "paul", "pavel", "peter", "pierre", "rafael",
    "raquel", "robert", "sara", "sarah", "sofia", "sophie", "stefan",
    "sven", "thomas", "tim", "tomas", "victor", "viktor", "william",
    "yann", "zuzana", "Αλέξανδρος", "Γιώργος", "Ελένη", "Μαρία",
    "Николай", "Александр", "Анна", "Мария",
}
GIVEN_NAMES = {name.casefold() for name in GIVEN_NAMES}
FLAG_KEYS = (
    "privacy_flags", "sensitive_info", "sensitive_information",
    "personal_data", "pii", "is_pii", "has_personal_information",
)
PERSONAL_METADATA_KEYS = {
    "author", "author_name", "person_name", "full_name", "contact_name",
    "recipient_name", "speaker_name", "participant_name", "contributor_name",
    "owner_name", "editor_name", "manager_name", "first_name", "last_name",
    "given_name", "family_name", "submitted_by", "created_by", "user_name",
    "username", "user_id", "client_id", "contributor_id", "author_id",
    "contact_id", "email", "email_address", "phone", "phone_number",
    "telephone", "address", "ip_address", "street_address", "postal_address",
    "date_of_birth", "birth_date",
}
TEXTUAL_IDENTITY_METADATA_KEYS = {
    "title", "publisher", "creator", "contributor", "speaker", "name",
    "contact", "owner", "maintainer", "editor", "manager",
}


@dataclass(frozen=True)
class PrivacyResult:
    accepted: bool
    status: str
    flags: tuple[str, ...]


def _metadata_flags(record: dict | None) -> list[str]:
    if not isinstance(record, dict):
        return []
    found = []
    for key in FLAG_KEYS:
        value = record.get(key)
        if value in (None, False, "", [], {}):
            continue
        if isinstance(value, (list, tuple, set)):
            found.extend(str(item) for item in value if item)
        elif value is True:
            found.append(key)
        elif isinstance(value, str) and value.strip().lower() not in {"false", "no", "none", "0", "clean"}:
            found.append(f"{key}:{value.strip()}")
        elif value not in (False, 0):
            found.append(key)
    return found


def _has_ipv4(text: str) -> bool:
    for match in IPV4.finditer(text):
        try:
            if ipaddress.ip_address(match.group()).version == 4:
                return True
        except ValueError:
            continue
    return False


def _has_ipv6(text: str) -> bool:
    for match in IPV6_CANDIDATE.finditer(text):
        try:
            if ipaddress.ip_address(match.group()).version == 6:
                return True
        except ValueError:
            continue
    return False


def _has_phone_like(text: str) -> bool:
    for match in PHONE_CANDIDATE.finditer(text):
        raw = match.group()
        digits = re.sub(r"\D", "", raw)
        separators = sum(raw.count(char) for char in " -()./")
        if 9 <= len(digits) <= 15 and (separators >= 2 or "+" in raw):
            return True
    return False


def _has_ambiguous_name(text: str) -> bool:
    return any(
        match.group(1).casefold() in GIVEN_NAMES
        for match in CAPITALIZED_PAIR.finditer(text)
    )

def screen_text(value: str, *, record: dict | None = None,
                uncertain_action: str = "quarantine") -> PrivacyResult:
    text = unicodedata.normalize("NFC", " ".join(str(value or "").split()))
    metadata_flags = _metadata_flags(record)
    if not text:
        return PrivacyResult(False, "rejected", ("empty_text",))
    high_confidence = (
        ("email", EMAIL.search(text) or OBFUSCATED_EMAIL.search(text)),
        ("url", URL.search(text)),
        ("ipv4", _has_ipv4(text)),
        ("ipv6", _has_ipv6(text)),
        ("phone_or_long_identifier", _has_phone_like(text) or LONG_NUMBER.search(text)),
        ("street_address", (STREET.search(text) and (HOUSE_NUMBER.search(text) or STREET_TRAILING_NUMBER.search(text))) or CJK_ADDRESS.search(text)),
        ("person_name_honorific", HONORIFIC.search(text)),
        ("person_name_context", PERSON_CONTEXT.search(text) or CJK_PERSON_CONTEXT.search(text)),
        ("person_name_self_introduction", SELF_INTRODUCTION.search(text) or CJK_SELF_INTRODUCTION.search(text)),
    )
    rejected = [name for name, matched in high_confidence if matched]
    if rejected:
        return PrivacyResult(False, "rejected", tuple(sorted(set(rejected))))
    uncertain = list(metadata_flags)
    if _has_ambiguous_name(text):
        uncertain.append("ambiguous_proper_name")
    if uncertain:
        status = "quarantined" if uncertain_action == "quarantine" else "rejected"
        return PrivacyResult(False, status, tuple(sorted(set(uncertain))))
    return PrivacyResult(True, "clean", ())


def sanitize_provenance(value: dict | None) -> tuple[dict, tuple[str, ...]]:
    """Remove contributor identity fields and unsafe person-bearing metadata values."""
    if not isinstance(value, dict):
        return {}, ()
    cleaned = dict(value)
    removed = []
    for key in PERSONAL_METADATA_KEYS:
        field_value = cleaned.get(key)
        if field_value not in (None, "", [], {}):
            cleaned.pop(key, None)
            removed.append(key)
    for key in TEXTUAL_IDENTITY_METADATA_KEYS:
        field_value = cleaned.get(key)
        if isinstance(field_value, str) and field_value.strip():
            result = screen_text(field_value, uncertain_action="reject")
            if not result.accepted:
                cleaned.pop(key, None)
                removed.append(key)
    return cleaned, tuple(sorted(set(removed)))


def screen_record(record: dict, *, uncertain_action: str = "quarantine") -> PrivacyResult:
    provenance = record.get("provenance") if isinstance(record.get("provenance"), dict) else {}
    merged = dict(provenance)
    for key in FLAG_KEYS:
        if key in record:
            merged[key] = record[key]
    return screen_text(record.get("text", ""), record=merged,
                       uncertain_action=uncertain_action)
