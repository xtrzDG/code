"""What one reply turn produced so far, and the reply it becomes."""

from dataclasses import dataclass, field

from app.schemas.constants.bookings import BookingStatus
from app.schemas.constants.conversation_engine import ReplyFailureKind
from app.schemas.constants.conversations import ReplyGuardVerdict
from app.schemas.constants.reply_safety import ReplyGuardReason
from app.schemas.domain.conversations import (
    ClaimFinding,
    LlmTurnDocument,
    ToolCallRecord,
)
from app.schemas.domain.reply_choices import ReplyChoices
from app.schemas.dto.assistant_tools import AssistantToolOutcome
from app.schemas.dto.bookings import BookingView
from app.schemas.dto.conversation_engine import GeneratedReply, PreparedTurn
from app.schemas.dto.conversations import LlmResponse, LlmToolCall
from app.schemas.dto.deposits.deposit_amounts import IssuedDepositLine
from app.schemas.dto.reply_safety import VerifierUsage
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.schemas.typings.bookings.prefixed_id import BookingId, LeadId
from app.schemas.typings.conversations.constrained_integers import (
    LlmRoundCount,
    LlmTokenCount,
)
from app.schemas.typings.conversations.strings import (
    LlmProviderPayload,
    MessageText,
    UnverifiedReplyValue,
)
from app.schemas.typings.handoffs.prefixed_id import HandoffId
from app.utilities.bookings.guest_receipt import ask_again, booking_receipt


@dataclass
class TurnProgress:
    """
    What one turn produced so far (mutable technical state of the loop).

    `transcript` is replayed verbatim to the version's model;
    `canonical_transcript` is the same turns in the provider-neutral form,
    sent to a fallback model of another provider. `fallback_model_id` is
    the fallback that answered the latest round, if one did.
    """

    transcript: list[LlmProviderPayload]
    canonical_transcript: list[LlmProviderPayload]
    next_sequence_number: int
    tool_calls: list[ToolCallRecord] = field(default_factory=list[ToolCallRecord])
    tool_results: list[str] = field(default_factory=list[str])
    created_booking_ids: list[BookingId] = field(default_factory=list[BookingId])
    created_lead_ids: list[LeadId] = field(default_factory=list[LeadId])
    created_handoff_ids: list[HandoffId] = field(default_factory=list[HandoffId])
    input_tokens: int = 0
    output_tokens: int = 0
    rounds_used: int = 0
    fallback_model_id: LlmModelId | None = None
    is_fallback_model: bool = False
    # The options offer_choices put under the reply (the latest call wins).
    choices: ReplyChoices | None = None
    # The payment lines send_payment_link put under the reply (one each).
    deposit_lines: list[IssuedDepositLine] = field(
        default_factory=list[IssuedDepositLine]
    )
    # Rounds in which a call repeated too often was refused (`turn_budget`).
    repeat_rounds: int = 0
    requires_clarification: bool = False
    disputed: set[BookingId] = field(default_factory=set[BookingId])
    saved_bookings: dict[BookingId, BookingView] = field(
        default_factory=dict[BookingId, BookingView]
    )


def start_progress(stored_turns: list[LlmTurnDocument]) -> TurnProgress:
    """The progress of a turn that continues the stored transcript."""

    return TurnProgress(
        transcript=[turn.payload for turn in stored_turns],
        canonical_transcript=[
            turn.payload if turn.canonical_payload is None else turn.canonical_payload
            for turn in stored_turns
        ],
        next_sequence_number=(
            0 if not stored_turns else int(stored_turns[-1].sequence_number) + 1
        ),
    )


def record_response(progress: TurnProgress, response: LlmResponse) -> None:
    """One more model call: its tokens, and which model answered it."""

    progress.rounds_used += 1
    progress.input_tokens += int(response.input_tokens)
    progress.output_tokens += int(response.output_tokens)
    progress.fallback_model_id = response.fallback_model_id
    if response.fallback_model_id is not None:
        progress.is_fallback_model = True


def record_tool_outcome(
    progress: TurnProgress,
    call: LlmToolCall,
    outcome: AssistantToolOutcome,
) -> None:
    """
    The call, its result (evidence when it succeeded) and what it created;
    offered options are kept for the reply, and their result is no evidence
    (the guard checks the options themselves); a deposit's payment line is
    kept for the reply once (sent again, it replaces itself).
    """

    progress.tool_calls.append(
        ToolCallRecord(
            tool_name=outcome.tool_name,
            input_json=call.input_json,
            result_json=outcome.result.result_json,
            is_error=outcome.result.is_error,
        )
    )
    if outcome.choices is not None:
        progress.choices = outcome.choices
    elif not outcome.result.is_error:
        progress.tool_results.append(str(outcome.result.result_json))

    if outcome.deposit_line is not None:
        progress.deposit_lines = [
            *(
                line
                for line in progress.deposit_lines
                if line.request_id != outcome.deposit_line.request_id
            ),
            outcome.deposit_line,
        ]

    if outcome.saved_booking is not None:
        saved = outcome.saved_booking
        progress.disputed.discard(saved.id)
        if saved.status is BookingStatus.CANCELLED:
            progress.saved_bookings.pop(saved.id, None)
        else:
            progress.saved_bookings[saved.id] = saved
            if outcome.confirmed_booking_id is None:
                progress.disputed.add(saved.id)

    if outcome.booking_id is not None:
        progress.created_booking_ids.append(outcome.booking_id)

    if outcome.lead_id is not None:
        progress.created_lead_ids.append(outcome.lead_id)

    if outcome.handoff_id is not None:
        progress.created_handoff_ids.append(outcome.handoff_id)


def reservation_lines(turn: PreparedTurn, progress: TurnProgress) -> list[MessageText]:
    """Server-authored facts survive a failed model turn, like deposit links."""
    lines = [
        booking_receipt(
            row,
            turn.reply_language,
            business_country=turn.business.country_code,
            needs_check=row.id in progress.disputed,
        )
        for row in progress.saved_bookings.values()
    ]
    if progress.requires_clarification:
        lines.append(ask_again(turn.reply_language))
    return lines


def build_reply(
    turn: PreparedTurn,
    progress: TurnProgress,
    *,
    text: MessageText | None = None,
    failure: ReplyFailureKind | None = None,
    guard_verdict: ReplyGuardVerdict = ReplyGuardVerdict.CLEAN,
    unverified_values: list[UnverifiedReplyValue] | None = None,
    guard_reasons: list[ReplyGuardReason] | None = None,
    claim_findings: list[ClaimFinding] | None = None,
    verifier_usage: list[VerifierUsage] | None = None,
) -> GeneratedReply:
    """
    The turn's reply; its model is the one that answered the last round
    (the version's, or the fallback that stood in for it). A reply without
    text (a failure) keeps the payment lines the turn issued, for the
    engine to send under its handoff text.
    """

    return GeneratedReply(
        text=text,
        failure=failure,
        guard_verdict=guard_verdict,
        guard_reasons=[] if guard_reasons is None else guard_reasons,
        unverified_values=[] if unverified_values is None else unverified_values,
        claim_findings=[] if claim_findings is None else claim_findings,
        verifier_usage=[] if verifier_usage is None else verifier_usage,
        tool_calls=list(progress.tool_calls),
        created_booking_ids=list(progress.created_booking_ids),
        created_lead_ids=list(progress.created_lead_ids),
        created_handoff_ids=list(progress.created_handoff_ids),
        model_id=(
            turn.version.model_id
            if progress.fallback_model_id is None
            else progress.fallback_model_id
        ),
        input_tokens=LlmTokenCount(progress.input_tokens),
        output_tokens=LlmTokenCount(progress.output_tokens),
        llm_round_count=LlmRoundCount(progress.rounds_used),
        is_fallback_model=progress.is_fallback_model,
        choices=None if text is None else progress.choices,
        reservation_lines=reservation_lines(turn, progress) if text is None else [],
        payment_lines=(
            [line.line for line in progress.deposit_lines] if text is None else []
        ),
    )
