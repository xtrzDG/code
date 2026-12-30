"""A guest's return time is an endpoint, including when they state it first."""

import json
from datetime import date

import pytest

from app.schemas.constants.assistants import AssistantToolName
from app.schemas.dto.bookings import CreateBookingCommand
from app.schemas.dto.conversations import AssistantReply
from tests.brain.brain_world import build_world
from tests.brain.business_setups import BusinessSetup
from tests.brain.scripted_turns import call_tool, say, scripted

RENTALS = (
    ("en", "An economy car until 19:00, on Friday at 09:00 for 2 people"),
    ("ru", "Машина до 19:00, в пятницу в 09:00, нас 2"),
    ("es", "Un coche hasta las 19:00, el viernes a las 09:00 para 2 personas"),
    ("fr", "Une voiture jusqu’à 19:00, vendredi à 09:00 pour 2 personnes"),
    ("it", "Una macchina fino alle 19:00, venerdì alle 09:00 per 2 persone"),
    ("ka", "ავტომობილი 19:00-მდე, პარასკევს 09:00-ზე, 2 ადამიანი"),
)


def book(
    text: str,
    locale: str = "en",
    *,
    start: str = "09:00",
    duration: int | None = 600,
    booking_date: str = "2026-10-02",
    party: int = 2,
    taken: bool = False,
) -> tuple[list[object], AssistantReply]:
    arguments = {
        "name": "Ann",
        "time": start,
        "date": booking_date,
        "party_size": party,
        "duration_minutes": duration,
    }
    world = build_world(
        scripted(
            say("OK?"),
            call_tool(AssistantToolName.CREATE_BOOKING, json.dumps(arguments)),
            say("Done."),
        ),
        BusinessSetup(languages=(locale,)),
    )
    world.bookings.is_slot_taken = taken
    world.send(text)
    reply = world.send({"ru": "Да", "ka": "დიახ"}.get(locale, "OK"))
    return world.bookings.commands, reply


@pytest.mark.parametrize(("locale", "words"), RENTALS)
def test_return_time_survives_confirmation_and_reaches_the_booking(
    locale: str, words: str
) -> None:
    commands, reply = book(words, locale)
    assert len(commands) == 1
    assert isinstance(commands[0], CreateBookingCommand)
    assert commands[0].guest_end_time == "19:00"
    assert not reply.tool_calls[0].is_error


@pytest.mark.parametrize(("locale", "words"), RENTALS)
def test_return_time_requires_the_requested_day_and_party(
    locale: str, words: str
) -> None:
    for change in ("day", "party"):
        commands, reply = book(
            words,
            locale,
            booking_date="2026-10-03" if change == "day" else "2026-10-02",
            party=3 if change == "party" else 2,
        )
        assert not commands
        assert reply.tool_calls[0].is_error


@pytest.mark.parametrize(
    ("words", "start", "duration"),
    [
        ("Friday from 09:00 to 19:00", "09:00", 590),
        ("Until 19:00, at 09:00", "10:00", 540),
        ("Friday until 19:00, at 09:00", "09:00", None),
        ("Friday 09:00 or 19:00", "09:00", 600),
        ("Friday at 09:00 until 19:00 or 20:00", "09:00", 600),
        ("Friday until 19:00", "09:00", 600),
        ("Friday from 09:00 until 19:00 the following day", "09:00", 600),
        ("Friday from 09:00 until 19:00 overnight", "09:00", 600),
        ("Friday at 09:00, maybe until 19:00", "09:00", 600),
        ("From Friday at 09:00 until Saturday at 19:00", "09:00", 600),
        ("Friday at 09:00 until 19:00", "09:00", 2040),
        ("Please move from 09:00 to 19:00", "09:00", 600),
        ("Friday at 09:00 until 25:00", "09:00", 600),
        ("Friday at 09:00 until 7", "09:00", 600),
    ],
)
def test_missing_conflicting_or_ambiguous_endpoint_never_creates_a_booking(
    words: str, start: str, duration: int | None
) -> None:
    commands, reply = book(words, start=start, duration=duration)
    assert not commands
    assert reply.tool_calls[0].is_error
    assert reply.text is not None and "?" in reply.text


@pytest.mark.parametrize(
    "words", ["Friday from 9 AM to 7 PM", "Friday 09:00–19:00", "Friday 09:00 to 19:00"]
)
def test_explicit_forward_interval_is_the_same_reservation(words: str) -> None:
    commands, _ = book(words)
    assert len(commands) == 1
    assert isinstance(commands[0], CreateBookingCommand)
    assert commands[0].guest_end_time == "19:00"


def test_refused_placement_asks_the_guest_to_clarify_the_interval() -> None:
    _, reply = book("Friday from 9 AM to 7 PM", taken=True)
    assert reply.tool_calls[0].is_error
    assert reply.text is not None and "?" in reply.text and "Done." not in reply.text


def test_farewell_does_not_introduce_an_end_time() -> None:
    commands, _ = book("В пятницу в 09:00. До свидания!", "ru")
    assert len(commands) == 1
    assert isinstance(commands[0], CreateBookingCommand)
    assert commands[0].guest_end_time is None


def test_interval_duration_uses_the_actual_elapsed_time_across_a_clock_change() -> None:
    from app.schemas.typings.bookings.constrained_integers import BookingDurationMinutes
    from app.schemas.typings.bookings.constrained_strings import LocalTimeOfDay
    from app.schemas.typings.localization.constrained_strings import TimezoneName
    from app.utilities.bookings.guest_clock_interval import proposed_end

    assert (
        proposed_end(
            date(2026, 3, 8),
            LocalTimeOfDay("01:30"),
            BookingDurationMinutes(60),
            TimezoneName("America/New_York"),
        )
        == "03:30"
    )
    assert (
        proposed_end(
            date(2026, 3, 8),
            LocalTimeOfDay("02:30"),
            BookingDurationMinutes(60),
            TimezoneName("America/New_York"),
        )
        is None
    )
