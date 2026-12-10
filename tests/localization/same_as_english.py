"""
The allowlist of the backend placeholder guard (test_placeholder_texts.py):
texts that may stay byte-identical to English in the Spanish, Russian and
French catalogs. Those started as copies of the English texts; the guard
fails on every text still the same as English unless it is listed here.

Keep it minimal. A text without letters ("{business} · {reason}", "≈
{money}") needs no entry. Brand and product names, the same in every
language, are listed by value; a word that only happens to be the same in
one language (Spanish "No", French "Budget") is listed by its catalog key
under that language once a translator has checked it.
"""

PLACEHOLDER_LANGUAGES: tuple[str, ...] = ("es", "ru", "fr")

# English values every placeholder language keeps as they are.
SAME_BY_VALUE: frozenset[str] = frozenset(
    {
        "WhatsApp",
        "Instagram",
        "Messenger",
        "Telegram",
        "Viber",
        "Plus",
        "Cloudbeds",
        "Mews",
        "HotelRunner",
        "EU-US Data Privacy Framework",
        # Calendar products, named as their makers name them.
        "Google Calendar",
        "Cal.com",
    }
)

# Catalog keys a translator checked and kept in English, per language.
SAME_BY_KEY: dict[str, frozenset[str]] = {
    "es": frozenset(
        {
            # Plan names stay as they are (glossary row 52).
            "plans.chat.name",
            # Unit symbols are international.
            "notifications.value_digest.hours",
            "notifications.value_digest.minutes",
            # Spanish words spelled as in English.
            "niches.common.choices.no",
            "niches.restaurant.questions.banquets.choices.no",
            "niches.hotel.questions.property_type.choices.hotel",
            "niches.restaurant.questions.dietary_options.choices.halal",
            "niches.restaurant.questions.dietary_options.choices.kosher",
        }
    ),
    # Plan names stay as they are (glossary: «тариф Chat»).
    "ru": frozenset({"plans.chat.name"}),
    "fr": frozenset(
        {
            # Plan names stay as they are (glossary row 52).
            "plans.chat.name",
            # French word spelled as in English: «table».
            "niches.restaurant.resource_noun",
        }
    ),
}
