"""
Through the real application: a time booked on the platform that an
imported calendar takes later is told to the business's staff contacts by
the five-minute sync, once; reading the calendar again every five minutes
does not tell it again. A calendar that took nothing booked tells nothing.
"""

from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.outbound_messages import OutboundMessageDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.utilities.deliveries.delivery_keys import staff_recipient_key
from tests.calendar_sync.calendar_shop import (
    FEED_URL,
    CalendarShop,
    calendar_ics,
    open_calendar_shop,
)
from tests.calendar_sync.test_calendar_sync_job import run_job

# 14:00-15:00 in Tbilisi on the shop's day.
PARTY: str = "UID:p\r\nDTSTART:20261006T100000Z\r\nDTEND:20261006T110000Z"
# 16:00-17:00 there: nothing is booked then.
LATER: str = "UID:l\r\nDTSTART:20261006T120000Z\r\nDTEND:20261006T130000Z"
SYNC_PERIOD_SECONDS: int = 300


def with_a_manager_on_telegram(shop: CalendarShop) -> None:
    saved = shop.client.patch(
        shop.base,
        json={
            "manager_contacts": [
                {
                    "name": "Giorgi",
                    "channel": "telegram",
                    "address": "70001",
                    "language": "en",
                }
            ]
        },
        headers=shop.headers,
    )
    assert saved.status_code == 200, saved.text


def staff_messages(shop: CalendarShop) -> list[OutboundMessageDocument]:
    container = shop.workshop.container
    business_id = BusinessId(shop.business_id)
    with container.utilities.storage_scope().scoped_to_business(business_id):
        business: BusinessDocument | None = container.repositories.business_repo().get(
            business_id
        )
        assert business is not None
        return container.repositories.outbound_message_repo().list_for_recipient(
            business_id, staff_recipient_key(business.manager_contacts[0])
        )


def conflict_texts(shop: CalendarShop) -> list[str]:
    return [
        str(message.text)
        for message in staff_messages(shop)
        if "clashes with another calendar" in str(message.text)
    ]


def test_a_booked_time_taken_in_an_imported_calendar_is_told_once() -> None:
    with open_calendar_shop() as shop:
        with_a_manager_on_telegram(shop)
        shop.edges.feeds.serve(FEED_URL, calendar_ics())
        assert shop.import_feed().status_code == 201
        booked = shop.book("14:00")
        assert booked.status_code == 201, booked.text
        before = conflict_texts(shop)
        shop.edges.feeds.serve(FEED_URL, calendar_ics(PARTY))
        shop.workshop.clock.advance(SYNC_PERIOD_SECONDS)
        run_job(shop)
        told = conflict_texts(shop)
        shop.workshop.clock.advance(SYNC_PERIOD_SECONDS)
        run_job(shop)
        again = conflict_texts(shop)

    assert before == []
    assert len(told) == 1
    assert "Nino" in told[0] and "14:00" in told[0]
    assert "www.airbnb.com (imported calendar)" in told[0]
    assert again == told


def test_a_calendar_that_took_nothing_booked_tells_nothing() -> None:
    with open_calendar_shop() as shop:
        with_a_manager_on_telegram(shop)
        shop.edges.feeds.serve(FEED_URL, calendar_ics())
        assert shop.import_feed().status_code == 201
        assert shop.book("14:00").status_code == 201
        shop.edges.feeds.serve(FEED_URL, calendar_ics(LATER))
        shop.workshop.clock.advance(SYNC_PERIOD_SECONDS)
        run_job(shop)
        told = conflict_texts(shop)

    assert told == []
