"""
The busy times a customer's booking is checked against, read fresh: the
linked calendars of the resources it may take, unless read within the last
minute, are read again (2 s in all) before the check under the business
lock, so a time taken in Google Calendar, an iCal feed or a booking system
minutes ago is refused as taken and the assistant offers another. A
calendar that does not answer keeps its cached busy times (logged): the
booking must still fit inside the time the source actually covered.
"""

from collections.abc import Sequence

from app.contracts.calendar_sync import (
    BusyTimeSyncFacilitatorContract,
    CalendarBusyTimesRepoContract,
)
from app.schemas.typings.bookings.prefixed_id import ResourceId
from app.use_cases.bookings.booking_support import SchedulingInputs
from app.utilities.calendar_sync.busy_periods import blocked_times_of
from app.utilities.calendar_sync.busy_windows import ON_DEMAND_READ_SECONDS


def refresh_calendars(
    inputs: SchedulingInputs,
    busy_time_sync: BusyTimeSyncFacilitatorContract,
    resource_ids: Sequence[ResourceId] | None,
) -> None:
    """Network work belongs outside the booking transaction."""
    busy_time_sync.refresh_for_booking(
        inputs.business.id, resource_ids, ON_DEMAND_READ_SECONDS
    )


def with_current_busy_times(
    inputs: SchedulingInputs, busy_times_repo: CalendarBusyTimesRepoContract
) -> SchedulingInputs:
    """Inside the booking lock, include sources linked while waiting for it."""
    return inputs._replace(
        blocked_times=blocked_times_of(
            busy_times_repo.list_by_business(inputs.business.id),
            busy_times_repo.list_links(inputs.business.id),
        )
    )
