"""Prevent an explicit guest request from being silently substituted."""

from datetime import date, timedelta

from app.contracts.repositories.conversation_repositories import MessageRepoContract
from app.schemas.constants.assistants import AssistantToolName
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.dto.assistant_tools import (
    AssistantToolOutcome,
    CreateBookingToolInput,
    RescheduleBookingToolInput,
)
from app.schemas.dto.conversation_engine import PreparedTurn
from app.schemas.dto.conversations import LlmToolCall
from app.schemas.typings.bookings.constrained_strings import LocalTimeOfDay
from app.use_cases.conversations.replies.turn_progress import TurnProgress
from app.use_cases.conversations.tools.tool_outcomes import error_outcome
from app.utilities.bookings.guest_clock_interval import accepts_end, proposed_end
from app.utilities.bookings.guest_request import (
    GuestRequest,
    range_endpoints,
    read_guest_request,
)
from app.utilities.conversations.business_today import find_business_today

MISMATCH = (
    "No calendar change. The guest's stated details differ from the proposed "
    "booking. Ask again for date, time and party size. Do not retry this turn."
)
WRITES = {AssistantToolName.CREATE_BOOKING, AssistantToolName.RESCHEDULE_BOOKING}
# A distant, unrelated exchange must not constrain a new booking.
MAX_MESSAGES = 16
MAX_PAUSE_US = 30 * 60 * 1_000_000


def guest_constraints(
    turn: PreparedTurn,
    messages: MessageRepoContract,
    *,
    moving: bool,
    stay: bool,
) -> tuple[GuestRequest, GuestRequest | None]:
    """Keep the request through a name, phone or 'yes' in a later turn.

    Only customer-authored constraints count. A staff takeover or an
    already completed booking closes the preceding request. Interpret a
    relative date when it was said, including across local midnight.
    """

    history = messages.list_by_conversation(turn.business.id, turn.conversation.id)
    local = turn.tool_context.business_timezone
    latest = GuestRequest(set(), [], [], set())
    departure: GuestRequest | None = None
    previous = int(turn.received_at)
    for message in reversed(history[-MAX_MESSAGES:]):
        if previous - int(message.created_at) > MAX_PAUSE_US:
            break
        previous = int(message.created_at)
        if message.author is MessageAuthor.STAFF or any(
            call.tool_name in WRITES and not call.is_error
            for call in message.tool_calls
        ):
            break
        if message.author is not MessageAuthor.CUSTOMER:
            continue
        words = str(message.text)
        today = find_business_today(message.created_at, local).day if local else None
        endpoints = (
            range_endpoints(words, turn.reply_language, today)
            if moving or stay
            else None
        )
        if endpoints:
            start, end = endpoints
            request = end if moving else start
            if stay and not moving:
                if not latest.dates and not latest.weekdays:
                    departure = end
                request = GuestRequest(
                    start.weekdays,
                    start.dates,
                    start.times,
                    start.parties | end.parties,
                )
        else:
            request = read_guest_request(
                words, turn.reply_language, today, slot_interval=not moving and not stay
            )
        latest = latest.with_previous(request)
    # Voice notes and batched channel messages may have more text than the
    # last stored message. Their readable transcript is prepared by the server.
    if not history or history[-1].text != turn.customer_text:
        now = find_business_today(turn.received_at, local).day if local else None
        latest = read_guest_request(
            str(turn.customer_text),
            turn.reply_language,
            now,
            slot_interval=not moving and not stay,
        ).with_previous(latest)
    return latest, departure


def check_requested_slot(
    turn: PreparedTurn,
    progress: TurnProgress,
    call: LlmToolCall,
    messages: MessageRepoContract,
) -> tuple[AssistantToolOutcome | None, LocalTimeOfDay | None]:
    """Only existing tool handlers decide malformed, unavailable and past slots."""

    guest_end: LocalTimeOfDay | None = None
    if call.tool_name not in WRITES:
        return None, None
    if progress.requires_clarification or progress.disputed:
        return error_outcome(call, MISMATCH), None
    if call.tool_name is AssistantToolName.CREATE_BOOKING:
        try:
            create = CreateBookingToolInput.model_validate_json(call.input_json)
            start_day = date.fromisoformat(str(create.date))
        except ValueError:
            return None, None
        request, departure = guest_constraints(
            turn, messages, moving=False, stay=create.nights is not None
        )
        matches = (
            request.matches_day(str(create.date))
            and request.matches_clock(str(create.time) if create.time else None)
            and request.matches_party(int(create.party_size))
        )
        if request.end_times:
            guest_end = proposed_end(
                start_day,
                create.time,
                create.duration_minutes,
                turn.tool_context.business_timezone,
            )
            matches = (
                matches
                and bool(request.times)
                and accepts_end(guest_end, request.end_times)
            )
        if departure and create.nights is not None:
            try:
                last = start_day + timedelta(days=int(create.nights))
            except OverflowError:
                return error_outcome(call, "Departure date out of range."), None
            matches = matches and departure.matches_day(last.isoformat())
    else:
        try:
            move = RescheduleBookingToolInput.model_validate_json(call.input_json)
            date.fromisoformat(str(move.new_date))
        except ValueError:
            return None, None
        request, _ = guest_constraints(turn, messages, moving=True, stay=False)
        matches = request.matches_day(str(move.new_date)) and request.matches_clock(
            str(move.new_time) if move.new_time else None
        )

    if matches:
        return None, guest_end
    progress.requires_clarification = True
    return error_outcome(call, MISMATCH), None
