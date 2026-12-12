"""
What the voice agent hears when a tool did not answer in time, and the
timing line every voice tool call leaves in the log.

A tool past its deadline may still finish in its own thread, so its
result is unknown, and what the agent hears depends on the tool:

- a lookup is simply tried once more;
- a booking, a waitlist place, a lead or a link is never repeated (it may
  have gone through): the caller is told the system is slow and a
  colleague checks, and the handoff that makes it true says what happened
  (urgency high, reason unknown_answer), never that the caller asked;
- the handoff itself is not repeated either (staff may already have it);
- a note or a wish of the call (no recording, the transcript, an
  unanswered question, choices) is not confirmed and starts no handoff:
  nobody asked for a person.
"""

import logging
import time
from enum import StrEnum

from app.schemas.constants.assistants import AssistantToolName
from app.utilities.observability.log_formatting import log_fields

LOGGER: logging.Logger = logging.getLogger(__name__)
# Tools that only read: one more try is harmless.
LOOKUP_TOOLS: frozenset[AssistantToolName] = frozenset(
    {
        AssistantToolName.SEARCH_KNOWLEDGE,
        AssistantToolName.GET_PRICE,
        AssistantToolName.CHECK_AVAILABILITY,
        AssistantToolName.LIST_MY_BOOKINGS,
    }
)
# Tools that book, send or change something for the caller: a colleague
# checks whether it went through.
WRITE_TOOLS: frozenset[AssistantToolName] = frozenset(
    {
        AssistantToolName.CREATE_BOOKING,
        AssistantToolName.CANCEL_BOOKING,
        AssistantToolName.RESCHEDULE_BOOKING,
        AssistantToolName.JOIN_WAITLIST,
        AssistantToolName.CREATE_LEAD,
        AssistantToolName.SEND_LINK,
        AssistantToolName.SEND_PAYMENT_LINK,
    }
)
LOOKUP_TIMEOUT_MESSAGE: str = (
    "The system did not answer in time. Tell the caller it is a little slow "
    "right now and try this tool once more; if it fails again, offer to pass "
    "the request to a colleague and wait for their yes."
)
WRITE_TIMEOUT_MESSAGE: str = (
    "No answer in time: it is unknown whether this went through. Do not confirm "
    "it or call this tool again. Tell the caller the system is slow and a "
    "colleague will check and get back to them, then call handoff_to_human "
    "(reason unknown_answer, urgency high)."
)
HANDOFF_TIMEOUT_MESSAGE: str = (
    "No answer in time: staff may already have this request. Do not call this "
    "tool again. Tell the caller a colleague will get back to them."
)
NOTE_TIMEOUT_MESSAGE: str = (
    "No answer in time: it is unknown whether this went through. Do not "
    "confirm it or call this tool again, and do not hand off for it; tell the "
    "caller you could not confirm it and go on helping them."
)


class VoiceToolOutcome(StrEnum):
    """How a voice tool request ended, as its timing line says."""

    ANSWERED = "answered"
    TOOL_ERROR = "tool_error"
    REFUSED = "refused"
    TIMED_OUT = "timed_out"
    FAILED = "failed"


def timeout_message(tool_name: AssistantToolName) -> str:
    """The error result of a tool past its deadline (see the module)."""

    if tool_name in LOOKUP_TOOLS:
        return LOOKUP_TIMEOUT_MESSAGE

    if tool_name in WRITE_TOOLS:
        return WRITE_TIMEOUT_MESSAGE

    if tool_name is AssistantToolName.HANDOFF_TO_HUMAN:
        return HANDOFF_TIMEOUT_MESSAGE

    return NOTE_TIMEOUT_MESSAGE


def log_voice_tool_timing(
    tool_name: AssistantToolName, started: float, outcome: VoiceToolOutcome
) -> None:
    """
    One line per voice tool request: the tool, how long the agent waited
    for its answer (`started` is a `time.perf_counter()` reading) and how
    it ended. No arguments and nothing about the caller.
    """

    LOGGER.info(
        "Voice tool answered",
        extra=log_fields(
            voice_tool=tool_name.value,
            duration_ms=round((time.perf_counter() - started) * 1000),
            outcome=outcome.value,
        ),
    )
