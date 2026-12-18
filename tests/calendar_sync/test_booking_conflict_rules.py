"""
Which bookings a calendar outside took: any overlap counts, touching does
not; a busy time that is only the platform's own bookings coming back (a
resource that exports its iCal feed or follows a booking system) is no
conflict, while one reaching beyond them is; a booking system's busy times
leave the platform's bookings out themselves and are taken as they are.
"""

from typed_time_provider import Microseconds

from app.schemas.constants.bookings import BookingStatus
from app.schemas.constants.calendar_sync import BookingSystemKind, BusyTimeSource
from app.schemas.constants.channels import ChannelKind
from app.schemas.domain.bookings import BookingDocument
from app.schemas.domain.calendar_sync import (
    BookingSystemLink,
    BusyBlock,
    CalendarBusyTimesDocument,
    ResourceCalendarLinkDocument,
)
from app.schemas.typings.bookings.constrained_integers import (
    BookingEndsAtUnixSeconds,
    BookingStartsAtUnixSeconds,
    PartySize,
)
from app.schemas.typings.bookings.prefixed_id import ResourceId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.calendar_sync.constrained_integers import (
    BusyEndsAtUnixSeconds,
    BusyStartsAtUnixSeconds,
)
from app.schemas.typings.calendar_sync.constrained_strings import (
    BookingSystemResourceId,
    IcalExportTokenHash,
)
from app.schemas.typings.channels.strings import EncryptedChannelSecret
from app.schemas.typings.contacts.prefixed_id import ContactId
from app.utilities.calendar_sync.booking_conflicts import booking_conflicts
from app.utilities.calendar_sync.calendar_sync_keys import (
    busy_times_id_of,
    resource_calendar_link_id_of,
)

BUSINESS: BusinessId = BusinessId("business_00000000-0000-4000-8000-000000000001")
RESOURCE: ResourceId = ResourceId("resource_00000000-0000-4000-8000-000000000001")
NOW: Microseconds = Microseconds(1)
HOUR: int = 3600
# Two bookings back to back: 10:00-11:00 and 11:00-12:00 (in hours).
FIRST: tuple[int, int] = (10 * HOUR, 11 * HOUR)
SECOND: tuple[int, int] = (11 * HOUR, 12 * HOUR)


def booking(times: tuple[int, int]) -> BookingDocument:
    return BookingDocument(
        business_id=BUSINESS,
        resource_id=RESOURCE,
        contact_id=ContactId(),
        starts_at=BookingStartsAtUnixSeconds(times[0]),
        ends_at=BookingEndsAtUnixSeconds(times[1]),
        party_size=PartySize(2),
        status=BookingStatus.CONFIRMED,
        source_channel=ChannelKind.WHATSAPP,
        created_at=NOW,
        updated_at=NOW,
    )


def busy(source: BusyTimeSource, *blocks: tuple[int, int]) -> CalendarBusyTimesDocument:
    return CalendarBusyTimesDocument(
        id=busy_times_id_of(RESOURCE, source, None),
        business_id=BUSINESS,
        resource_id=RESOURCE,
        source=source,
        blocks=[
            BusyBlock(
                starts_at=BusyStartsAtUnixSeconds(start),
                ends_at=BusyEndsAtUnixSeconds(end),
            )
            for start, end in blocks
        ],
        covers_until=BusyEndsAtUnixSeconds(100 * HOUR),
        fetched_at=NOW,
        created_at=NOW,
        updated_at=NOW,
    )


def link(
    *, exports: bool = False, booking_system: bool = False
) -> ResourceCalendarLinkDocument:
    return ResourceCalendarLinkDocument(
        id=resource_calendar_link_id_of(RESOURCE),
        business_id=BUSINESS,
        resource_id=RESOURCE,
        ical_export_token_hash=(IcalExportTokenHash("a" * 64) if exports else None),
        booking_system=(
            BookingSystemLink(
                kind=BookingSystemKind.CAL_COM,
                external_resource_id=BookingSystemResourceId("42"),
                encrypted_api_key=EncryptedChannelSecret("sealed"),
                added_at=NOW,
            )
            if booking_system
            else None
        ),
        created_at=NOW,
        updated_at=NOW,
    )


def clashing(
    settings: ResourceCalendarLinkDocument, document: CalendarBusyTimesDocument
) -> list[tuple[int, int]]:
    bookings = [booking(FIRST), booking(SECOND)]
    return [
        (int(found.starts_at), int(found.ends_at))
        for found, _ in booking_conflicts(bookings, settings, [document])
    ]


def test_an_overlap_clashes_and_touching_does_not() -> None:
    walk_in = busy(BusyTimeSource.GOOGLE, (10 * HOUR + 1800, 10 * HOUR + 2700))
    before = busy(BusyTimeSource.GOOGLE, (9 * HOUR, 10 * HOUR))

    assert clashing(link(), walk_in) == [FIRST]
    assert clashing(link(), before) == []


def test_without_a_way_back_even_the_same_time_is_someone_elses() -> None:
    same_time = busy(BusyTimeSource.ICAL, FIRST)

    assert clashing(link(), same_time) == [FIRST]


def test_the_own_bookings_echoed_by_an_import_of_the_export_are_no_conflict() -> None:
    # A rental calendar copies both exported bookings back, merged into one.
    echoed = busy(BusyTimeSource.ICAL, (FIRST[0], SECOND[1]))
    beyond = busy(BusyTimeSource.ICAL, (11 * HOUR + 1800, 13 * HOUR))

    assert clashing(link(exports=True), echoed) == []
    assert clashing(link(exports=True), beyond) == [SECOND]


def test_a_booking_systems_own_marker_needs_no_echo_rule() -> None:
    same_time = busy(BusyTimeSource.BOOKING_SYSTEM, FIRST)
    google_echo = busy(BusyTimeSource.GOOGLE, FIRST)

    assert clashing(link(booking_system=True), same_time) == [FIRST]
    assert clashing(link(booking_system=True), google_echo) == []
