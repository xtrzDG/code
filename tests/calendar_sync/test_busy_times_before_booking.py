"""
Before a customer's booking is confirmed the resource's calendars are read
again, unless read within the last minute: a time taken outside meanwhile
then blocks. Only the resources asked about are read, within 2 s. A source
that does not answer keeps its cached busy times and the log says so; the
booking is never stopped by an outage.
"""

import logging

import pytest

from app.schemas.typings.bookings.prefixed_id import ResourceId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.calendar_sync.booleans import AreBusyTimesReadAgain
from app.schemas.typings.calendar_sync.constrained_floats import BusyTimeFetchSeconds
from tests.calendar_sync.broken_calendar_links import BrokenCalendarLinks
from tests.calendar_sync.calendar_shop import (
    FEED_URL,
    OPEN_ALL_WEEK,
    OTHER_FEED_URL,
    CalendarShop,
    calendar_ics,
    open_calendar_shop,
)

# 14:00-15:00 in Tbilisi on the shop's day.
PARTY: str = "UID:p\r\nDTSTART:20261006T100000Z\r\nDTEND:20261006T110000Z"
BUDGET: BusyTimeFetchSeconds = BusyTimeFetchSeconds(2.0)


def read_before_booking(
    shop: CalendarShop, resource_ids: list[str] | None = None
) -> AreBusyTimesReadAgain:
    business_id = BusinessId(shop.business_id)
    scope = shop.workshop.container.utilities.storage_scope()
    facilitator = shop.workshop.container.facilitators.busy_time_sync()
    with scope.scoped_to_business(business_id):
        return facilitator.refresh_for_booking(
            business_id,
            None
            if resource_ids is None
            else [ResourceId(resource_id) for resource_id in resource_ids],
            BUDGET,
        )


def test_a_calendar_read_over_a_minute_ago_is_read_again() -> None:
    with open_calendar_shop() as shop:
        shop.edges.feeds.serve(FEED_URL, calendar_ics())
        shop.import_feed()
        shop.edges.feeds.serve(FEED_URL, calendar_ics(PARTY))
        just_read = read_before_booking(shop, [shop.resource_id])
        free_before = shop.free_times()
        shop.workshop.clock.advance(61)
        read_again = read_before_booking(shop, [shop.resource_id])
        free_after = shop.free_times()
        limit = shop.edges.feeds.time_limits[-1]

    assert just_read is False
    assert "14:00" in free_before
    assert read_again is True
    assert "14:00" not in free_after
    assert 0 < limit <= 2.0


def test_only_the_resources_asked_about_are_read() -> None:
    with open_calendar_shop() as shop:
        terrace = shop.post(
            f"{shop.base}/resources",
            {"name": "Terrace", "capacity": 4, "schedule": OPEN_ALL_WEEK},
        ).json()["id"]
        shop.edges.feeds.serve(FEED_URL, calendar_ics())
        shop.edges.feeds.serve(OTHER_FEED_URL, calendar_ics())
        shop.import_feed()
        shop.post(
            f"{shop.base}/resources/{terrace}/calendar/ical-imports",
            {"url": OTHER_FEED_URL},
        )
        shop.workshop.clock.advance(61)
        reads_before = len(shop.edges.feeds.fetched)
        read_before_booking(shop, [str(terrace)])
        read = shop.edges.feeds.fetched[reads_before:]

    assert read == [OTHER_FEED_URL]


def test_calendars_left_when_the_budget_is_spent_are_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with open_calendar_shop() as shop:
        terrace = shop.post(
            f"{shop.base}/resources",
            {"name": "Terrace", "capacity": 4, "schedule": OPEN_ALL_WEEK},
        ).json()["id"]
        shop.edges.feeds.serve(FEED_URL, calendar_ics())
        shop.edges.feeds.serve(OTHER_FEED_URL, calendar_ics())
        shop.import_feed()
        shop.post(
            f"{shop.base}/resources/{terrace}/calendar/ical-imports",
            {"url": OTHER_FEED_URL},
        )
        shop.workshop.clock.advance(61)
        # The first read takes the whole 2 s a booking may wait.
        shop.edges.feeds.on_fetch = lambda _: shop.workshop.clock.advance(2)
        reads_before = len(shop.edges.feeds.fetched)
        with caplog.at_level(logging.WARNING):
            read_before_booking(shop)
        reads = len(shop.edges.feeds.fetched) - reads_before

    assert reads == 1
    assert any(
        "No time left to read the calendars of" in record.getMessage()
        for record in caplog.records
    )


def test_a_calendar_that_does_not_answer_keeps_its_busy_times_and_is_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with open_calendar_shop() as shop:
        shop.edges.feeds.serve(FEED_URL, calendar_ics(PARTY))
        shop.import_feed()
        shop.edges.feeds.slow.add(FEED_URL)
        shop.workshop.clock.advance(61)
        with caplog.at_level(logging.WARNING):
            read_again = read_before_booking(shop)
        free = shop.free_times()

    assert read_again is True
    assert "14:00" not in free
    assert any(
        "not read before a booking (ical: timeout)" in record.getMessage()
        for record in caplog.records
    )


def test_a_failing_read_before_a_booking_falls_back_to_the_cache(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    with open_calendar_shop() as shop:
        facilitator = shop.workshop.container.facilitators.busy_time_sync()
        monkeypatch.setattr(facilitator, "_link_repo", BrokenCalendarLinks())
        with caplog.at_level(logging.ERROR):
            read_again = read_before_booking(shop)

    assert read_again is False
    assert any(
        "not read again before a booking" in record.getMessage()
        for record in caplog.records
    )
