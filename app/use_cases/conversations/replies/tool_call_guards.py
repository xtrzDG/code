"""
Tool calls of one model response the engine holds back before they run
(each gets an error result the model can act on, as every call needs one):

- a second create_booking of the same response: one booking a response,
  so a single answer cannot book a list of names;
- a second offer_choices of the same response, or one repeating the
  options already shown with the reply: one set of options a reply (a
  later, different set in another round still replaces them);
- a handoff the assistant decides on alone (an unknown answer or a
  non-standard request, urgency low or normal) in a turn whose
  check_availability returned free times: those times are the answer, and
  a colleague only when the customer asks for one;
- a calm handoff that may wait (the customer's own request for a person,
  an unknown answer, a non-standard request) made in a response that asks
  the customer a question ("Shall I pass you to a colleague?"): the offer
  waits for the customer's yes, and a customer who did ask for a person is
  handed off when the model calls again without asking.

A complaint, an emergency, a sensitive topic, a case of the business
(profile_rule), a VIP guest or a high urgency always runs, as does any
handoff after a booking tool of the turn returned an error (its refusal
tells the model to pass the request on: a cap, a large party, one booking
a response).
"""

import json
from collections.abc import Sequence
from typing import cast

from pydantic import ValidationError

from app.schemas.constants.assistants import AssistantToolName
from app.schemas.constants.handoffs import HandoffReason, HandoffUrgency
from app.schemas.domain.conversations import ToolCallRecord
from app.schemas.dto.assistant_tools import (
    AssistantToolOutcome,
    HandoffToHumanToolInput,
    OfferChoicesToolInput,
)
from app.schemas.dto.conversations import LlmToolCall
from app.schemas.typings.conversations.strings import MessageText
from app.use_cases.conversations.replies.turn_progress import TurnProgress
from app.use_cases.conversations.tools.tool_outcomes import error_outcome

ONE_BOOKING_PER_RESPONSE: str = (
    "Not run: one response makes at most one booking. Book for the customer "
    "you are talking to, one booking after their confirmation; pass a request "
    "for several bookings to a colleague."
)
ONE_CHOICE_SET_PER_REPLY: str = (
    "Not run: these options are already shown with your reply. Do not offer "
    "them again; write the reply now."
)
FREE_TIMES_BEFORE_HANDOFF: str = (
    "Not run: check_availability returned free times in this turn. Offer "
    "those times to the customer; hand off only if the customer asks for a "
    "person."
)
OFFERED_HANDOFF: str = (
    "Not run: your reply asks the customer a question. If the customer asked "
    "for a person, call handoff_to_human again without asking; otherwise wait "
    "for their answer and call it only after they say yes."
)
# Handoffs the assistant decides on alone: free times answer them first.
UNDRIVEN_REASONS: frozenset[HandoffReason] = frozenset(
    {HandoffReason.UNKNOWN_ANSWER, HandoffReason.NON_STANDARD_REQUEST}
)
# Handoffs that may wait for the answer to the response's own question.
WAITING_REASONS: frozenset[HandoffReason] = frozenset(
    {HandoffReason.CUSTOMER_REQUEST, *UNDRIVEN_REASONS}
)
# Tools whose refusal may tell the model to pass the request on.
BOOKING_TOOLS: frozenset[AssistantToolName] = frozenset(
    {
        AssistantToolName.CHECK_AVAILABILITY,
        AssistantToolName.CREATE_BOOKING,
        AssistantToolName.RESCHEDULE_BOOKING,
        AssistantToolName.CANCEL_BOOKING,
        AssistantToolName.JOIN_WAITLIST,
    }
)
CALM_URGENCIES: frozenset[HandoffUrgency] = frozenset(
    {HandoffUrgency.LOW, HandoffUrgency.NORMAL}
)
QUESTION_MARKS: str = "?？؟"


def held_back_call_outcome(
    progress: TurnProgress,
    call: LlmToolCall,
    earlier_calls: Sequence[LlmToolCall],
    response_text: MessageText | None,
) -> AssistantToolOutcome | None:
    """
    The error result of a call held back (see the module); None to run it.
    `earlier_calls` are the calls before it in the same response.
    """

    if call.tool_name is AssistantToolName.CREATE_BOOKING and any(
        earlier.tool_name is AssistantToolName.CREATE_BOOKING
        for earlier in earlier_calls
    ):
        return error_outcome(call, ONE_BOOKING_PER_RESPONSE)

    if call.tool_name is AssistantToolName.OFFER_CHOICES and repeats_choices(
        progress, call, earlier_calls
    ):
        return error_outcome(call, ONE_CHOICE_SET_PER_REPLY)

    if call.tool_name is not AssistantToolName.HANDOFF_TO_HUMAN:
        return None

    handoff: HandoffToHumanToolInput | None = read_handoff(call)
    if (
        handoff is None
        or handoff.urgency not in CALM_URGENCIES
        or handoff.reason not in WAITING_REASONS
        or has_booking_refusal(progress.tool_calls)
    ):
        return None

    if handoff.reason in UNDRIVEN_REASONS and has_free_times(progress.tool_calls):
        return error_outcome(call, FREE_TIMES_BEFORE_HANDOFF)

    if asks_a_question(response_text):
        return error_outcome(call, OFFERED_HANDOFF)

    return None


def repeats_choices(
    progress: TurnProgress, call: LlmToolCall, earlier_calls: Sequence[LlmToolCall]
) -> bool:
    """
    Whether options were offered earlier in the same response, or the call
    offers again the very options the reply already shows (an invalid
    input is left to the tool, which reports it).
    """

    if any(
        earlier.tool_name is AssistantToolName.OFFER_CHOICES
        for earlier in earlier_calls
    ):
        return True

    if progress.choices is None:
        return False

    try:
        offer = OfferChoicesToolInput.model_validate_json(call.input_json)
    except ValidationError:
        return False

    shown: list[str] = [
        str(progress.choices.prompt),
        *map(str, progress.choices.options),
    ]
    return shown == [str(offer.prompt_text), *map(str, offer.options)]


def read_handoff(call: LlmToolCall) -> HandoffToHumanToolInput | None:
    """The handoff's input; None when invalid (the tool reports that)."""

    try:
        return HandoffToHumanToolInput.model_validate_json(call.input_json)
    except ValidationError:
        return None


def has_booking_refusal(tool_calls: Sequence[ToolCallRecord]) -> bool:
    """Whether a booking tool of the turn returned an error (see the module)."""

    return any(
        record.is_error and record.tool_name in BOOKING_TOOLS for record in tool_calls
    )


def has_free_times(tool_calls: Sequence[ToolCallRecord]) -> bool:
    """Whether a check_availability of the turn returned a free time."""

    return any(
        record.tool_name is AssistantToolName.CHECK_AVAILABILITY
        and not record.is_error
        and has_slots(str(record.result_json))
        for record in tool_calls
    )


def has_slots(result_json: str) -> bool:
    try:
        payload: object = json.loads(result_json)
    except ValueError:
        return False

    if not isinstance(payload, dict):
        return False

    slots: object = cast(dict[str, object], payload).get("slots")
    return bool(slots)


def asks_a_question(text: MessageText | None) -> bool:
    """Whether the text a response wrote with its calls ends with a question."""

    stripped: str = "" if text is None else str(text).rstrip()
    return bool(stripped) and stripped[-1] in QUESTION_MARKS
