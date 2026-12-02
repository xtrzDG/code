"""
One conversation holds at most MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION
upcoming bookings, an owner's test conversation too: past them the
assistant is told to pass the request to a colleague, and nothing is
saved. Another conversation, a cancelled booking and a booking made
outside a conversation do not count.
"""

import pytest

from app.schemas.constants.bookings import BookingStatus
from app.schemas.dto.bookings import CreateBookingCommand
from app.schemas.exceptions.application_errors import RateLimitedError
from app.schemas.typings.conversations.prefixed_id import ConversationId
from app.use_cases.bookings.booking_limits import (
    MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION,
)
from app.utilities.assembly.instruction_sections import OWN_BOOKINGS_RULE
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
        update={"conversation_id": conversation_id, **changes}
    )


def stored_count(restaurant: Restaurant) -> int:
    return len(restaurant.world.booking_repo.list_by_business(restaurant.business.id))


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


def test_bookings_outside_a_conversation_are_not_capped_here() -> None:
    restaurant = Restaurant()
    for day in DAYS[: CAP + 1]:
        restaurant.book(in_conversation(restaurant, None, day))

    assert stored_count(restaurant) == CAP + 1


def test_the_instruction_states_the_same_cap() -> None:
    assert f"At most {CAP} bookings in one conversation" in OWN_BOOKINGS_RULE
