"""
The booking a customer's create_booking asks for and makes, before it is
saved.
"""

from collections.abc import Sequence
from datetime import date
from zoneinfo import ZoneInfo

from typed_time_provider import Microseconds

from app.schemas.constants.bookings import BookingStatus
from app.schemas.domain.bookings import BookingDocument
from app.schemas.dto.bookings import CreateBookingCommand
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.bookings.constrained_integers import (
    BookingEndsAtUnixSeconds,
    BookingStartsAtUnixSeconds,
)
from app.schemas.typings.contacts.prefixed_id import ContactId
from app.schemas.typings.knowledge.constrained_integers import BufferMinutes
from app.use_cases.bookings.booking_support import SchedulingInputs
from app.use_cases.bookings.offer_selection import BookedOffer, OfferChoice
from app.utilities.scheduling.placement import Placement
from app.utilities.scheduling.placement_request import PlacementRequest
from app.utilities.scheduling.resource_selection import min_notice_seconds
from app.utilities.scheduling.zoned_time import (
    SECONDS_PER_MINUTE,
    parse_time_of_day,
    to_local_moment,
)


def build_new_booking(
    command: CreateBookingCommand,
    placement: Placement,
    contact_id: ContactId,
    buffer_minutes: BufferMinutes | None,
    booked: BookedOffer,
    now: Microseconds,
) -> BookingDocument:
    """
    A CONFIRMED booking of the placement for the contact, with the booked
    service, its value and the buffer that follows it.
    """

    return BookingDocument(
        business_id=command.business_id,
        resource_id=placement.resource.id,
        contact_id=contact_id,
        conversation_id=command.conversation_id,
        starts_at=BookingStartsAtUnixSeconds(placement.starts_at),
        ends_at=BookingEndsAtUnixSeconds(placement.ends_at),
        party_size=command.party_size,
        status=BookingStatus.CONFIRMED,
        source_channel=command.source_channel,
        notes=command.notes,
        is_sandbox=command.is_sandbox,
        language=command.language,
        service_item_id=booked.service_item_id,
        buffer_minutes=buffer_minutes,
        value_minor=booked.value_minor,
        currency_code=booked.currency_code,
        created_at=now,
        updated_at=now,
    )


def new_booking_request(
    command: CreateBookingCommand,
    inputs: SchedulingInputs,
    choice: OfferChoice,
    local_date: date,
    now_seconds: int,
    bookings: Sequence[BookingDocument],
) -> PlacementRequest:
    """
    The place the customer asks for (the date, and the time of a slot or
    the nights of a stay) with all that may refuse it: the hours, the
    online notice, the bookings in play and the busy times.
    """

    return PlacementRequest(
        local_date=local_date,
        minute_of_day=(
            None if command.time is None else parse_time_of_day(command.time)
        ),
        duration_minutes=choice.duration_minutes,
        nights=None if command.nights is None else int(command.nights),
        zone=inputs.zone,
        business_hours=inputs.business_hours,
        exceptions=inputs.exceptions,
        bookings=bookings,
        rules=inputs.rules,
        stay_times=inputs.stay_times,
        earliest_start=now_seconds + min_notice_seconds(inputs.rules),
        include_sandbox=command.is_sandbox,
        sandbox_conversation_id=command.conversation_id,
        buffer_minutes=choice.buffer_minutes,
        blocked_times=inputs.blocked_times,
    )


def require_guest_interval(
    command: CreateBookingCommand, placement: Placement, zone: ZoneInfo
) -> None:
    """A service's actual duration and the local day must fit the guest's interval."""
    if command.guest_end_time is None:
        return
    error = "The slot differs from the requested interval. Ask for the times again."
    if (
        command.duration_minutes is None
        or (placement.ends_at - placement.starts_at)
        != int(command.duration_minutes) * SECONDS_PER_MINUTE
    ):
        raise ValidationFailedError(error)
    for instant, expected in (
        (placement.starts_at, command.time),
        (placement.ends_at, command.guest_end_time),
    ):
        local = to_local_moment(instant, zone)
        if (
            local.date().isoformat() != str(command.date)
            or local.strftime("%H:%M") != expected
        ):
            raise ValidationFailedError(error)
