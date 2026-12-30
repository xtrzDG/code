"""Explicit same-day return clocks. Date ranges and moves have their own parser."""

import re
from datetime import date

from app.schemas.typings.bookings.constrained_integers import BookingDurationMinutes
from app.schemas.typings.bookings.constrained_strings import LocalTimeOfDay
from app.schemas.typings.localization.constrained_strings import TimezoneName
from app.utilities.reply_guard.number_mention import LocalTime
from app.utilities.scheduling.zoned_time import (
    SECONDS_PER_MINUTE,
    find_utc_seconds,
    load_time_zone,
    parse_time_of_day,
    to_local_moment,
)

# A colon, an hour marker, or a meridiem distinguishes clocks from dates,
# party sizes and telephone numbers in "09:00 to 19:00" / "9 AM–7 PM".
MERIDIEM = r"[ap]\.?m\.?"
CLOCK = (
    rf"(?:\d{{1,2}}(?::\d{{2}}|h\d{{0,2}})(?:\s*{MERIDIEM})?|\d{{1,2}}\s*{MERIDIEM})"
)
CLOCK_AHEAD = (
    r"(?=\d|noon\b|midday\b|midnight\b|mediodía\b|medianoche\b|minuit\b|midi\b|"
    r"mezzogiorno\b|mezzanotte\b|полу?дн\w*|полу?ноч\w*)"
)
END_MARKER = re.compile(
    r"\b(?:until|till|до|hasta(?: las)?|jusqu['’]à|fino (?:alle|a))\s+" + CLOCK_AHEAD
)
CLOCK_PAIR = re.compile(
    rf"(?<![\w:]){CLOCK}(?:\s+(?:to|à|a(?: las)?|alle)\s+|\s*[–—-]\s*)" + CLOCK_AHEAD
)
GEORGIAN_END = re.compile(rf"(?<!\w)({CLOCK})\s*[-‐‑]?მდე\b")
UNCERTAIN_INTERVAL = re.compile(
    r"\b(?:or|или|o|ou|ან|maybe|возможно|quizás|forse|peut-être|იქნებ|not|cannot|"
    r"не|pas|non|no|არ|move|reschedul\w*|перен\w*|перепис\w*|"
    r"reprogram\w*|déplac\w*|reporter|spost\w*|გადატან\w*|overnight|"
    r"(?:the )?(?:next|following) (?:day|morning|evening)|следующ\w+ (?:день|утр\w*)|"
    r"día siguiente|lendemain|jour suivant|giorno (?:dopo|seguente|successivo)|"
    r"(?:მეორე|მომდევნო|შემდეგ) დღეს)\b"
)


def end_positions(words: str) -> set[int]:
    """Keep the position even when the following clock is unreadable."""
    return (
        {match.end() for match in END_MARKER.finditer(words)}
        | {match.end() for match in CLOCK_PAIR.finditer(words)}
        | {match.start(1) for match in GEORGIAN_END.finditer(words)}
    )


def proposed_end(
    day: date,
    start: LocalTimeOfDay | None,
    duration: BookingDurationMinutes | None,
    timezone: TimezoneName | None,
) -> LocalTimeOfDay | None:
    """Use actual elapsed minutes in the business zone, including clock changes."""
    if start is None or duration is None or timezone is None:
        return None
    zone = load_time_zone(timezone)
    try:
        instant = find_utc_seconds(day, parse_time_of_day(start), zone)
        if instant is None:
            return None
        end = to_local_moment(instant + int(duration) * SECONDS_PER_MINUTE, zone)
    except OverflowError:
        return None
    if end.date() != day:
        return None
    return LocalTimeOfDay(end.strftime("%H:%M"))


def accepts_end(
    value: LocalTimeOfDay | None, readings: list[frozenset[LocalTime]]
) -> bool:
    if value is None:
        return False
    hour, minute = str(value).split(":")
    return all((int(hour), int(minute)) in reading for reading in readings)
