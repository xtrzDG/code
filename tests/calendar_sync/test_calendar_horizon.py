"""Unchecked parts of a calendar cannot be promised to a customer or staff."""

from contextlib import AbstractContextManager

import pytest

from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from tests.bookings.hotel_fixture import GuestHouse
from tests.calendar_sync.calendar_shop import FEED_URL, open_calendar_shop
from tests.calendar_sync.fake_google_calendars import TEAM_CALENDAR
from tests.calendar_sync.test_booking_system_routes import LINK
from tests.operations.restaurant_booking_fixture import Restaurant
from tests.operations.test_fresh_busy_times_before_booking import taken_in_google


def test_customer_cannot_book_beyond_all_candidates_google_reads() -> None:
    restaurant = Restaurant()
    world = restaurant.world
    for table in world.resource_repo.list_by_business(restaurant.business.id):
        taken_in_google(
            world, table, "2026-10-05T11:00:00+04:00", "2026-10-05T12:00:00+04:00"
        )

    with pytest.raises(ConflictError) as refusal:
        restaurant.book(restaurant.command(day="2026-12-14"))

    assert str(refusal.value.reasons[0].code) == "calendar_unverified"
    assert world.bookings_of(restaurant.business.id) == []


def test_far_booking_can_use_another_resource_with_no_external_calendar() -> None:
    restaurant = Restaurant()
    taken_in_google(
        restaurant.world,
        restaurant.table_for_four,
        "2026-10-05T11:00:00+04:00",
        "2026-10-05T12:00:00+04:00",
    )
    booked = restaurant.book(restaurant.command(day="2026-12-14"))
    assert booked.booking.resource_name == "Table 8"


def test_outside_event_beyond_the_window_is_not_offered_or_booked() -> None:
    with open_calendar_shop() as shop:
        shop.connect_google()
        shop.google.busy[TEAM_CALENDAR] = []
        linked = shop.put(f"{shop.calendar}/google", {"calendar_id": TEAM_CALENDAR})
        assert linked.json()["google"]["status"]["block_count"] == 0
        # The event is outside the timeMax of our only read, even if it was
        # added just after the read. Google has never promised this time is free.
        assert str(shop.google.free_busy_queries[-1]["timeMax"]).startswith(
            "2026-12-04"
        )
        shop.google.busy[TEAM_CALENDAR] = [
            ("2026-12-14T10:00:00Z", "2026-12-14T11:00:00Z")
        ]
        assert shop.free_times("2026-12-03")
        assert not shop.free_times("2026-12-14")
        refused = shop.book("14:00", "2026-12-14")
        assert refused.status_code == 409
        assert refused.json()["reasons"][0]["code"] == "calendar_unverified"
        assert shop.delete(f"{shop.calendar}/google").status_code == 204
        assert shop.book("14:00", "2026-12-14").status_code == 201


def test_the_shortest_linked_window_wins_even_when_a_read_failed() -> None:
    with open_calendar_shop() as shop:
        assert shop.put(f"{shop.calendar}/booking-system", LINK).status_code == 200
        assert shop.free_times("2026-12-14")
        assert not shop.free_times("2027-05-06")
        shop.connect_google()
        shop.google.free_busy_status = 403
        linked = shop.put(f"{shop.calendar}/google", {"calendar_id": TEAM_CALENDAR})
        assert linked.json()["google"]["status"]["problem"] == "needs_reconnect"
        assert shop.book("14:00", "2026-12-14").status_code == 409


def test_a_failed_first_feed_never_confirms_a_provisional_slot() -> None:
    with open_calendar_shop() as shop:
        shop.edges.feeds.slow.add(FEED_URL)
        assert shop.import_feed().status_code == 201
        assert "14:00" in shop.free_times()
        assert shop.book("14:00").status_code == 409
        assert shop.book("14:00", "2026-12-14").status_code == 409


def test_booking_may_end_at_the_boundary_but_not_cross_it() -> None:
    with open_calendar_shop() as shop:
        shop.workshop.clock.advance(3600)
        shop.connect_google()
        shop.google.busy[TEAM_CALENDAR] = []
        assert (
            shop.put(
                f"{shop.calendar}/google", {"calendar_id": TEAM_CALENDAR}
            ).status_code
            == 200
        )
        assert shop.free_times("2026-12-04") == ["12:00"]
        assert shop.book("12:30", "2026-12-04").status_code == 409
        assert shop.book("12:00", "2026-12-04").status_code == 201


def test_a_stay_and_a_move_must_cover_the_last_night_too() -> None:
    house = GuestHouse()
    for room in house.world.resource_repo.list_by_business(house.business.id):
        taken_in_google(
            house.world, room, "2026-10-05T11:00:00+04:00", "2026-10-05T12:00:00+04:00"
        )
    assert house.query("2026-12-03", 1).slots
    assert not house.query("2026-12-03", 2).slots
    with pytest.raises(ConflictError):
        house.book("2026-12-03", 2)
    original = house.book("2026-11-17", 2).booking
    [before] = house.world.bookings_of(house.business.id)
    with pytest.raises(ConflictError):
        house.world.reschedule_booking().run(
            house.reschedule_command(original.id, "2026-12-03")
        )
    [stored] = house.world.bookings_of(house.business.id)
    assert (stored.starts_at, stored.ends_at) == (before.starts_at, before.ends_at)


def test_a_new_source_attached_while_waiting_for_the_booking_lock(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    restaurant = Restaurant()
    world = restaurant.world
    lock = world.lock_registry.lock_for

    def after_link(business_id: BusinessId) -> AbstractContextManager[object]:
        # The owner just finished linking the calendar in another request.
        for table in world.resource_repo.list_by_business(business_id):
            taken_in_google(
                world, table, "2026-10-05T11:00:00+04:00", "2026-10-05T12:00:00+04:00"
            )
        return lock(business_id)

    monkeypatch.setattr(world.lock_registry, "lock_for", after_link)
    with pytest.raises(ConflictError) as refusal:
        restaurant.book(restaurant.command(day="2026-12-14"))
    assert str(refusal.value.reasons[0].code) == "calendar_unverified"
    assert not world.bookings_of(restaurant.business.id)
