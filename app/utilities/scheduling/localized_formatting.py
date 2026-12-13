"""Locale-aware rendering of dates and values inside localized texts.

Dates are written with CLDR patterns (Babel) in the same language as the
chosen text template, so a sentence never mixes languages. Values inserted
into right-to-left text (Hebrew, Arabic) are wrapped in Unicode directional
isolates so names, phone numbers and times keep their own direction.
"""

from datetime import date, time

from babel import Locale, UnknownLocaleError, localedata
from babel.dates import format_date, format_time

from app.schemas.dto.localization import LocalizedText
from app.schemas.typings.bookings.constrained_strings import LocalTimeOfDay
from app.schemas.typings.localization.constrained_strings import (
    CountryCode,
    LanguageTag,
)
from app.utilities.localization.language_tags import split_language_tag

ENGLISH: LanguageTag = LanguageTag("en")
FIRST_STRONG_ISOLATE: str = "\u2068"
POP_DIRECTIONAL_ISOLATE: str = "\u2069"
RIGHT_TO_LEFT: str = "right-to-left"


def choose_template_language(
    template: LocalizedText,
    requested_language: LanguageTag,
) -> LanguageTag:
    """
    Language of the template value that will be used: the requested tag,
    else its base language, else English (always present in templates).
    """

    if requested_language in template.values:
        return requested_language

    base_language = LanguageTag(str(requested_language).split("-")[0])
    if base_language in template.values:
        return base_language

    return ENGLISH


def find_locale(language: LanguageTag) -> Locale:
    """CLDR locale of a language tag, English when CLDR does not know it."""

    try:
        return Locale.parse(str(language), sep="-")
    except UnknownLocaleError, ValueError:
        return Locale.parse(str(ENGLISH))


def format_booking_time(
    value: LocalTimeOfDay,
    language: LanguageTag,
    business_country: CountryCode | None,
    *,
    fallback_locale: Locale | None = None,
) -> str:
    """Local civil clock. Prefer the guest's region, then the business's region.

    Where CLDR lacks this pair, retain the caller's language-only clock or HH:MM.
    """

    region = split_language_tag(language).region
    locale = fallback_locale
    if region is not None or business_country is not None:
        tag = str(language) if region is not None else f"{language}-{business_country}"
        identifier = tag.replace("-", "_")
        if localedata.exists(identifier):
            locale = Locale.parse(identifier, resolve_likely_subtags=False)

    if locale is None:
        return str(value)

    return format_time(time.fromisoformat(str(value)), "short", locale=locale).replace(
        "\u202f", " "
    )


def is_right_to_left(language: LanguageTag) -> bool:
    return find_locale(language).character_order == RIGHT_TO_LEFT


def format_full_date(value: date, language: LanguageTag) -> str:
    """Date with weekday, e.g. "Monday, October 5, 2026" / "5 Ekim 2026 Pazartesi"."""

    return format_date(value, "full", locale=find_locale(language))


def isolate(value: str, language: LanguageTag) -> str:
    """Wrap a value for safe embedding into text of the given language."""

    if not is_right_to_left(language):
        return value

    return f"{FIRST_STRONG_ISOLATE}{value}{POP_DIRECTIONAL_ISOLATE}"
