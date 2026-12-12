"""
The staff text of a booking an outside calendar clashes with: the booking
as a new booking's notice shows it, then the calendar that took its time,
in the staff member's cabinet language (English otherwise).
"""

from app.schemas.constants.calendar_sync import BookingSystemKind, BusyTimeSource
from app.schemas.dto.calendar_sync.booking_conflicts import BookingConflictNoticeInput
from app.schemas.typings.calendar_sync.constrained_strings import CalendarFeedHost
from app.transformers.notifications.booking_conflict_notification_transformer import (
    BookingConflictNotificationTransformer,
)
from tests.operations.message_text_helpers import RESOLVER, staff_input

TRANSFORMER = BookingConflictNotificationTransformer(RESOLVER)


def test_an_italian_notice_names_the_imported_calendar() -> None:
    text = str(
        TRANSFORMER.transform(
            BookingConflictNoticeInput(
                notification=staff_input("it"),
                source=BusyTimeSource.ICAL,
                feed_host=CalendarFeedHost("www.airbnb.com"),
            )
        )
    )

    assert text == (
        "Prenotazione in conflitto con un altro calendario · Salobie Bia\n"
        "martedì 6 ottobre 2026, 19:30–21:30 · Table 4\n"
        "Nome: Nino Kapanadze\n"
        "Telefono: +995 555 12 34 56\n"
        "Persone: 5\n"
        "Canale: Instagram\n"
        "Lo stesso orario ora è occupato in un altro calendario: "
        "www.airbnb.com (calendario importato). Sposta o annulla la "
        "prenotazione, oppure libera l'orario lì."
    )


def test_a_booking_system_and_google_are_named_by_their_names() -> None:
    cal_com = str(
        TRANSFORMER.transform(
            BookingConflictNoticeInput(
                notification=staff_input("en"),
                source=BusyTimeSource.BOOKING_SYSTEM,
                booking_system=BookingSystemKind.CAL_COM,
            )
        )
    )
    google = str(
        TRANSFORMER.transform(
            BookingConflictNoticeInput(
                notification=staff_input("fr"), source=BusyTimeSource.GOOGLE
            )
        )
    )

    assert cal_com.startswith("Booking clashes with another calendar · Salobie Bia")
    assert cal_com.endswith(
        "The same time is now taken in another calendar: Cal.com. Move or "
        "cancel the booking, or free the time there."
    )
    assert "un autre agenda\u00a0: Google Agenda." in google
