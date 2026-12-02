"""
The phone's counterpart of the chat's held-back handoffs
(`replies/tool_call_guards.py`). On a call no reply text is seen before a
tool runs, so whether the agent asked "Shall I pass you to a colleague?"
cannot be told; what can is every earlier tool call of the call, kept in
its feed. A calm handoff that may wait (the caller's own request for a
person, an unknown answer, a non-standard request; urgency low or normal)
is held back once a call:

- an unknown answer or a non-standard request while the free times of the
  call's latest check_availability stand: those times are the answer;
- the caller's request for a person: the agent is reminded that it hands
  off only when the caller asked for a person or said yes, and calls
  again when they did.

The first real call ended with "Customer asked for a person" after a
booking nobody asked a person for. A second handoff of the call always
runs, as does any handoff after a booking tool of the call returned an
error, and a complaint, an emergency, a sensitive topic, a case of the
business, a VIP guest or a high urgency (a booking system that did not
answer in time is handed off with urgency high).
"""

from app.contracts.repositories.conversation_repositories import MessageRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.assistants import AssistantToolName
from app.schemas.domain.conversations import ToolCallRecord
from app.schemas.dto.assistant_tools import (
    AssistantToolContext,
    AssistantToolInvocation,
    AssistantToolOutcome,
    HandoffToHumanToolInput,
)
from app.use_cases.conversations.replies.tool_call_guards import (
    CALM_URGENCIES,
    UNDRIVEN_REASONS,
    WAITING_REASONS,
    has_booking_refusal,
    has_free_times,
    read_handoff,
)
from app.use_cases.conversations.tools.tool_outcomes import error_outcome

FREE_TIMES_ON_THE_CALL: str = (
    "Not run: check_availability returned free times on this call. Offer those "
    "times to the caller; hand off only if the caller asks for a person."
)
PERSON_NOT_ASKED_FOR: str = (
    "Not run: on a call, hand off with reason customer_request only when the "
    "caller asked for a person or said yes to your offer of one. If they did, "
    "call handoff_to_human again now; otherwise keep helping them yourself."
)
# The tools whose latest call says whether the call's free times stand: a
# booking or a waitlist place made since then used them up.
SCHEDULE_TOOLS: frozenset[AssistantToolName] = frozenset(
    {
        AssistantToolName.CHECK_AVAILABILITY,
        AssistantToolName.CREATE_BOOKING,
        AssistantToolName.JOIN_WAITLIST,
    }
)


class HoldBackPhoneHandoffUseCase(
    UseCaseContract[AssistantToolInvocation, AssistantToolOutcome | None]
):
    """
    The error result of a voice agent's handoff held back (see the module),
    None to run the call. Reads the call's feed only for a handoff.
    """

    def __init__(self, message_repo: MessageRepoContract) -> None:
        self._message_repo: MessageRepoContract = message_repo

    def run(self, input_data: AssistantToolInvocation) -> AssistantToolOutcome | None:
        call = input_data.call
        if call.tool_name is not AssistantToolName.HANDOFF_TO_HUMAN:
            return None

        handoff: HandoffToHumanToolInput | None = read_handoff(call)
        if (
            handoff is None
            or handoff.urgency not in CALM_URGENCIES
            or handoff.reason not in WAITING_REASONS
        ):
            return None

        records: list[ToolCallRecord] = self._call_tool_records(input_data.context)
        if has_booking_refusal(records) or any(
            record.tool_name is AssistantToolName.HANDOFF_TO_HUMAN for record in records
        ):
            return None

        if handoff.reason in UNDRIVEN_REASONS:
            return (
                error_outcome(call, FREE_TIMES_ON_THE_CALL)
                if free_times_stand(records)
                else None
            )

        # The caller's own request for a person (WAITING_REASONS' last one).
        return error_outcome(call, PERSON_NOT_ASKED_FOR)

    def _call_tool_records(self, context: AssistantToolContext) -> list[ToolCallRecord]:
        """Every tool call of the call so far, in the order they ran."""

        return [
            record
            for message in self._message_repo.list_by_conversation(
                context.business_id, context.conversation_id
            )
            for record in message.tool_calls
        ]


def free_times_stand(records: list[ToolCallRecord]) -> bool:
    """Whether the call's latest schedule tool returned free times."""

    latest: list[ToolCallRecord] = [
        record for record in records if record.tool_name in SCHEDULE_TOOLS
    ][-1:]
    return has_free_times(latest)
