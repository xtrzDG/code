"""
The owner hears when a calendar outside takes a booked time: one staff
alert per clashing booking, news for every staff contact and the owners'
devices, with a link to the booking; the chats staff linked read the
service, the customer, the time in the business's zone and the calendar;
e-mail and devices only the time. Bookings that are over, cancelled or
tests are not told about, and a failing alert never fails the sync.
"""

from collections.abc import Sequence

from typed_time_provider import Microseconds

from app.contracts.notifications import StaffAlertFacilitatorContract
from app.facilitators.calendar_sync.booking_conflict_notice_facilitator import (
    BookingConflictNoticeFacilitator,
)
from app.schemas.constants.bookings import BookingStatus
from app.schemas.constants.calendar_sync import BusyTimeSource
from app.schemas.constants.handoffs import ManagerContactChannel
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.calendar_sync import (
    BusyBlock,
    BusySourceStatus,
    CalendarBusyTimesDocument,
    ResourceCalendarLinkDocument,
)
from app.schemas.domain.resources import ResourceDocument
from app.schemas.typings.calendar_sync.constrained_integers import (
    BusyEndsAtUnixSeconds,
    BusyStartsAtUnixSeconds,
)
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.transformers.notifications.booking_conflict_notification_transformer import (
    BookingConflictNotificationTransformer,
)
from app.transformers.notifications.staff_alert_brief_transformer import (
    StaffAlertBriefTransformer,
)
from app.utilities.calendar_sync.calendar_sync_keys import (
    busy_times_id_of,
    resource_calendar_link_id_of,
)
from tests.bookings.salon_fixture import Salon
from tests.calendar_sync.recording_staff_alerts import RecordingStaffAlerts
from tests.meta_connection.token_refresh_fakes import RecordingOwnerEmails
from tests.operations.builders import seconds


def notices(
    salon: Salon,
    alerts: StaffAlertFacilitatorContract | None = None,
    owner_emails: RecordingOwnerEmails | None = None,
) -> BookingConflictNoticeFacilitator:
    world = salon.world
    return BookingConflictNoticeFacilitator(
        business_repo=world.business_repo,
        booking_repo=world.booking_repo,
        contact_repo=world.contact_repo,
        knowledge_item_repo=world.knowledge_repo,
        staff_alerts=world.staff_alerts if alerts is None else alerts,
        owner_emails=RecordingOwnerEmails() if owner_emails is None else owner_emails,
        notification_transformer=BookingConflictNotificationTransformer(world.resolver),
        brief_transformer=StaffAlertBriefTransformer(world.resolver),
        wall_clock=world.clock.wall_clock,
    )


def google_link(resource: ResourceDocument) -> ResourceCalendarLinkDocument:
    now = Microseconds(1)
    return ResourceCalendarLinkDocument(
        id=resource_calendar_link_id_of(resource.id),
        business_id=resource.business_id,
        resource_id=resource.id,
        google_status=BusySourceStatus(),
        created_at=now,
        updated_at=now,
    )


def google_busy(
    resource: ResourceDocument, starts: str, ends: str
) -> Sequence[CalendarBusyTimesDocument]:
    now = Microseconds(1)
    return [
        CalendarBusyTimesDocument(
            id=busy_times_id_of(resource.id, BusyTimeSource.GOOGLE),
            business_id=resource.business_id,
            resource_id=resource.id,
            source=BusyTimeSource.GOOGLE,
            blocks=[
                BusyBlock(
                    starts_at=BusyStartsAtUnixSeconds(seconds(starts)),
                    ends_at=BusyEndsAtUnixSeconds(seconds(ends)),
                )
            ],
            covers_until=BusyEndsAtUnixSeconds(seconds(ends) + 86_400),
            fetched_at=now,
            created_at=now,
            updated_at=now,
        )
    ]


LUNCH_MEETING: tuple[str, str] = (
    "2026-10-06T12:30:00+04:00",
    "2026-10-06T13:30:00+04:00",
)


def test_a_clashing_booking_is_one_alert_for_the_owner_with_its_link() -> None:
    salon = Salon()
    haircut = salon.book(service="Haircut", resource="Nino", time="12:00").booking
    alerts = RecordingStaffAlerts()

    notices(salon, alerts).notice_conflicts(
        salon.nino, google_link(salon.nino), google_busy(salon.nino, *LUNCH_MEETING)
    )

    assert len(alerts.raised) == 1
    alert, texts = alerts.raised[0]
    assert alert.booking_id == haircut.id
    assert alert.target.value == "booking"
    assert alert.event is None
    assert alert.member_roles == [BusinessMemberRole.OWNER]
    assert str(alert.subject) == (
        f"calendar_conflict:{haircut.id}-{seconds('2026-10-06T12:00:00+04:00')}"
    )
    brief = texts.brief(LanguageTag("en"))
    assert "clashes with another calendar" in str(brief.title)
    owners_brief = texts.brief(salon.business.owner_language)
    assert "Salon Tsiskari" in str(owners_brief.title)
    assert "12:00" in str(brief.detail)
    assert "Ana" not in f"{brief.title} {brief.detail}"


def test_each_owner_also_gets_the_brief_by_account_e_mail() -> None:
    salon = Salon()
    haircut = salon.book(service="Haircut", resource="Nino", time="12:00").booking
    owner_emails = RecordingOwnerEmails()

    for _ in range(2):
        notices(salon, RecordingStaffAlerts(), owner_emails).notice_conflicts(
            salon.nino,
            google_link(salon.nino),
            google_busy(salon.nino, *LUNCH_MEETING),
        )

    assert [str(alert.subject) for alert in owner_emails.mailed] == [
        f"calendar_conflict:{haircut.id}-{seconds('2026-10-06T12:00:00+04:00')}"
    ]


def test_the_linked_chats_read_service_customer_time_and_calendar() -> None:
    salon = Salon()
    salon.book(service="Haircut", resource="Nino", time="12:00")
    world = salon.world
    world.notifier.sent.clear()

    notices(salon).notice_conflicts(
        salon.nino, google_link(salon.nino), google_busy(salon.nino, *LUNCH_MEETING)
    )

    by_channel = {contact.channel: str(text) for contact, text in world.notifier.sent}
    telegram = by_channel[ManagerContactChannel.TELEGRAM]
    assert "Booking clashes with another calendar · Salon Tsiskari" in telegram
    assert "Haircut" in telegram and "Ana Kapanadze" in telegram
    assert "12:00" in telegram and "12:45" in telegram
    assert "Google Calendar" in telegram
    email = by_channel[ManagerContactChannel.EMAIL]
    assert "Ana Kapanadze" not in email and "12:00" in email


def test_bookings_over_cancelled_tests_or_elsewhere_are_not_told() -> None:
    salon = Salon()
    world = salon.world
    cancelled = world.add_booking(
        salon.business,
        salon.nino,
        salon.contact,
        "2026-10-06T12:00:00+04:00",
        "2026-10-06T13:00:00+04:00",
        status=BookingStatus.CANCELLED,
    )
    world.add_booking(
        salon.business,
        salon.nino,
        salon.contact,
        "2026-10-06T12:00:00+04:00",
        "2026-10-06T13:00:00+04:00",
        is_sandbox=True,
    )
    world.add_booking(
        salon.business,
        salon.levan,
        salon.contact,
        "2026-10-06T12:00:00+04:00",
        "2026-10-06T13:00:00+04:00",
    )
    world.add_booking(
        salon.business,
        salon.nino,
        salon.contact,
        "2026-10-05T09:00:00+04:00",
        "2026-10-05T10:00:00+04:00",
    )
    alerts = RecordingStaffAlerts()

    notices(salon, alerts).notice_conflicts(
        salon.nino,
        google_link(salon.nino),
        google_busy(
            salon.nino, "2026-10-05T08:00:00+04:00", "2026-10-06T23:00:00+04:00"
        ),
    )

    assert cancelled.status is BookingStatus.CANCELLED
    assert alerts.raised == []


def test_a_failing_alert_never_fails_the_read() -> None:
    salon = Salon()
    salon.book(service="Haircut", resource="Nino", time="12:00")
    alerts = RecordingStaffAlerts(fails=True)

    notices(salon, alerts).notice_conflicts(
        salon.nino, google_link(salon.nino), google_busy(salon.nino, *LUNCH_MEETING)
    )

    assert alerts.raised == []
