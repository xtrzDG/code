from base_pydantic_schemas import BaseDocument, PersistentDocument, SchemaVersion
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.bookings import (
    BookingOrigin,
    BookingStatus,
    LeadStatus,
    LeadType,
)
from app.schemas.constants.channels import ChannelKind
from app.schemas.constants.deposits import DepositStatus
from app.schemas.domain.calendar_sync import BookingSystemBookingRef
from app.schemas.domain.deposits import BookingDeposit
from app.schemas.typings.bookings.booleans import IsBookingAddedByStaff
from app.schemas.typings.bookings.constrained_integers import (
    BookingEndsAtUnixSeconds,
    BookingLinkGeneration,
    BookingStartsAtUnixSeconds,
    BookingValueMinor,
    PartySize,
)
from app.schemas.typings.bookings.constrained_strings import LocalDate
from app.schemas.typings.bookings.prefixed_id import BookingId, LeadId, ResourceId
from app.schemas.typings.bookings.strings import (
    BookingNote,
    LeadBudgetText,
    LeadDetails,
)
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.contacts.prefixed_id import ContactId
from app.schemas.typings.conversations.booleans import IsSandboxConversation
from app.schemas.typings.conversations.prefixed_id import ConversationId
from app.schemas.typings.knowledge.constrained_integers import BufferMinutes
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.schemas.typings.users.prefixed_id import UserId


class BookingStatusChange(PersistentDocument):
    """
    The last status change staff made in the cabinet (`changed_by`, at
    `changed_at`, UTC microseconds), from `previous_status`: what an Undo
    restores within its window.
    """

    previous_status: BookingStatus
    changed_at: Microseconds
    changed_by: UserId


class BookingDocument(BaseDocument):
    """
    Booking of a resource (concept table `bookings`); times are UTC.

    A booking of a service, package or room type names it
    (`service_item_id`) and keeps what it was booked with: the
    `buffer_minutes` its resource stays blocked after `ends_at`, and its
    value (`value_minor` in `currency_code`: the service price, or the
    nightly rates of the stay's nights). Without a priced item the value
    is unknown (None).

    `last_status_change` is the last status change staff made in the
    cabinet, which they may undo for a short while; any other change of
    the status (the customer cancelling, an undo) clears it.

    `origin` marks a booking the waitlist filled (a freed place a waiting
    customer took) or one a rebooking campaign brought back, for the
    revenue lines of the value report; None for every other booking.

    `booking_system_booking` is the booking as the platform wrote it to the
    booking system its resource follows (Cal.com), None until written.

    `deposit` is the deposit asked for the booking (`DepositRequestDocument`
    holds the rest), None when none was; `deposit_status` repeats its state
    at the top level, where the reports' grouped counts read it (1190).

    `manage_link_generation` is signed inside every manage link of the
    booking: staff revoking the links sent so far draw a new one, and only
    links of the current generation open (0 until the first revocation).

    `is_added_by_staff` marks a booking staff added in the cabinet (its
    `source_channel` is where the customer reached them); False for the
    assistant's, a guest's and the public API's.
    """

    # 2: `service_item_id`, `buffer_minutes`, `value_minor` and
    # `currency_code` (optional). 3: `last_status_change` (optional).
    # 4: `origin` (optional). 5: `booking_system_booking` (optional; the
    # upcaster writes it empty on older rows). 6: `deposit` and
    # `deposit_status` (optional; no deposit was ever asked of older rows).
    # 7: `manage_link_generation` (optional; 0, the generation of every link
    # sent before revocations existed). 8: `is_added_by_staff` (optional;
    # False on older rows, whoever added them).
    schema_version: SchemaVersion = SchemaVersion("8")
    id: BookingId = Field(default_factory=BookingId)
    business_id: BusinessId
    resource_id: ResourceId
    contact_id: ContactId
    conversation_id: ConversationId | None = None
    starts_at: BookingStartsAtUnixSeconds
    ends_at: BookingEndsAtUnixSeconds
    party_size: PartySize
    status: BookingStatus = BookingStatus.CONFIRMED
    source_channel: ChannelKind
    notes: BookingNote | None = None
    is_sandbox: IsSandboxConversation = False
    # When the customer's reminder went out (UTC microseconds); None = not yet.
    reminder_sent_at: Microseconds | None = None
    # The customer's language when the booking was made (texts about it).
    language: LanguageTag | None = None
    service_item_id: KnowledgeItemId | None = None
    buffer_minutes: BufferMinutes | None = None
    value_minor: BookingValueMinor | None = None
    currency_code: CurrencyCode | None = None
    last_status_change: BookingStatusChange | None = None
    origin: BookingOrigin | None = None
    booking_system_booking: BookingSystemBookingRef | None = None
    deposit: BookingDeposit | None = None
    deposit_status: DepositStatus | None = None
    manage_link_generation: BookingLinkGeneration = BookingLinkGeneration(0)
    is_added_by_staff: IsBookingAddedByStaff = False


class LeadDocument(BaseDocument):
    """
    Request for a manager (concept table `leads`).

    `deposit` is the deposit asked for a banquet request
    (`DepositRequestDocument` holds the rest), None when none was.
    """

    # 2: `deposit` (optional; no deposit was ever asked of older rows).
    schema_version: SchemaVersion = SchemaVersion("2")
    id: LeadId = Field(default_factory=LeadId)
    business_id: BusinessId
    contact_id: ContactId
    conversation_id: ConversationId | None = None
    lead_type: LeadType
    details: LeadDetails
    requested_date: LocalDate | None = None
    party_size: PartySize | None = None
    budget: LeadBudgetText | None = None
    source_channel: ChannelKind
    status: LeadStatus = LeadStatus.NEW
    is_sandbox: IsSandboxConversation = False
    deposit: BookingDeposit | None = None
