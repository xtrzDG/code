"""A busy-time sync facilitator that only records what availability asked."""

from collections.abc import Callable, Sequence

from app.contracts.calendar_sync import BusyTimeSyncFacilitatorContract
from app.schemas.constants.calendar_sync import BookingSystemKind
from app.schemas.domain.calendar_sync import ResourceCalendarLinkDocument
from app.schemas.domain.resources import ResourceDocument
from app.schemas.dto.calendar_sync.busy_reads import (
    BookingSystemCredentials,
    BookingSystemResource,
    GoogleCalendarList,
)
from app.schemas.typings.bookings.prefixed_id import ResourceId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.calendar_sync.booleans import (
    AreBusyTimesReadAgain,
    HasLinkedCalendars,
)
from app.schemas.typings.calendar_sync.constrained_floats import BusyTimeFetchSeconds
from app.schemas.typings.calendar_sync.constrained_strings import CalendarFeedUrl

type BookingRefresh = tuple[BusinessId, list[ResourceId] | None, float]


class RecordingBusyTimeSync(BusyTimeSyncFacilitatorContract):
    """
    Records stale refreshes (business, time limit) and the reads before a
    booking (business, resources, time limit); reads nothing, and says the
    business links calendars (`has_linked_calendars`) unless told not. A
    read before a booking runs `on_booking_refresh` (a calendar that took a
    time meanwhile) and says it read something when that is set.
    """

    def __init__(self) -> None:
        self.stale_refreshes: list[tuple[BusinessId, float]] = []
        self.booking_refreshes: list[BookingRefresh] = []
        self.on_booking_refresh: Callable[[], None] | None = None
        self.synced: list[ResourceDocument] = []
        self.has_linked_calendars: HasLinkedCalendars = True

    def sync_resource(
        self, resource: ResourceDocument, timeout: BusyTimeFetchSeconds
    ) -> ResourceCalendarLinkDocument | None:
        self.synced.append(resource)
        return None

    def refresh_stale(
        self, business_id: BusinessId, timeout: BusyTimeFetchSeconds
    ) -> HasLinkedCalendars:
        self.stale_refreshes.append((business_id, float(timeout)))
        return self.has_linked_calendars

    def refresh_for_booking(
        self,
        business_id: BusinessId,
        resource_ids: Sequence[ResourceId] | None,
        timeout: BusyTimeFetchSeconds,
    ) -> AreBusyTimesReadAgain:
        self.booking_refreshes.append(
            (
                business_id,
                None if resource_ids is None else list(resource_ids),
                float(timeout),
            )
        )
        if self.on_booking_refresh is None:
            return False

        self.on_booking_refresh()
        return True

    def list_google_calendars(
        self, business_id: BusinessId, timeout: BusyTimeFetchSeconds
    ) -> GoogleCalendarList:
        return GoogleCalendarList(is_readable=True, items=[])

    def describe_booking_system(
        self,
        kind: BookingSystemKind,
        credentials: BookingSystemCredentials,
        timeout: BusyTimeFetchSeconds,
    ) -> BookingSystemResource:
        return BookingSystemResource(
            external_resource_id=credentials.external_resource_id
        )

    def vet_feed_address(self, url: CalendarFeedUrl) -> None:
        del url
