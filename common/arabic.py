"""Arabic-aware text preprocessing for retrieval."""

from __future__ import annotations

import re


ARABIC_CHAR_PATTERN = re.compile(r"[\u0600-\u06ff]")
ARABIC_DIACRITICS_PATTERN = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
TATWEEL = "\u0640"


ARABIC_STOPWORDS = {
    "أبرز",
    "أو",
    "إذ",
    "إذا",
    "إلى",
    "أن",
    "إن",
    "انه",
    "انها",
    "اي",
    "التي",
    "الذي",
    "اللذين",
    "الذين",
    "بعد",
    "بعض",
    "بين",
    "تلك",
    "ثم",
    "ذلك",
    "على",
    "عن",
    "عند",
    "غير",
    "في",
    "قبل",
    "قد",
    "كان",
    "كانت",
    "كما",
    "كل",
    "لا",
    "لم",
    "لن",
    "ما",
    "ماذا",
    "مع",
    "من",
    "منذ",
    "هذه",
    "هذا",
    "هذان",
    "هذين",
    "هو",
    "هي",
    "و",
}


def contains_arabic(text: str) -> bool:
    """Return whether text contains Arabic characters."""

    return bool(ARABIC_CHAR_PATTERN.search(text))


def normalize_arabic_text(text: str) -> str:
    """Normalize Arabic orthography for search while preserving word identity."""

    normalized = ARABIC_DIACRITICS_PATTERN.sub("", text)
    normalized = normalized.replace(TATWEEL, "")
    normalized = re.sub("[إأٱآا]", "ا", normalized)
    normalized = normalized.replace("ى", "ي")
    normalized = normalized.replace("ؤ", "و")
    normalized = normalized.replace("ئ", "ي")
    normalized = normalized.replace("ة", "ه")
    normalized = normalized.replace("گ", "ك")
    return normalized


def normalize_arabic_token(token: str) -> str:
    """Apply light Arabic stemming suitable for lexical retrieval."""

    token = normalize_arabic_text(token.casefold())
    token = _strip_attached_conjunction(token)
    token = _strip_definite_article(token)
    token = _strip_common_suffix(token)
    return token


def normalize_arabic_stopword(stopword: str) -> str:
    """Normalize a stopword with the same search path as tokens."""

    return normalize_arabic_token(stopword)


def _strip_attached_conjunction(token: str) -> str:
    if len(token) > 4 and token[0] in {"و", "ف", "ب", "ل", "ك"}:
        return token[1:]
    return token


def _strip_definite_article(token: str) -> str:
    if len(token) > 4 and token.startswith("ال"):
        return token[2:]
    return token


def _strip_common_suffix(token: str) -> str:
    for suffix in ("هما", "كما", "نا", "ها", "هم", "هن", "كم", "كن", "ين", "ون", "ات"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            return token[: -len(suffix)]
    return token

