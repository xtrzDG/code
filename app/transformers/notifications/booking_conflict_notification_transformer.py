from collections.abc import Mapping

from app.contracts.localization_utilities import LocalizedTextResolverContract
from app.contracts.transformer_contract import TransformerContract
from app.schemas.constants.calendar_sync import BookingSystemKind, BusyTimeSource
from app.schemas.constants.notifications import StaffBookingChange
from app.schemas.dto.calendar_sync.booking_conflicts import BookingConflictNoticeInput
from app.schemas.dto.localization import LocalizedText
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.transformers.notifications.message_rendering import (
    render,
    render_booking_staff_notification,
)
from app.transformers.notifications.staff_alert_texts import BOOKING_TITLES
from app.utilities.localization.owner_texts import owner_text
from app.utilities.scheduling.localized_formatting import choose_template_language

CONFLICT_TITLE: LocalizedText = BOOKING_TITLES[StaffBookingChange.CALENDAR_CONFLICT]
SERVICE_LINE: LocalizedText = owner_text("notifications.calendar_conflict.service_line")
BUSY_LINE: LocalizedText = owner_text("notifications.calendar_conflict.busy_line")
GOOGLE_LABEL: LocalizedText = owner_text(
    "notifications.calendar_conflict.calendar_labels.google"
)
FEED_LABEL: LocalizedText = owner_text(
    "notifications.calendar_conflict.calendar_labels.ical"
)
BOOKING_SYSTEM_LABELS: Mapping[BookingSystemKind, LocalizedText] = {
    BookingSystemKind.CAL_COM: owner_text(
        "notifications.calendar_conflict.calendar_labels.cal_com"
    ),
}


class BookingConflictNotificationTransformer(
    TransformerContract[BookingConflictNoticeInput, MessageText]
):
    """
    Staff notification that a booked time is now busy in a calendar outside
    the platform: the booking as a new booking's notice shows it, its
    service, the calendar that took the time and what to do about it.
    """

    def __init__(self, text_resolver: LocalizedTextResolverContract) -> None:
        self._text_resolver: LocalizedTextResolverContract = text_resolver

    def transform(self, input_data: BookingConflictNoticeInput) -> MessageText:
        notification = input_data.notification
        language: LanguageTag = choose_template_language(
            CONFLICT_TITLE, notification.language
        )
        lines: list[str] = [
            render_booking_staff_notification(
                self._text_resolver, CONFLICT_TITLE, notification
            )
        ]
        service = notification.booking.service_title
        if service is not None:
            lines.append(
                render(
                    self._text_resolver,
                    SERVICE_LINE,
                    language,
                    {"service": str(service)},
                )
            )

        lines.append(
            render(
                self._text_resolver,
                BUSY_LINE,
                language,
                {"calendar": self._calendar(input_data, language)},
            )
        )
        return MessageText("\n".join(lines))

    def _calendar(
        self, input_data: BookingConflictNoticeInput, language: LanguageTag
    ) -> str:
        if input_data.source is BusyTimeSource.ICAL:
            host: str = (
                "" if input_data.feed_host is None else str(input_data.feed_host)
            )
            return render(self._text_resolver, FEED_LABEL, language, {"host": host})

        label: LocalizedText = (
            GOOGLE_LABEL
            if input_data.source is BusyTimeSource.GOOGLE
            else BOOKING_SYSTEM_LABELS[
                input_data.booking_system or BookingSystemKind.CAL_COM
            ]
        )
        return render(self._text_resolver, label, language, {})
