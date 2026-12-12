"""Staff must not confirm an existing hold against a subsequently linked calendar."""

import pytest

from app.schemas.constants.bookings import BookingStatus
from app.schemas.constants.calendar_sync import BusyTimeSource
from app.schemas.constants.deposits import DepositStatus
from app.schemas.domain.calendar_sync import BusyBlock, CalendarBusyTimesDocument
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.calendar_sync.constrained_integers import (
    BusyEndsAtUnixSeconds,
    BusyStartsAtUnixSeconds,
)
from app.utilities.calendar_sync.calendar_sync_keys import busy_times_id_of
from tests.deposits.deposit_world import DepositWorld
from tests.deposits.test_deposit_settlement import staff_set


@pytest.mark.parametrize("manual_payment", [False, True], ids=["status", "paid"])
@pytest.mark.parametrize("reason", ["calendar_unverified", "taken"])
def test_old_hold_is_not_confirmed_outside_the_checked_calendar(
    manual_payment: bool, reason: str
) -> None:
    world = DepositWorld()
    world.take_deposits()
    guest = world.guest("Nino", "ru")
    chat = world.telegram_conversation(guest)
    booking = world.big_table_booking(guest, chat)
    receipt = world.ask_deposit(guest, chat)
    assert receipt.issued is not None
    request = world.request(receipt.issued.request_id)
    held = world.booking(booking.id)
    assert held.status in {BookingStatus.PENDING, BookingStatus.PENDING_DEPOSIT}

    # The hold predates this calendar. A busy interval overlaps only its final second.
    end = int(held.ends_at)
    world.busy_times_repo.store_if_newer(
        CalendarBusyTimesDocument(
            id=busy_times_id_of(held.resource_id, BusyTimeSource.GOOGLE),
            business_id=held.business_id,
            resource_id=held.resource_id,
            source=BusyTimeSource.GOOGLE,
            blocks=(
                [
                    BusyBlock(
                        starts_at=BusyStartsAtUnixSeconds(end - 1),
                        ends_at=BusyEndsAtUnixSeconds(end + 1),
                    )
                ]
                if reason == "taken"
                else []
            ),
            covers_until=BusyEndsAtUnixSeconds(
                end + 2 if reason == "taken" else end - 1
            ),
            fetched_at=world.now(),
            created_at=world.now(),
            updated_at=world.now(),
        )
    )
    with pytest.raises(ConflictError) as problem:
        if manual_payment:
            world.mark_paid(request.id)
        else:
            staff_set(world, held, BookingStatus.CONFIRMED)
    assert problem.value.reasons[0].code == reason
    assert world.booking(held.id) == held
    assert world.request(request.id) == request
    assert request.status is DepositStatus.AWAITING
