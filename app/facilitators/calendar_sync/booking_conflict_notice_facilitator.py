import logging
from collections.abc import Sequence

from typed_time_provider import Microseconds, WallClock

from app.contracts.calendar_sync import BookingConflictNoticeFacilitatorContract
from app.contracts.notifications import StaffAlertFacilitatorContract
from app.contracts.owner_emails import OwnerAccountEmailFacilitatorContract
from app.contracts.repositories.booking_repositories import BookingRepoContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.repositories.conversation_repositories import ContactRepoContract
from app.contracts.repositories.knowledge_repositories import KnowledgeItemRepoContract
from app.contracts.transformer_contract import TransformerContract
from app.schemas.constants.notifications import StaffLinkTarget
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.bookings import BookingDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.calendar_sync import (
    CalendarBusyTimesDocument,
    ResourceCalendarLinkDocument,
)
from app.schemas.domain.resources import ResourceDocument
from app.schemas.dto.calendar_sync.booking_conflicts import BookingConflictNoticeInput
from app.schemas.dto.notifications.staff_alerts import (
    StaffAlert,
    StaffAlertBrief,
    StaffAlertBriefInput,
)
from app.schemas.typings.bookings.constrained_integers import BookingSearchBoundSeconds
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.notifications.constrained_strings import (
    PushNotificationTag,
    StaffAlertSubject,
)
from app.utilities.calendar_sync.booking_conflict_texts import BookingConflictTexts
from app.utilities.calendar_sync.booking_conflicts import booking_conflicts
from app.utilities.scheduling.availability import BLOCKING_BOOKING_STATUSES
from app.utilities.scheduling.booking_views import build_booking_view
from app.utilities.scheduling.zoned_time import load_time_zone

LOGGER: logging.Logger = logging.getLogger(__name__)
MICROSECONDS_PER_SECOND: int = 1_000_000


class BookingConflictNoticeFacilitator(BookingConflictNoticeFacilitatorContract):
    """
    After a read of a resource's calendars (the five-minute sync, "Sync
    now", availability or a booking reading them on the spot): each booking
    of the resource that is not over, not a test and still holds its place,
    whose time a calendar outside the platform now makes busy, is one staff
    alert, news whatever events its recipients chose, for the staff
    contacts of the business, the owners' devices and each owner's account
    e-mail (its brief only, no customer), with a link to the booking. Its
    subject is the booking and its start, so the alert reaches
    each recipient once (the outbox keeps the key for 30 days: a conflict
    still there a month later is told once more), and a booking moved to
    another time that clashes again is told again. The platform's own
    bookings coming back from those calendars are no conflict
    (`booking_conflicts`). Never raises: the read is stored already.
    """

    def __init__(
        self,
        business_repo: BusinessRepoContract,
        booking_repo: BookingRepoContract,
        contact_repo: ContactRepoContract,
        knowledge_item_repo: KnowledgeItemRepoContract,
        staff_alerts: StaffAlertFacilitatorContract,
        owner_emails: OwnerAccountEmailFacilitatorContract,
        notification_transformer: TransformerContract[
            BookingConflictNoticeInput, MessageText
        ],
        brief_transformer: TransformerContract[StaffAlertBriefInput, StaffAlertBrief],
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._business_repo: BusinessRepoContract = business_repo
        self._booking_repo: BookingRepoContract = booking_repo
        self._contact_repo: ContactRepoContract = contact_repo
        self._knowledge_item_repo: KnowledgeItemRepoContract = knowledge_item_repo
        self._staff_alerts: StaffAlertFacilitatorContract = staff_alerts
        self._owner_emails: OwnerAccountEmailFacilitatorContract = owner_emails
        self._notification_transformer: TransformerContract[
            BookingConflictNoticeInput, MessageText
        ] = notification_transformer
        self._brief_transformer: TransformerContract[
            StaffAlertBriefInput, StaffAlertBrief
        ] = brief_transformer
        self._wall_clock: WallClock[Microseconds] = wall_clock

    def notice_conflicts(
        self,
        resource: ResourceDocument,
        link: ResourceCalendarLinkDocument,
        busy_times: Sequence[CalendarBusyTimesDocument],
    ) -> None:
        if not any(document.blocks for document in busy_times):
            return

        try:
            self._notice(resource, link, busy_times)
        except Exception:
            LOGGER.exception("Booking conflicts of %s were not told.", resource.id)

    def _notice(
        self,
        resource: ResourceDocument,
        link: ResourceCalendarLinkDocument,
        busy_times: Sequence[CalendarBusyTimesDocument],
    ) -> None:
        now_seconds: int = int(self._wall_clock.now_unix()) // MICROSECONDS_PER_SECOND
        bookings: list[BookingDocument] = [
            booking
            for booking in self._booking_repo.list_ending_after(
                resource.business_id, BookingSearchBoundSeconds(now_seconds)
            )
            if booking.resource_id == resource.id
            and booking.status in BLOCKING_BOOKING_STATUSES
            and not booking.is_sandbox
        ]
        conflicts = booking_conflicts(bookings, link, busy_times)
        if not conflicts:
            return

        business: BusinessDocument | None = self._business_repo.get(
            resource.business_id
        )
        if business is None:
            return

        for booking, document in conflicts:
            LOGGER.info(
                "Booking %s clashes with busy times of %s (%s).",
                booking.id,
                resource.id,
                document.source.value,
            )
            alert = StaffAlert(
                business_id=business.id,
                target=StaffLinkTarget.BOOKING,
                booking_id=booking.id,
                tag=PushNotificationTag(f"calendar_conflict:{booking.id}"),
                subject=StaffAlertSubject(
                    f"calendar_conflict:{booking.id}-{int(booking.starts_at)}"
                ),
                member_roles=[BusinessMemberRole.OWNER],
            )
            texts = self._texts(business, resource, link, booking, document)
            self._staff_alerts.alert(business, alert, texts)
            # An owner without a staff contact or a device still hears it.
            self._owner_emails.email_owners(business, alert, texts)

    def _texts(
        self,
        business: BusinessDocument,
        resource: ResourceDocument,
        link: ResourceCalendarLinkDocument,
        booking: BookingDocument,
        busy_times: CalendarBusyTimesDocument,
    ) -> BookingConflictTexts:
        return BookingConflictTexts(
            self._notification_transformer,
            self._brief_transformer,
            business.name,
            build_booking_view(
                booking,
                business.timezone,
                load_time_zone(business.timezone),
                resource,
                self._contact_repo.get(business.id, booking.contact_id),
                (
                    None
                    if booking.service_item_id is None
                    else self._knowledge_item_repo.get(
                        business.id, booking.service_item_id
                    )
                ),
            ),
            link,
            busy_times,
        )
