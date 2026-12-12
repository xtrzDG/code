"""The guest sees what the calendar saved, never an invented alternative."""

import pytest

from app.schemas.constants.assistants import AssistantToolName
from tests.brain.brain_world import build_world
from tests.brain.business_setups import BusinessSetup
from tests.brain.scripted_turns import call_tool, say, scripted

CREATE = '{"name":"Ann","date":"2026-10-02","time":"19:30","party_size":2}'


@pytest.mark.parametrize(
    "request_text",
    [
        "A table for two on Monday at 7:30 PM",
        "A table for two on Friday at 1 pm",
        "A table for 3 on Friday at 19:30",
        "A table for two on October 9, 2026 at 19:30",
    ],
)
def test_a_mismatch_asks_again_without_writing(request_text: str) -> None:
    world = build_world(
        scripted(
            call_tool(AssistantToolName.CREATE_BOOKING, CREATE),
            say("All set!"),
        )
    )
    reply = world.send(request_text)
    assert world.bookings.commands == []
    assert reply.tool_calls[0].is_error
    assert reply.text is not None and "?" in reply.text
    assert "All set!" not in reply.text


def test_receipt_uses_the_persisted_local_values_even_when_the_model_says_little() -> (
    None
):
    world = build_world(
        scripted(
            call_tool(AssistantToolName.CREATE_BOOKING, CREATE),
            say("All set!"),
        )
    )
    reply = world.send("A table for two on Friday at 7:30 pm")
    assert len(world.bookings.commands) == 1
    assert reply.text is not None
    assert "Fri" in reply.text and "Oct 2" in reply.text
    assert "7:30 PM" in reply.text and "Guests: 2" in reply.text


def test_short_confirmation_does_not_erase_a_previous_constraint() -> None:
    world = build_world(
        scripted(
            say("May I book it?"),
            call_tool(AssistantToolName.CREATE_BOOKING, CREATE),
            say("All set!"),
        )
    )
    world.send("A table for two on Monday at 7:30 pm")
    reply = world.send("Yes")
    assert not world.bookings.commands
    assert reply.text is not None and "?" in reply.text


def test_correction_replaces_only_the_latest_explicit_detail() -> None:
    world = build_world(
        scripted(
            say("May I book it?"),
            call_tool(AssistantToolName.CREATE_BOOKING, CREATE),
            say("All set!"),
        )
    )
    world.send("A table for two on Monday at 7:30 pm")
    reply = world.send("Actually Friday instead")
    assert len(world.bookings.commands) == 1
    assert reply.text is not None and "Guests: 2" in reply.text


def test_requested_checkout_is_checked_before_the_write() -> None:
    world = build_world(
        scripted(
            call_tool(
                AssistantToolName.CREATE_BOOKING,
                '{"name":"Ann","date":"2026-10-02","nights":1,"party_size":2}',
            ),
            say("All set!"),
        )
    )
    reply = world.send("Room from Oct 2 to Oct 4 for two guests")
    assert not world.bookings.commands
    assert reply.text is not None and "?" in reply.text


def test_a_guard_handoff_does_not_hide_a_persisted_reservation() -> None:
    world = build_world(
        scripted(
            call_tool(AssistantToolName.CREATE_BOOKING, CREATE),
            say("Call +1 222 555 0198"),
            say("Call +1 222 555 0198"),
        )
    )
    reply = world.send("Book for two")
    assert len(world.bookings.commands) == 1
    assert reply.text is not None and "Guests: 2" in reply.text
    assert "0198" not in reply.text


def test_saved_time_discrepancy_needs_an_explicit_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app.schemas.dto.bookings import BookingResult, CreateBookingCommand
    from app.schemas.typings.bookings.constrained_strings import LocalTimeOfDay

    world = build_world(
        scripted(call_tool(AssistantToolName.CREATE_BOOKING, CREATE), say("All set!"))
    )
    create = world.bookings.create

    def shifted(command: CreateBookingCommand) -> BookingResult:
        return create(command.model_copy(update={"time": LocalTimeOfDay("21:30")}))

    monkeypatch.setattr(world.bookings, "create", shifted)
    reply = world.send("A table for two on Friday at 7:30 pm")
    assert len(world.bookings.commands) == 1
    assert reply.text is not None and "9:30 PM" in reply.text and "?" in reply.text
    assert "Confirmed" not in reply.text


@pytest.mark.parametrize(
    ("locale", "words"),
    [
        ("en", "Fri 2 Oct 7:30 PM for two"),
        ("ru", "На двоих в пятницу 2 октября в 19:30"),
        ("es", "Mesa para dos el viernes 2 de octubre a las 19:30"),
        ("fr", "Pour deux vendredi 2 octobre à 19:30"),
        ("it", "Per due venerdì 2 ottobre alle 19:30"),
    ],
)
def test_explicit_calendar_fields_in_all_languages(locale: str, words: str) -> None:
    from app.schemas.typings.localization.constrained_strings import LanguageTag
    from app.utilities.bookings.guest_request import read_guest_request

    constraints = read_guest_request(words, LanguageTag(locale))
    assert constraints.matches_day("2026-10-02")
    assert not constraints.matches_day("2026-10-09")
    assert not constraints.matches_clock("19:00")
    assert constraints.matches_clock("19:30")
    assert constraints.matches_party(2)
    assert not constraints.matches_party(1)


def test_move_checks_destination_and_not_old_date() -> None:
    from app.schemas.typings.localization.constrained_strings import LanguageTag
    from app.utilities.bookings.guest_request import range_endpoints

    ends = range_endpoints(
        "Move from Mon 14 Dec 1 PM to Tue 15 Dec 3 PM", LanguageTag("en"), None
    )
    assert ends is not None
    assert ends[0].matches_day("2026-12-14")
    assert not ends[0].matches_day("2026-12-21")
    assert ends[1].matches_day("2026-12-15")
    assert ends[1].matches_clock("15:00")
    assert not ends[1].matches_clock("13:00")


@pytest.mark.parametrize(
    ("locale", "phrase"),
    [
        ("en", "A table for two the day after tomorrow at 7 pm"),
        ("ru", "Столик послезавтра в 19:00 на двоих"),
        ("es", "Una mesa para dos pasado mañana a las 19:00"),
        ("fr", "Après-demain à 19:00 pour deux"),
        ("it", "Dopodomani alle 19:00 per due"),
    ],
)
def test_compound_relative_date_does_not_mean_tomorrow(
    locale: str, phrase: str
) -> None:
    from datetime import date

    from app.schemas.typings.localization.constrained_strings import LanguageTag
    from app.utilities.bookings.guest_request import read_guest_request

    request = read_guest_request(phrase, LanguageTag(locale), date(2026, 12, 31))
    assert request.matches_day("2027-01-02")
    assert not request.matches_day("2027-01-01")
    assert not request.matches_day("2027-01-03")


@pytest.mark.parametrize(
    ("phrase", "wanted", "other"),
    [
        ("next Friday", "2026-12-18", "2027-01-08"),
        ("next Friday", "2026-12-18", "2026-12-11"),
        ("on Monday", "2026-12-14", "2026-12-21"),
        ("Friday January 8, 2027", "2027-01-08", "2026-12-18"),
        ("Saturday next week", "2026-12-19", "2026-12-12"),
    ],
)
def test_bound_weekday_to_the_requested_week(
    phrase: str, wanted: str, other: str
) -> None:
    from datetime import date

    from app.schemas.typings.localization.constrained_strings import LanguageTag
    from app.utilities.bookings.guest_request import read_guest_request

    request = read_guest_request(phrase, LanguageTag("en"), date(2026, 12, 11))
    assert request.matches_day(wanted)
    assert not request.matches_day(other)


@pytest.mark.parametrize(
    ("locale", "noon", "midnight"),
    [
        ("en", "tomorrow at noon", "tonight at midnight"),
        ("es", "mañana al mediodía", "a medianoche"),
        ("fr", "demain à midi", "à minuit"),
        ("it", "domani a mezzogiorno", "a mezzanotte"),
        ("ru", "завтра в полдень", "в полночь"),
    ],
)
def test_named_times_are_not_an_open_choice(
    locale: str, noon: str, midnight: str
) -> None:
    from app.schemas.typings.localization.constrained_strings import LanguageTag
    from app.utilities.bookings.guest_request import read_guest_request

    for phrase, expected in ((noon, "12:00"), (midnight, "00:00")):
        request = read_guest_request(phrase, LanguageTag(locale))
        assert request.matches_clock(expected)
        assert not request.matches_clock("15:00")
        assert not request.matches_clock(None)


def test_apres_midi_is_not_noon() -> None:
    from app.schemas.typings.localization.constrained_strings import LanguageTag
    from app.utilities.bookings.guest_request import read_guest_request

    for words in ("demain après-midi", "demain après midi"):
        assert not read_guest_request(words, LanguageTag("fr")).times


@pytest.mark.parametrize(("country", "clock"), [("US", "4:00 PM"), ("GB", "16:00")])
def test_guest_receipt_uses_the_business_region_for_a_bare_language(
    country: str, clock: str
) -> None:
    world = build_world(
        scripted(
            call_tool(
                AssistantToolName.CREATE_BOOKING,
                '{"name":"Ann","date":"2026-10-02","time":"16:00","party_size":2}',
            ),
            say("All set!"),
        ),
        BusinessSetup(country_code=country),
    )

    reply = world.send("A table for two on Friday at 4 pm")

    assert len(world.bookings.commands) == 1
    assert reply.text is not None and clock in reply.text


def test_receipt_status_and_questions_cover_every_guest_count_language() -> None:
    from app.utilities.bookings.booking_confirmation_texts import GUESTS_LINE
    from app.utilities.bookings.guest_receipt import (
        ASK_AGAIN,
        CONFIRMED,
        DEPOSIT,
        REQUESTED,
        VERIFY,
    )

    for message in (ASK_AGAIN, CONFIRMED, DEPOSIT, REQUESTED, VERIFY):
        assert set(GUESTS_LINE.values) <= set(message.values)
