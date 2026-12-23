"""Compare explicit guest constraints with a proposed local slot, before writing.

Only a number in a guest-count phrase denotes people. Never infer a time
from an unqualified hour, a price, a telephone number or a party size.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, timedelta
from itertools import islice
from typing import cast

from babel.dates import get_day_names

from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.utilities.bookings.guest_clock_interval import (
    UNCERTAIN_INTERVAL,
    end_positions,
)
from app.utilities.reply_guard.guard_lexicon import build_guard_lexicon
from app.utilities.reply_guard.number_mention import LocalTime, PartialDate
from app.utilities.reply_guard.number_mentions import extract_number_mentions
from app.utilities.scheduling.localized_formatting import find_locale

PARTY_PREFIX = re.compile(r"\b(?:for|party of|para|pour|per|на|для|нас)\s+$")
PEOPLE = re.compile(
    r"^\s+(?:guests?|people|persons?|personas?|personnes?|persone|ospiti|гост[ьяе]\w*|человек\w*|ადამიან\w*)\b"
)
OTHER_UNITS = re.compile(
    r"^\s+(?:days?|nights?|hours?|minutes?|weeks?|rooms?|tables?|pm|am|"
    r"ноч\w*|дн\w*|час\w*|день|минут\w*|nuits?|notti|notte|noches?)\b"
)
EXTRA_COUNTS = {
    "двоих": 2,
    "троих": 3,
    "четверых": 4,
    "пятерых": 5,
    "шестерых": 6,
    "uno": 1,
    "due": 2,
    "tre": 3,
    "quattro": 4,
    "cinque": 5,
    "sei": 6,
    "sette": 7,
    "otto": 8,
    "nove": 9,
    "dieci": 10,
}
EXTRA_PARTY = re.compile(r"\b(?:на|для|per)\s+(" + "|".join(EXTRA_COUNTS) + r")\b")
# Splitting is applied only to date ranges in a stay or an explicit move.
RANGE = re.compile(r"\s+(?:to|until|through|till|au|al|a|по|на|до|[–—-])\s+")
AFTER_TOMORROW = re.compile(
    r"\b(?:day\s+after\s+tomorrow|pasado\s+mañana|après[-\s]demain|"
    r"dopodomani|dopo\s+domani|послезавтра)\b"
)
NEXT_WEEK = re.compile(
    r"\b(?:next week|следующей неделе|semana (?:que viene|próxima)|"
    r"próxima semana|semaine prochaine|settimana prossima|prossima settimana)\b"
)
NEXT = re.compile(
    r"\b(?:next|следующ\w+|ближайш\w+|prochain\w*|prossim[oa]|próxim[oa])\b"
)
TOMORROW = re.compile(r"\b(?:tomorrow|demain|domani|завтра|(?<!la )mañana)\b")
NOON = re.compile(
    r"\b(?:noon|midday|mediodía|mezzogiorno|полдень|(?<!après-)(?<!après )midi)\b"
)
MIDNIGHT = re.compile(r"\b(?:midnight|medianoche|minuit|mezzanotte|полночь)\b")
TODAY = re.compile(r"\b(?:today|tonight|aujourd.hui|oggi|сегодня|hoy)\b")


@dataclass(frozen=True)
class GuestRequest:
    """Technical result of reading explicit constraints from the latest message."""

    weekdays: set[int]
    dates: list[frozenset[PartialDate]]
    times: list[frozenset[LocalTime]]
    parties: set[int]
    end_times: list[frozenset[LocalTime]] = field(
        default_factory=list[frozenset[LocalTime]]
    )

    def with_previous(self, older: GuestRequest) -> GuestRequest:
        """Keep only the newest explicit value of each field."""

        has_day = self.dates or self.weekdays
        return GuestRequest(
            self.weekdays if has_day else older.weekdays,
            self.dates if has_day else older.dates,
            self.times or older.times,
            self.parties or older.parties,
            self.end_times or older.end_times,
        )

    def matches_day(self, value: str) -> bool:
        day = date.fromisoformat(value)
        return (not self.weekdays or self.weekdays == {day.weekday()}) and all(
            (day.year, day.month, day.day) in dates
            or (None, day.month, day.day) in dates
            for dates in self.dates
        )

    def matches_clock(self, value: str | None) -> bool:
        if not self.times:
            return True
        if value is None:
            return False
        hour, minute = value.split(":")
        return all((int(hour), int(minute)) in times for times in self.times)

    def matches_party(self, count: int) -> bool:
        return not self.parties or self.parties == {count}


def read_guest_request(
    text: str,
    language: LanguageTag,
    today: date | None = None,
    *,
    slot_interval: bool = False,
) -> GuestRequest:
    """Read CLDR dates and clocks using the same lexicon as reply validation."""

    words = text.casefold()
    # In US English the generic CLDR month reader expects full names.
    if str(language).startswith("en"):
        words = expand_months(words)
    tokens = set(re.findall(r"\w+", words))
    locale = find_locale(language)
    weekdays = {
        day
        for width in ("wide", "abbreviated")
        for day, name in cast(
            Mapping[int, str], get_day_names(width=width, locale=locale)
        ).items()
        if len(name.rstrip(".")) >= 3
        and (
            name.casefold().rstrip(".") in tokens
            or (
                str(language).startswith("ka")
                and name.removesuffix("ი") + "ს" in tokens
            )
        )
    }
    for day, accusative in ((2, "среду"), (4, "пятницу"), (5, "субботу")):
        if accusative in tokens:
            weekdays.add(day)
    dates: list[frozenset[PartialDate]] = []
    if today is not None:
        # Mask the whole phrase before looking for its shorter suffix.
        relative, compound_dates = AFTER_TOMORROW.subn(" ", words)
        if compound_dates:
            dates.append(single_date(today + timedelta(days=2)))
        for pattern, day_value in (
            (TODAY, today),
            (TOMORROW, today + timedelta(days=1)),
        ):
            if pattern.search(relative):
                dates.append(single_date(day_value))
    times: list[frozenset[LocalTime]] = []
    ends: set[int] = end_positions(words) if slot_interval else set()
    end_times: list[frozenset[LocalTime]] = []

    def add_clock(position: int, reading: frozenset[LocalTime]) -> None:
        if position in ends:
            ends.remove(position)
            end_times.append(reading)
        else:
            times.append(reading)

    for pattern, clock in ((NOON, (12, 0)), (MIDNIGHT, (0, 0))):
        for match in pattern.finditer(words):
            add_clock(match.start(), frozenset({clock}))
    parties = {EXTRA_COUNTS[item] for item in EXTRA_PARTY.findall(words)}
    lexicon = build_guard_lexicon([language], [])
    for mention in extract_number_mentions(
        words, lexicon, reads_plain_number_words=True
    ):
        if mention.times:
            add_clock(mention.start, mention.times)
        if mention.dates:
            dates.append(mention.dates)
        if not mention.is_plain_number or len(mention.amounts) != 1:
            continue
        before = words[: mention.start]
        after = words[mention.end :]
        if PEOPLE.match(after) or (
            PARTY_PREFIX.search(before) and not OTHER_UNITS.match(after)
        ):
            count = next(iter(mention.amounts))
            if 0 < count <= 999 and count == int(count):
                parties.add(int(count))
    # An explicit calendar date takes precedence over the nearest occurrence.
    # "Friday" alone is not permission for a Friday weeks later.
    if today and len(weekdays) == 1 and not dates:
        offset = next(iter(weekdays)) - today.weekday()
        if (
            NEXT_WEEK.search(words)
            or offset < 0
            or (offset == 0 and NEXT.search(words))
        ):
            offset += 7
        dates.append(single_date(today + timedelta(days=offset)))
    if ends or (end_times and UNCERTAIN_INTERVAL.search(words)):
        # An unresolved endpoint or alternative cannot authorize a write.
        end_times.append(frozenset())
    return GuestRequest(weekdays, dates, times, parties, end_times)


def single_date(day: date) -> frozenset[PartialDate]:
    return frozenset({(day.year, day.month, day.day)})


def expand_months(words: str) -> str:
    """Read either order of 'Mon 14 Dec' or 'Dec 14', never 'mar' alone."""
    months = (
        "january",
        "february",
        "march",
        "april",
        "may",
        "june",
        "july",
        "august",
        "september",
        "october",
        "november",
        "december",
    )
    for month in months:
        words = re.sub(r"\b" + month[:3] + r"\b\.?", month, words)
    # In "14 Dec 1 PM" the general reader treats 1 as the month's own
    # day and loses 14. Separate the clock from the date before lexing.
    return re.sub(
        r"\b(\d{1,2}\s+(?:" + "|".join(months) + r"))\s+(?=\d{1,2}(?:\s*[ap]\.?m|:))",
        r"\1 at ",
        words,
    )


def range_endpoints(
    words: str, language: LanguageTag, today: date | None
) -> tuple[GuestRequest, GuestRequest] | None:
    """Recognize both endpoints, without treating a clock or party as a date."""
    for split in islice(RANGE.finditer(words.lower()), 8):
        start = read_guest_request(words[: split.start()], language, today)
        end = read_guest_request(words[split.end() :], language, today)
        if ((start.dates or start.weekdays) and (end.dates or end.weekdays)) or (
            start.times and end.times
        ):
            return start, end
    return None
