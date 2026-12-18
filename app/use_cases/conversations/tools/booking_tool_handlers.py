"""
Booking tools of the assistant: availability, booking, cancelling, moving,
and listing the customer's own bookings.

With today at the business known (`BusinessToday`), every result states it,
and a date that has already passed is refused before anything is looked up.
"""

from datetime import date

from app.contracts.localization_utilities import PhoneNumberParserContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.dto.assistant_tools import (
    AssistantToolContext,
    AssistantToolOutcome,
    CancelBookingToolInput,
    CheckAvailabilityToolInput,
    CreateBookingToolInput,
    ListMyBookingsToolInput,
    RescheduleBookingToolInput,
)
from app.schemas.dto.bookings import (
    AvailabilityQuery,
    AvailabilityResult,
    BookingResult,
    CancelBookingCommand,
    CreateBookingCommand,
    RescheduleBookingCommand,
)
from app.schemas.dto.conversations import LlmToolCall, LlmToolResult
from app.schemas.dto.customer_bookings import CustomerBookingList, CustomerBookingsQuery
from app.use_cases.conversations.tools.tool_outcomes import (
    error_outcome,
    success_outcome,
)
from app.use_cases.conversations.tools.tool_phone_numbers import (
    require_verified_phone,
    resolve_phone,
)
from app.use_cases.conversations.tools.tool_texts import (
    given_booking_note,
    given_contact_name,
)
from app.utilities.conversations.business_today import (
    BusinessToday,
    describe_past_date,
)
from app.utilities.conversations.customer_booking_payloads import (
    render_customer_bookings,
)
from app.utilities.conversations.tool_payloads import (
    render_availability,
    render_booking,
)


def run_check_availability(
    check_availability: UseCaseContract[AvailabilityQuery, AvailabilityResult],
    call: LlmToolCall,
    context: AssistantToolContext,
    today: BusinessToday | None = None,
) -> AssistantToolOutcome:
    tool_input = CheckAvailabilityToolInput.model_validate_json(call.input_json)
    past_date_error: AssistantToolOutcome | None = refuse_past_date(
        call, str(tool_input.date), today
    )
    if past_date_error is not None:
        return past_date_error

    result: AvailabilityResult = check_availability.run(
        AvailabilityQuery(
            business_id=context.business_id,
            date=tool_input.date,
            service_reference=tool_input.service_id,
            resource_reference=tool_input.resource_id,
            resource_kind=tool_input.resource_type,
            time=tool_input.time,
            party_size=tool_input.party_size,
            duration_minutes=tool_input.duration_minutes,
            nights=tool_input.nights,
            is_sandbox=context.is_sandbox,
            conversation_id=context.conversation_id,
            contact_id=context.contact_id,
        )
    )
    return success_outcome(call, render_availability(result, today_text(today)))


def run_create_booking(
    create_booking: UseCaseContract[CreateBookingCommand, BookingResult],
    phone_number_parser: PhoneNumberParserContract,
    call: LlmToolCall,
    context: AssistantToolContext,
    today: BusinessToday | None = None,
) -> AssistantToolOutcome:
    tool_input = CreateBookingToolInput.model_validate_json(call.input_json)
    past_date_error: AssistantToolOutcome | None = refuse_past_date(
        call, str(tool_input.date), today
    )
    if past_date_error is not None:
        return past_date_error

    result: BookingResult = create_booking.run(
        CreateBookingCommand(
            business_id=context.business_id,
            contact_id=context.contact_id,
            conversation_id=context.conversation_id,
            contact_name=given_contact_name(tool_input.name),
            contact_phone_number=resolve_phone(
                phone_number_parser, tool_input.phone, context
            ),
            service_reference=tool_input.service_id,
            resource_reference=tool_input.resource_id,
            resource_kind=tool_input.resource_type,
            date=tool_input.date,
            time=tool_input.time,
            guest_end_time=context.guest_end_time,
            duration_minutes=tool_input.duration_minutes,
            nights=tool_input.nights,
            party_size=tool_input.party_size,
            notes=given_booking_note(tool_input.notes),
            source_channel=context.channel,
            language=context.language,
            is_sandbox=context.is_sandbox,
            client_ip_address=context.client_ip_address,
            is_assistant_booking=True,
        )
    )
    saved = result.booking
    differs = (
        saved.date != tool_input.date
        or (tool_input.time is not None and saved.time != tool_input.time)
        or saved.party_size != tool_input.party_size
        or (
            tool_input.nights is not None
            and (
                date.fromisoformat(str(saved.end_date))
                - date.fromisoformat(str(saved.date))
            ).days
            != int(tool_input.nights)
        )
    )
    return AssistantToolOutcome(
        tool_name=call.tool_name,
        result=LlmToolResult(
            call_id=call.call_id,
            result_json=render_booking(result, today_text(today), needs_check=differs),
        ),
        booking_id=result.booking.id,
        confirmed_booking_id=None if differs else result.booking.id,
        saved_booking=result.booking,
    )


def run_cancel_booking(
    cancel_booking: UseCaseContract[CancelBookingCommand, BookingResult],
    phone_number_parser: PhoneNumberParserContract,
    call: LlmToolCall,
    context: AssistantToolContext,
    today: BusinessToday | None = None,
) -> AssistantToolOutcome:
    tool_input = CancelBookingToolInput.model_validate_json(call.input_json)
    result: BookingResult = cancel_booking.run(
        CancelBookingCommand(
            business_id=context.business_id,
            contact_id=context.contact_id,
            booking_id=tool_input.booking_id,
            contact_phone_number=require_verified_phone(
                phone_number_parser, tool_input.phone, context
            ),
            date=tool_input.date,
            source_channel=context.channel,
            language=context.language,
            is_sandbox=context.is_sandbox,
        )
    )
    return success_outcome(call, render_booking(result, today_text(today))).model_copy(
        update={"saved_booking": result.booking}
    )


def run_reschedule_booking(
    reschedule_booking: UseCaseContract[RescheduleBookingCommand, BookingResult],
    phone_number_parser: PhoneNumberParserContract,
    call: LlmToolCall,
    context: AssistantToolContext,
    today: BusinessToday | None = None,
) -> AssistantToolOutcome:
    tool_input = RescheduleBookingToolInput.model_validate_json(call.input_json)
    past_date_error: AssistantToolOutcome | None = refuse_past_date(
        call, str(tool_input.new_date), today
    )
    if past_date_error is not None:
        return past_date_error

    result: BookingResult = reschedule_booking.run(
        RescheduleBookingCommand(
            business_id=context.business_id,
            contact_id=context.contact_id,
            booking_id=tool_input.booking_id,
            contact_phone_number=require_verified_phone(
                phone_number_parser, tool_input.phone, context
            ),
            is_sandbox=context.is_sandbox,
            old_date=tool_input.old_date,
            new_date=tool_input.new_date,
            new_time=tool_input.new_time,
            source_channel=context.channel,
            language=context.language,
        )
    )
    differs = result.booking.date != tool_input.new_date or (
        tool_input.new_time is not None and result.booking.time != tool_input.new_time
    )
    return success_outcome(
        call, render_booking(result, today_text(today), needs_check=differs)
    ).model_copy(
        update={
            "confirmed_booking_id": None if differs else result.booking.id,
            "saved_booking": result.booking,
        }
    )


def run_list_my_bookings(
    list_my_bookings: UseCaseContract[CustomerBookingsQuery, CustomerBookingList],
    call: LlmToolCall,
    context: AssistantToolContext,
    today: BusinessToday | None = None,
) -> AssistantToolOutcome:
    """
    The customer's own bookings still to come: by the conversation's
    contact and the phone the channel proved, as cancel_booking finds them.
    """

    ListMyBookingsToolInput.model_validate_json(call.input_json)
    result: CustomerBookingList = list_my_bookings.run(
        CustomerBookingsQuery(
            business_id=context.business_id,
            contact_id=context.contact_id,
            verified_phone_number=context.verified_phone_number,
            is_sandbox=context.is_sandbox,
        )
    )
    return success_outcome(call, render_customer_bookings(result, today_text(today)))


def refuse_past_date(
    call: LlmToolCall,
    requested_date: str,
    today: BusinessToday | None,
) -> AssistantToolOutcome | None:
    """An error outcome for a date before today at the business, else None."""

    if today is None:
        return None

    message: str | None = describe_past_date(requested_date, today)
    if message is None:
        return None

    return error_outcome(call, message, today.text)


def today_text(today: BusinessToday | None) -> str | None:
    return None if today is None else today.text
