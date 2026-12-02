"""
Tool calls of one model response the engine holds back before they run
(each gets an error result the model can act on, as every call needs one):

- a second create_booking of the same response: one booking a response,
  so a single answer cannot book a list of names;
- a handoff the customer did not drive (an unknown answer, a non-standard
  request or a case of the business, urgency low or normal) in a turn
  whose check_availability returned free times: those times are the
  answer, and a colleague only when the customer asks for one;
- a handoff the customer did not drive made in a response that asks the
  customer a question ("Shall I pass you to a colleague?"): the offer
  waits for the customer's yes.

A customer's own request for a person, a complaint, an emergency or a
high urgency always runs.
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
# Handoffs the assistant decides on its own, which may wait.
UNDRIVEN_REASONS: frozenset[HandoffReason] = frozenset(
    {
        HandoffReason.UNKNOWN_ANSWER,
        HandoffReason.NON_STANDARD_REQUEST,
        HandoffReason.PROFILE_RULE,
    }
)
# Handoffs that never wait for a question to be answered.
PRESSING_REASONS: frozenset[HandoffReason] = frozenset(
    {HandoffReason.COMPLAINT, HandoffReason.EMERGENCY}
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

    if call.tool_name is not AssistantToolName.HANDOFF_TO_HUMAN:
        return None

    handoff: HandoffToHumanToolInput | None = read_handoff(call)
    if handoff is None or handoff.urgency not in CALM_URGENCIES:
        return None

    if handoff.reason in UNDRIVEN_REASONS and has_free_times(progress.tool_calls):
        return error_outcome(call, FREE_TIMES_BEFORE_HANDOFF)

    if handoff.reason not in PRESSING_REASONS and asks_a_question(response_text):
        return error_outcome(call, OFFERED_HANDOFF)

    return None


def read_handoff(call: LlmToolCall) -> HandoffToHumanToolInput | None:
    """The handoff's input; None when invalid (the tool reports that)."""

    try:
        return HandoffToHumanToolInput.model_validate_json(call.input_json)
    except ValidationError:
        return None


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
