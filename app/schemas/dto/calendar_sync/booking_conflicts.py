"""The notice of a booking whose time a calendar outside the platform took."""

from base_pydantic_schemas import ImmutableDTO

from app.schemas.constants.calendar_sync import BookingSystemKind, BusyTimeSource
from app.schemas.dto.operations.message_texts import BookingStaffNotificationInput
from app.schemas.typings.calendar_sync.constrained_strings import CalendarFeedHost


class BookingConflictNoticeInput(ImmutableDTO):
    """
    The booking as staff are told about it, and the calendar that is busy
    at its time: Google Calendar, an imported feed (by its host) or a
    booking system (by its kind).
    """

    notification: BookingStaffNotificationInput
    source: BusyTimeSource
    feed_host: CalendarFeedHost | None = None
    booking_system: BookingSystemKind | None = None
