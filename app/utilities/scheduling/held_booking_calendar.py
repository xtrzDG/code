"""Verify the external calendars of an existing hold before staff confirm it."""

from collections.abc import Sequence
from zoneinfo import ZoneInfo

from app.schemas.constants.bookings import BookingStatus
from app.schemas.domain.bookings import BookingDocument
from app.utilities.scheduling.availability import blocked_until
from app.utilities.scheduling.overlap import BlockedTime
from app.utilities.scheduling.placement_errors import (
    FAILURE_TAKEN,
    FAILURE_UNVERIFIED,
    placement_error,
)
from app.utilities.scheduling.zoned_time import to_local_moment

HELD_STATUSES = frozenset({BookingStatus.PENDING, BookingStatus.PENDING_DEPOSIT})


def verify_held_calendar(
    booking: BookingDocument, blocked_times: Sequence[BlockedTime], zone: ZoneInfo
) -> None:
    """The held place consumes its resource until the end of its buffer."""
    end = blocked_until(booking)
    failures = {
        FAILURE_UNVERIFIED if block.ends_at is None else FAILURE_TAKEN
        for block in blocked_times
        if block.resource_id == booking.resource_id
        and block.starts_at < end
        and (block.ends_at is None or booking.starts_at < block.ends_at)
    }
    if failures:
        raise placement_error(
            failures, to_local_moment(int(booking.starts_at), zone).date()
        )
