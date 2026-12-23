"""
A sentence about free times that check_availability backs ("Monday has
free consultation times."): when it names the weekday or the date of a day
the conversation's availability check returned free times for, it needs no
verifier model. The times it names are still checked by the number guard.

Only English weekday names are read here; a sentence in another language
goes to the verifier, which sees every evidence date with its weekday.
"""

import json
import re
from collections.abc import Iterable
from datetime import date
from typing import cast

from app.schemas.constants.assistants import AssistantToolName
from app.schemas.domain.conversations import ToolCallRecord
from app.utilities.conversations.turn_context import WEEKDAY_NAMES

# Words of a sentence about free times, not about a free service or
# "free parking on Monday".
TIME_WORDS: frozenset[str] = frozenset(
    {
        "time",
        "times",
        "slot",
        "slots",
        "available",
        "availability",
        "open",
        "opening",
        "openings",
    }
)


def free_time_dates(calls: Iterable[ToolCallRecord]) -> set[date]:
    """The days successful availability checks returned free times for."""

    days: set[date] = set()
    for call in calls:
        if call.is_error or call.tool_name is not AssistantToolName.CHECK_AVAILABILITY:
            continue

        for day in slot_dates(str(call.result_json)):
            try:
                days.add(date.fromisoformat(day))
            except ValueError:
                continue

    return days


def slot_dates(result_json: str) -> list[str]:
    """The "date" of every slot of an availability result, as written."""

    try:
        payload: object = json.loads(result_json)
    except ValueError:
        return []

    if not isinstance(payload, dict):
        return []

    slots: object = cast(dict[str, object], payload).get("slots")
    if not isinstance(slots, list):
        return []

    return [
        str(cast(dict[str, object], slot).get("date"))
        for slot in cast(list[object], slots)
        if isinstance(slot, dict)
    ]


def names_a_free_day(sentence: str, days: set[date]) -> bool:
    """
    Whether the sentence speaks of times or availability (`TIME_WORDS`) and
    names one of the days by weekday or ISO date.
    """

    words: set[str] = {word.casefold() for word in re.findall(r"[A-Za-z]+", sentence)}
    if not days or not words & TIME_WORDS:
        return False

    return any(
        WEEKDAY_NAMES[day.weekday()].casefold() in words or day.isoformat() in sentence
        for day in days
    )
