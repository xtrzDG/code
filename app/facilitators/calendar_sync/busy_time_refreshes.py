"""
Calendars read again while someone waits: availability shown while the sync
job is behind, and a customer's booking about to be confirmed. The links due
by a moment are read, the longest due first, within one short budget; a
booking's read that does not reach a source says so in the log (its cached
busy times are used).
"""

import logging
from collections.abc import Callable

from typed_time_provider import Microseconds, WallClock

from app.facilitators.calendar_sync.sync_outcomes import SourceOutcome, unread_sources
from app.schemas.domain.calendar_sync import ResourceCalendarLinkDocument
from app.schemas.typings.calendar_sync.booleans import AreBusyTimesReadAgain
from app.schemas.typings.calendar_sync.constrained_floats import BusyTimeFetchSeconds
from app.utilities.calendar_sync.busy_windows import (
    FRESH_FOR_BOOKING_SECONDS,
    STALE_AFTER_SECONDS,
    SYNC_INTERVAL_SECONDS,
)

LOGGER: logging.Logger = logging.getLogger(__name__)
MICROSECONDS_PER_SECOND: int = 1_000_000
# A source is not read with less time than this left of the budget.
MIN_READ_SECONDS: float = 0.2

# Reads a link's resource within the time given; None when it is gone.
type LinkSync = Callable[
    [ResourceCalendarLinkDocument, BusyTimeFetchSeconds], list[SourceOutcome] | None
]


def stale_due_by(now: int) -> int:
    """Links due two sync periods ago: the sync job fell behind."""

    return now - STALE_AFTER_SECONDS * MICROSECONDS_PER_SECOND


def booking_due_by(now: int) -> int:
    """Links last read over a minute ago (a link is due a period after)."""

    return now + (SYNC_INTERVAL_SECONDS - FRESH_FOR_BOOKING_SECONDS) * (
        MICROSECONDS_PER_SECOND
    )


def read_due_again(
    links: list[ResourceCalendarLinkDocument],
    due_by: int,
    budget: BusyTimeFetchSeconds,
    wall_clock: WallClock[Microseconds],
    sync: LinkSync,
    *,
    is_for_booking: bool = False,
) -> AreBusyTimesReadAgain:
    """Whether any link was read again."""

    started: int = int(wall_clock.now_unix())
    is_read_again: bool = False
    due: list[ResourceCalendarLinkDocument] = sorted(
        (
            link
            for link in links
            if link.next_sync_at is not None and int(link.next_sync_at) <= due_by
        ),
        key=lambda link: int(link.next_sync_at or 0),
    )
    for link in due:
        spent: float = (int(wall_clock.now_unix()) - started) / MICROSECONDS_PER_SECOND
        remaining: float = float(budget) - spent
        if remaining < MIN_READ_SECONDS:
            if is_for_booking:
                LOGGER.warning(
                    "No time left to read the calendars of %s before a booking; "
                    "its cached busy times are used.",
                    link.resource_id,
                )
            break

        outcomes: list[SourceOutcome] | None = sync(
            link, BusyTimeFetchSeconds(remaining)
        )
        if outcomes is None:
            continue

        is_read_again = True
        unread: list[str] = unread_sources(outcomes)
        if is_for_booking and unread:
            LOGGER.warning(
                "Calendars of %s not read before a booking (%s); their cached "
                "busy times are used.",
                link.resource_id,
                ", ".join(unread),
            )

    return is_read_again
