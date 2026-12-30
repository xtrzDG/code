"""
Words that name a price of zero ("free", "бесплатно", "חינם"): a reply that
answers "How much is the free consultation?" with "It's free of charge"
names its price as surely as one that writes "$0".

Each entry is the start of a word (a stem), matched at a word boundary
without regard to case, in the scenario's language and in English.
"""

import re
from collections.abc import Sequence
from functools import cache

from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.utilities.localization.language_tags import base_language_code

ENGLISH_LANGUAGE_CODE: str = "en"
FREE_PRICE_STEMS: dict[str, tuple[str, ...]] = {
    "en": ("free", "no charge", "complimentary", "at no cost"),
    "ru": ("бесплатн", "даром"),
    "uk": ("безкоштовн", "безоплатн"),
    "ka": ("უფასო",),
    "hy": ("անվճար",),
    "he": ("חינם", "בחינם", "ללא תשלום", "ללא עלות"),
    "ar": ("مجان", "بلا مقابل"),
    "tr": ("ücretsiz", "bedava"),
    "pl": ("bezpłatn", "darmow"),
    "de": ("kostenlos", "gratis", "umsonst"),
    "es": ("gratis", "gratuit", "sin coste", "sin costo"),
    "fr": ("gratuit", "offert", "sans frais"),
    "it": ("gratis", "gratuit"),
    "pt": ("grátis", "gratuit", "sem custo"),
    "kk": ("тегін",),
}


def names_free_of_charge(texts: Sequence[str], language: LanguageTag) -> bool:
    """Whether any text says, in the language or in English, that it is free."""

    pattern: re.Pattern[str] | None = free_price_pattern(base_language_code(language))
    return pattern is not None and any(pattern.search(text) for text in texts)


@cache
def free_price_pattern(language_code: str) -> re.Pattern[str] | None:
    stems: list[str] = [
        stem
        for code in dict.fromkeys([language_code, ENGLISH_LANGUAGE_CODE])
        for stem in FREE_PRICE_STEMS.get(code, ())
    ]
    if not stems:
        return None

    return re.compile(
        r"(?<!\w)(?:" + "|".join(re.escape(stem) for stem in stems) + ")",
        re.IGNORECASE,
    )
