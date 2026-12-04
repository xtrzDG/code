"""
How far ahead, and how often, customers may book (the model tools and the
guest's own pages; staff in the cabinet are not limited).

- The horizon: no customer booking, move or free-time search more than
  MAX_BOOKING_HORIZON_DAYS ahead, so nobody fills a calendar years out.
- A contact makes at most MAX_BOOKINGS_PER_CONTACT_PER_DAY bookings a day.
- The assistant's create_booking keeps at most
  MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION upcoming bookings in one
  conversation (sandbox ones too: a test chat books like a customer), so
  nobody books a calendar full under made-up names in one chat; a further
  booking goes to a colleague. A held waitlist place the customer accepts
  is not the assistant's booking and is not capped here.
- Bookings without a proven identity (a web chat visitor, a caller id)
  are anonymous: at most MAX_ANONYMOUS_BOOKINGS_PER_NETWORK_PER_DAY from
  one client network, and MAX_ANONYMOUS_BOOKINGS_PER_BUSINESS_PER_DAY for
  the business, so a script cannot flood a calendar with fake bookings.

The daily caps are sliding 24-hour windows of the shared rate-limit
counters, taken only for a booking about to be saved (a taken time costs
nothing); an owner's test (sandbox) counts against none of them.
"""

from datetime import date
from zoneinfo import ZoneInfo

from typed_time_provider import Microseconds

from app.contracts.registries import RequestRateLimitRegistryContract
from app.contracts.repositories.booking_repositories import BookingRepoContract
from app.schemas.constants.channels import ChannelKind
from app.schemas.domain.bookings import BookingDocument
from app.schemas.dto.customer_bookings import ContactBookingLookup
from app.schemas.dto.rate_limits import RateLimitCounter
from app.schemas.exceptions.application_errors import (
    RateLimitedError,
    ValidationFailedError,
)
from app.schemas.typings.bookings.constrained_integers import (
    BookingSearchBoundSeconds,
    ConversationBookingCap,
)
from app.schemas.typings.compliance.strings import ClientIpAddress
from app.schemas.typings.conversations.prefixed_id import ConversationId
from app.schemas.typings.platform.constrained_integers import (
    RateWindowSeconds,
    RequestsPerWindow,
)
from app.schemas.typings.platform.constrained_strings import RateLimitKey
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.utilities.channels.widget_rate_limits import describe_client_network
from app.utilities.scheduling.availability import BLOCKING_BOOKING_STATUSES
from app.utilities.scheduling.zoned_time import to_local_moment

MAX_BOOKING_HORIZON_DAYS: int = 365
MAX_BOOKINGS_PER_CONTACT_PER_DAY: int = 5
MAX_ANONYMOUS_BOOKINGS_PER_NETWORK_PER_DAY: int = 10
MAX_ANONYMOUS_BOOKINGS_PER_BUSINESS_PER_DAY: int = 200
MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION: ConversationBookingCap = (
    ConversationBookingCap(1)
)
# The contact's upcoming bookings read (soonest first) to count a
# conversation's. Staff and sandbox bookings are not capped, so a contact
# may hold more; then a later booking of this conversation may go uncounted.
# The per-contact daily cap still holds the assistant back.
CONTACT_BOOKINGS_READ_LIMIT: DocumentQueryLimit = DocumentQueryLimit(500)
DAY_WINDOW: RateWindowSeconds = RateWindowSeconds(24 * 60 * 60)
# Channels where a customer proves no account of their own.
ANONYMOUS_CHANNELS: frozenset[ChannelKind] = frozenset(
    {ChannelKind.WEB_CHAT, ChannelKind.PHONE}
)
HORIZON_MESSAGE: str = (
    f"Bookings open at most {MAX_BOOKING_HORIZON_DAYS} days ahead; ask for an "
    "earlier date or pass the request to a colleague."
)
DAILY_CAP_MESSAGE: str = (
    "Too many bookings were made from here today; pass the request to a "
    "colleague instead."
)
CONVERSATION_CAP_MESSAGE: str = (
    "Not booked: this conversation already has an upcoming booking, the most "
    "the assistant makes in one conversation. Tell the customer that a "
    "colleague books further visits, and pass the request on with "
    "handoff_to_human."
)


def refuse_beyond_horizon(local_date: date, zone: ZoneInfo, now_seconds: int) -> None:
    """
    Raises:
        ValidationFailedError: the date is more than the horizon ahead.
    """

    today: date = to_local_moment(now_seconds, zone).date()
    if (local_date - today).days > MAX_BOOKING_HORIZON_DAYS:
        raise ValidationFailedError(HORIZON_MESSAGE)


def daily_counters(
    booking: BookingDocument,
    client_ip_address: ClientIpAddress | None,
) -> list[RateLimitCounter]:
    """
    The contact's counter, and for an anonymous booking its network's (when
    known) and the business's.
    """

    counters: list[RateLimitCounter] = [
        RateLimitCounter(
            key=RateLimitKey(f"booking-create:contact:{booking.contact_id}"),
            limit=RequestsPerWindow(MAX_BOOKINGS_PER_CONTACT_PER_DAY),
        )
    ]
    if booking.source_channel not in ANONYMOUS_CHANNELS:
        return counters

    if client_ip_address is not None:
        network: str = describe_client_network(client_ip_address)
        counters.append(
            RateLimitCounter(
                key=RateLimitKey(f"booking-create:anonymous:network:{network}"),
                limit=RequestsPerWindow(MAX_ANONYMOUS_BOOKINGS_PER_NETWORK_PER_DAY),
            )
        )

    counters.append(
        RateLimitCounter(
            key=RateLimitKey(
                f"booking-create:anonymous:business:{booking.business_id}"
            ),
            limit=RequestsPerWindow(MAX_ANONYMOUS_BOOKINGS_PER_BUSINESS_PER_DAY),
        )
    )
    return counters


def count_customer_booking(
    rate_limits: RequestRateLimitRegistryContract,
    booking: BookingDocument,
    client_ip_address: ClientIpAddress | None,
    now: Microseconds,
) -> None:
    """
    Count a customer's booking about to be saved against every daily cap
    it falls under, or none; an owner's test (sandbox) counts nowhere.

    Raises:
        RateLimitedError: a cap is used up (with the seconds until a place
            frees up).
    """

    if booking.is_sandbox:
        return

    counters: list[RateLimitCounter] = daily_counters(booking, client_ip_address)
    refused_key: RateLimitKey | None = rate_limits.try_acquire_all(
        counters, DAY_WINDOW, now
    )
    if refused_key is None:
        return

    refused: RateLimitCounter = next(
        counter for counter in counters if counter.key == refused_key
    )
    raise RateLimitedError(
        DAILY_CAP_MESSAGE,
        retry_after_seconds=rate_limits.seconds_until_free(refused, DAY_WINDOW, now),
    )


def refuse_past_conversation_cap(
    booking_repo: BookingRepoContract,
    booking: BookingDocument,
    now_seconds: int,
) -> None:
    """
    Refuse the assistant's booking (its create_booking tool) in a
    conversation that already holds the most upcoming bookings (in a status
    that takes a place, starting after now), read through the contact's
    index; a booking made outside a conversation is not counted here.

    Raises:
        RateLimitedError: the conversation's bookings are used up.
    """

    conversation_id: ConversationId | None = booking.conversation_id
    if conversation_id is None:
        return

    bookings: list[BookingDocument] = booking_repo.list_for_contacts(
        booking.business_id,
        ContactBookingLookup(
            contact_ids=(booking.contact_id,),
            statuses=tuple(
                sorted(BLOCKING_BOOKING_STATUSES, key=lambda status: status.value)
            ),
            is_sandbox=booking.is_sandbox,
            ends_after=BookingSearchBoundSeconds(now_seconds),
            limit=CONTACT_BOOKINGS_READ_LIMIT,
        ),
    )
    upcoming: int = sum(
        1
        for made in bookings
        if made.conversation_id == conversation_id and int(made.starts_at) > now_seconds
    )
    if upcoming >= int(MAX_ASSISTANT_BOOKINGS_PER_CONVERSATION):
        raise RateLimitedError(CONVERSATION_CAP_MESSAGE)
