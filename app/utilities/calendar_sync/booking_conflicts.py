"""
Which bookings a calendar outside the platform made busy after they were
booked, and which busy times are only the platform's own bookings coming
back.

A booking system leaves out the bookings the platform wrote there (their
marker), and the Google calendar bookings are mirrored into takes them out
when it is read, so what they report is someone else's. A Google calendar
or an iCal feed of a resource whose bookings leave the platform in another
form (its iCal export, which Airbnb or Booking.com copy into their own
calendars, or its booking system, which may write them to a calendar) can
carry those bookings back: a busy time there that lies entirely within the
resource's own bookings is taken as them, not as someone else's booking.
"""

from collections.abc import Sequence

from app.schemas.constants.calendar_sync import BusyTimeSource
from app.schemas.domain.bookings import BookingDocument
from app.schemas.domain.calendar_sync import (
    BusyBlock,
    CalendarBusyTimesDocument,
    ResourceCalendarLinkDocument,
)
from app.schemas.dto.calendar_sync.busy_reads import BusyPeriod
from app.utilities.calendar_sync.busy_periods import subtract_periods

# Sources that report only what the platform did not write there.
SOURCES_WITHOUT_ECHOES: frozenset[BusyTimeSource] = frozenset(
    {BusyTimeSource.BOOKING_SYSTEM}
)


def booking_conflicts(
    bookings: Sequence[BookingDocument],
    link: ResourceCalendarLinkDocument,
    busy_times: Sequence[CalendarBusyTimesDocument],
) -> list[tuple[BookingDocument, CalendarBusyTimesDocument]]:
    """
    Each booking (of one resource, not over yet) with the first source whose
    busy time overlaps it, in the bookings' order; a booking nothing
    overlaps is left out.
    """

    own_times: list[tuple[int, int]] = [
        (int(booking.starts_at), int(booking.ends_at)) for booking in bookings
    ]
    may_echo: bool = (
        link.ical_export_token_hash is not None or link.booking_system is not None
    )
    conflicts: list[tuple[BookingDocument, CalendarBusyTimesDocument]] = []
    for booking in bookings:
        for document in busy_times:
            checks_echoes: bool = (
                may_echo and document.source not in SOURCES_WITHOUT_ECHOES
            )
            if any(
                overlaps(booking, block)
                and not (checks_echoes and is_within(block, own_times))
                for block in document.blocks
            ):
                conflicts.append((booking, document))
                break

    return conflicts


def overlaps(booking: BookingDocument, block: BusyBlock) -> bool:
    return int(block.starts_at) < int(booking.ends_at) and int(booking.starts_at) < int(
        block.ends_at
    )


def is_within(block: BusyBlock, own_times: Sequence[tuple[int, int]]) -> bool:
    """The busy time lies entirely within the platform's own bookings."""

    period = BusyPeriod(starts_at=block.starts_at, ends_at=block.ends_at)
    return subtract_periods([period], own_times) == []
