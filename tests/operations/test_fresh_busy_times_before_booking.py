"""
A customer's booking is checked against busy times read fresh: before the
check under the lock, the calendars of the resources it may take are read
again (2 s in all), so a time taken outside the platform minutes ago is
refused as taken, and the assistant offers another time. Staff moves in the
cabinet do not wait for a read.
"""

import pytest
from typed_time_provider import Microseconds

from app.schemas.constants.bookings import BookingRefusalCode
from app.schemas.constants.calendar_sync import BusyTimeSource
from app.schemas.domain.calendar_sync import BusyBlock, CalendarBusyTimesDocument
from app.schemas.domain.resources import ResourceDocument
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.calendar_sync.constrained_integers import (
    BusyEndsAtUnixSeconds,
    BusyStartsAtUnixSeconds,
)
from app.utilities.calendar_sync.calendar_sync_keys import busy_times_id_of
from tests.operations.booked_restaurant import BookedRestaurant
from tests.operations.builders import seconds
from tests.operations.operations_world import OperationsWorld
from tests.operations.restaurant_booking_fixture import Restaurant

DAY: int = 24 * 60 * 60


def taken_in_google(
    world: OperationsWorld, resource: ResourceDocument, starts: str, ends: str
) -> None:
    """The table's Google calendar now has an event then (just read)."""

    now: Microseconds = world.clock.now_microseconds()
    world.busy_times_repo.store_if_newer(
        CalendarBusyTimesDocument(
            id=busy_times_id_of(resource.id, BusyTimeSource.GOOGLE),
            business_id=resource.business_id,
            resource_id=resource.id,
            source=BusyTimeSource.GOOGLE,
            blocks=[
                BusyBlock(
                    starts_at=BusyStartsAtUnixSeconds(seconds(starts)),
                    ends_at=BusyEndsAtUnixSeconds(seconds(ends)),
                )
            ],
            covers_until=BusyEndsAtUnixSeconds(seconds(ends) + 60 * DAY),
            fetched_at=now,
            created_at=now,
            updated_at=now,
        )
    )


def test_a_booking_reads_its_candidates_calendars_first() -> None:
    restaurant = Restaurant()

    result = restaurant.book(restaurant.command(party_size=6))

    refreshes = restaurant.world.busy_time_sync.booking_refreshes
    assert result.booking.resource_name == "Table 8"
    assert len(refreshes) == 1
    business_id, resource_ids, budget = refreshes[0]
    assert business_id == restaurant.business.id
    # Only the table that seats six could take the booking.
    assert resource_ids is not None
    assert [str(resource_id) for resource_id in resource_ids] == [
        str(result.booking.resource_id)
    ]
    assert budget == 2.0


def test_a_time_taken_outside_minutes_ago_is_refused_as_taken() -> None:
    restaurant = Restaurant()
    world = restaurant.world
    tables = world.resource_repo.list_by_business(restaurant.business.id)

    def every_table_taken() -> None:
        for table in tables:
            taken_in_google(
                world, table, "2026-10-06T18:30:00+04:00", "2026-10-06T22:00:00+04:00"
            )

    world.busy_time_sync.on_booking_refresh = every_table_taken
    with pytest.raises(ConflictError) as refused:
        restaurant.book(restaurant.command())

    assert str(refused.value.reasons[0].code) == BookingRefusalCode.TAKEN.value
    assert world.bookings_of(restaurant.business.id) == []


def test_a_fresh_read_that_finds_nothing_new_keeps_the_booking() -> None:
    restaurant = Restaurant()
    restaurant.world.busy_time_sync.on_booking_refresh = lambda: None

    result = restaurant.book(restaurant.command())

    assert result.booking.resource_name == "Table 4"
    assert len(restaurant.world.bookings_of(restaurant.business.id)) == 1


def test_a_customer_move_reads_the_calendars_again_and_is_refused() -> None:
    restaurant = BookedRestaurant()
    world = restaurant.world
    resources = world.resource_repo.list_by_business(restaurant.business.id)

    def evening_taken() -> None:
        for resource in resources:
            taken_in_google(
                world,
                resource,
                "2026-10-07T19:00:00+04:00",
                "2026-10-07T23:00:00+04:00",
            )

    world.busy_time_sync.on_booking_refresh = evening_taken
    with pytest.raises(ConflictError):
        restaurant.reschedule(
            "2026-10-07",
            "20:00",
            contact_id=restaurant.customer.id,
            old_date="2026-10-06",
        )

    assert world.busy_time_sync.booking_refreshes == [
        (restaurant.business.id, None, 2.0)
    ]
    assert int(restaurant.stored(restaurant.dinner).starts_at) == seconds(
        "2026-10-06T19:00:00+04:00"
    )


def test_a_staff_move_in_the_cabinet_does_not_wait_for_a_read() -> None:
    restaurant = BookedRestaurant()

    restaurant.reschedule("2026-10-07", "20:00", booking_id=restaurant.dinner.id)

    assert restaurant.world.busy_time_sync.booking_refreshes == []
