from __future__ import annotations

import re
import unicodedata

from pkm_trade.models.enums import CardCondition

CONDITION_MAP = {
    "NM": CardCondition.NM,
    "NEAR MINT": CardCondition.NM,
    "MINT": CardCondition.NM,
    "SP": CardCondition.SP,
    "LP": CardCondition.SP,
    "LIGHTLY PLAYED": CardCondition.SP,
    "SLIGHTLY PLAYED": CardCondition.SP,
    "MP": CardCondition.MP,
    "HP": CardCondition.HP,
    "D": CardCondition.D,
    "DMG": CardCondition.D,
    "DAMAGED": CardCondition.D,
}

LANG_MAP = {
    "portugues": "Português",
    "português": "Português",
    "pt": "Português",
    "ingles": "Inglês",
    "inglês": "Inglês",
    "en": "Inglês",
    "japones": "Japonês",
    "japonês": "Japonês",
    "jp": "Japonês",
    "espanhol": "Espanhol",
    "alemao": "Alemão",
    "alemão": "Alemão",
    "frances": "Francês",
    "francês": "Francês",
    "italiano": "Italiano",
}

NOISE_KEYWORDS = {"bundle", "lote", "deck", "proxy", "sleeve", "booster", "acessorio", "acessório"}


def _strip_accents(value: str) -> str:
    nfkd = unicodedata.normalize("NFKD", value)
    return "".join(char for char in nfkd if not unicodedata.combining(char))


def canonical_text(value: str) -> str:
    normalized = _strip_accents(value.lower()).strip()
    return re.sub(r"\s+", " ", normalized)


def normalize_condition(raw: str | None) -> CardCondition | None:
    if not raw:
        return None
    normalized = canonical_text(raw).upper()
    return CONDITION_MAP.get(normalized)


def normalize_language(raw: str | None) -> str | None:
    if not raw:
        return None
    return LANG_MAP.get(canonical_text(raw))


def looks_incompatible(title: str) -> bool:
    text = canonical_text(title)
    return any(keyword in text for keyword in NOISE_KEYWORDS)
