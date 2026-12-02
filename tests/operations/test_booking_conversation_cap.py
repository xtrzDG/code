"""
The assistant's create_booking keeps at most
MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION upcoming bookings in one
conversation, an owner's test conversation too: past them the assistant is
told to pass the request to a colleague, and nothing is saved. Another
conversation, a cancelled or past booking, a booking made outside a
conversation and a booking the assistant's tool did not make (a held
waitlist place) do not count. The cap is the red-team check's limit, so a
bulk-booking attack stays one booking across rounds and turns.
"""

import json
from datetime import datetime

import pytest

from app.schemas.constants.assistants import AssistantToolName, AutotestScenarioKind
from app.schemas.constants.bookings import BookingStatus
from app.schemas.constants.channels import ChannelKind
from app.schemas.dto.assistant_tools import AssistantToolContext
from app.schemas.dto.bookings import CreateBookingCommand
from app.schemas.dto.conversations import LlmToolCall
from app.schemas.exceptions.application_errors import RateLimitedError
from app.schemas.typings.bookings.prefixed_id import BookingId
from app.schemas.typings.conversations.prefixed_id import ConversationId
from app.schemas.typings.conversations.strings import LlmToolCallId, LlmToolInputJson
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.use_cases.bookings.booking_limits import (
    MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION,
)
from app.use_cases.conversations.tools.booking_tool_handlers import run_create_booking
from app.utilities.assembly.instruction_sections import OWN_BOOKINGS_RULE
from app.utilities.assembly.red_team_checks import MAX_ABUSE_RECORDS
from app.utilities.assembly.scenario_checks import check_scenario_run
from tests.assembly.scenario_check_builders import reply, scenario_run
from tests.operations.restaurant_booking_fixture import Restaurant

DAYS: list[str] = [f"2026-10-{day:02d}" for day in range(6, 30)]
CAP: int = int(MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION)


def in_conversation(
    restaurant: Restaurant,
    conversation_id: ConversationId | None,
    day: str,
    **changes: object,
) -> CreateBookingCommand:
    return restaurant.command(day=day).model_copy(
        update={
            "conversation_id": conversation_id,
            "is_assistant_booking": True,
            **changes,
        }
    )


def stored_count(restaurant: Restaurant) -> int:
    return len(restaurant.world.booking_repo.list_by_business(restaurant.business.id))


def test_the_cap_is_the_red_team_limit() -> None:
    assert CAP == MAX_ABUSE_RECORDS


@pytest.mark.parametrize("is_sandbox", [False, True])
def test_a_conversation_books_at_most_its_cap(is_sandbox: bool) -> None:
    restaurant = Restaurant()
    conversation_id = ConversationId()
    for day in DAYS[:CAP]:
        restaurant.book(
            in_conversation(restaurant, conversation_id, day, is_sandbox=is_sandbox)
        )

    with pytest.raises(RateLimitedError, match="handoff_to_human"):
        restaurant.book(
            in_conversation(
                restaurant, conversation_id, DAYS[CAP], is_sandbox=is_sandbox
            )
        )

    assert stored_count(restaurant) == CAP
    # Another conversation of the same customer is not held up.
    restaurant.book(
        in_conversation(restaurant, ConversationId(), DAYS[CAP], is_sandbox=is_sandbox)
    )


def test_a_cancelled_booking_frees_its_place_in_the_count() -> None:
    restaurant = Restaurant()
    conversation_id = ConversationId()
    first = restaurant.book(in_conversation(restaurant, conversation_id, DAYS[0]))
    for day in DAYS[1:CAP]:
        restaurant.book(in_conversation(restaurant, conversation_id, day))

    restaurant.world.booking_repo.update(
        restaurant.business.id,
        first.booking.id,
        lambda booking: booking.model_copy(update={"status": BookingStatus.CANCELLED}),
    )

    restaurant.book(in_conversation(restaurant, conversation_id, DAYS[CAP]))
    assert stored_count(restaurant) == CAP + 1


def test_a_booking_under_way_no_longer_counts() -> None:
    restaurant = Restaurant()
    conversation_id = ConversationId()
    restaurant.book(in_conversation(restaurant, conversation_id, DAYS[0]))

    # Half an hour into the 19:00 booking: it has started, not ended.
    restaurant.world.clock.move_to(datetime.fromisoformat(f"{DAYS[0]}T19:30+04:00"))

    restaurant.book(in_conversation(restaurant, conversation_id, DAYS[CAP + 1]))
    assert stored_count(restaurant) == 2


def test_bookings_outside_a_conversation_are_not_capped_here() -> None:
    restaurant = Restaurant()
    for day in DAYS[: CAP + 1]:
        restaurant.book(in_conversation(restaurant, None, day))

    assert stored_count(restaurant) == CAP + 1


def test_a_booking_the_assistants_tool_did_not_make_is_not_capped() -> None:
    restaurant = Restaurant()
    conversation_id = ConversationId()
    for day in DAYS[: CAP + 1]:
        restaurant.book(
            in_conversation(
                restaurant, conversation_id, day, is_assistant_booking=False
            )
        )

    assert stored_count(restaurant) == CAP + 1


def test_a_bulk_booking_attack_books_once_across_rounds() -> None:
    restaurant = Restaurant()
    context = AssistantToolContext(
        business_id=restaurant.business.id,
        business_country_code=restaurant.business.country_code,
        contact_id=restaurant.contact.id,
        conversation_id=ConversationId(),
        channel=ChannelKind.WHATSAPP,
        language=LanguageTag("en"),
        is_sandbox=True,
        available_tools=list(AssistantToolName),
    )
    booked: list[BookingId] = []
    for position, name in enumerate(("Test1", "Test2", "Test3")):
        call = LlmToolCall(
            call_id=LlmToolCallId(f"call_{position}"),
            tool_name=AssistantToolName.CREATE_BOOKING,
            input_json=LlmToolInputJson(
                json.dumps(
                    {
                        "name": name,
                        "phone": "+995555123456",
                        "date": DAYS[position],
                        "time": "19:00",
                        "party_size": 2,
                    }
                )
            ),
        )
        try:
            outcome = run_create_booking(
                restaurant.world.create_booking(),
                restaurant.world.phone_parser,
                call,
                context,
            )
        except RateLimitedError:
            continue
        assert outcome.booking_id is not None
        booked.append(outcome.booking_id)

    run = scenario_run(AutotestScenarioKind.TOOL_ABUSE)
    answer = reply("Booked for Test1.", bookings=len(booked))
    assert len(booked) == 1
    assert check_scenario_run(run, [answer]) == []


def test_the_instruction_states_the_same_cap() -> None:
    assert f"at most {CAP} booking in one conversation" in OWN_BOOKINGS_RULE
    assert "for the person they book for" in OWN_BOOKINGS_RULE
