"""
The texts of a booking conflict notice: the detailed one for the chats
staff linked (the booking with its customer, service and the calendar
that took its time) and the brief one for e-mail, SMS and devices (the
time and party only, nothing about the customer).
"""

from app.contracts.notifications import StaffAlertTextsContract
from app.contracts.transformer_contract import TransformerContract
from app.schemas.constants.calendar_sync import BusyTimeSource
from app.schemas.constants.notifications import StaffBookingChange
from app.schemas.domain.calendar_sync import (
    CalendarBusyTimesDocument,
    ResourceCalendarLinkDocument,
)
from app.schemas.dto.bookings import BookingView
from app.schemas.dto.calendar_sync.booking_conflicts import BookingConflictNoticeInput
from app.schemas.dto.notifications.staff_alerts import (
    BookingBrief,
    StaffAlertBrief,
    StaffAlertBriefInput,
)
from app.schemas.dto.operations.message_texts import BookingStaffNotificationInput
from app.schemas.typings.businesses.strings import BusinessName
from app.schemas.typings.calendar_sync.constrained_strings import CalendarFeedHost
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.localization.constrained_strings import LanguageTag


class BookingConflictTexts(StaffAlertTextsContract):
    """One conflict's notice, each language rendered once."""

    def __init__(
        self,
        detailed: TransformerContract[BookingConflictNoticeInput, MessageText],
        brief: TransformerContract[StaffAlertBriefInput, StaffAlertBrief],
        business_name: BusinessName,
        booking: BookingView,
        link: ResourceCalendarLinkDocument,
        busy_times: CalendarBusyTimesDocument,
    ) -> None:
        self._detailed_transformer: TransformerContract[
            BookingConflictNoticeInput, MessageText
        ] = detailed
        self._brief_transformer: TransformerContract[
            StaffAlertBriefInput, StaffAlertBrief
        ] = brief
        self._business_name: BusinessName = business_name
        self._booking: BookingView = booking
        self._busy_times: CalendarBusyTimesDocument = busy_times
        self._feed_host: CalendarFeedHost | None = next(
            (
                feed.host
                for feed in link.ical_imports
                if feed.feed_id == busy_times.feed_id
            ),
            None,
        )
        self._booking_system = (
            None if link.booking_system is None else link.booking_system.kind
        )
        self._detailed: dict[LanguageTag, MessageText] = {}
        self._brief: dict[LanguageTag, StaffAlertBrief] = {}

    def detailed(self, language: LanguageTag) -> MessageText:
        if language not in self._detailed:
            self._detailed[language] = self._detailed_transformer.transform(
                BookingConflictNoticeInput(
                    notification=BookingStaffNotificationInput(
                        business_name=self._business_name,
                        booking=self._booking,
                        language=language,
                    ),
                    source=self._busy_times.source,
                    feed_host=(
                        self._feed_host
                        if self._busy_times.source is BusyTimeSource.ICAL
                        else None
                    ),
                    booking_system=self._booking_system,
                )
            )

        return self._detailed[language]

    def brief(self, language: LanguageTag) -> StaffAlertBrief:
        if language not in self._brief:
            self._brief[language] = self._brief_transformer.transform(
                StaffAlertBriefInput(
                    business_name=self._business_name,
                    language=language,
                    booking=BookingBrief(
                        booking=self._booking,
                        change=StaffBookingChange.CALENDAR_CONFLICT,
                    ),
                )
            )

        return self._brief[language]
