"""
The reply of a turn after the guard's review: clean, rewritten, trimmed of
the claims the rewrite still could not back, or handed over.
"""

import re

from app.schemas.constants.conversations import ReplyGuardVerdict
from app.schemas.constants.reply_safety import ReplyGuardReason
from app.schemas.dto.conversation_engine import GeneratedReply, PreparedTurn
from app.schemas.typings.conversations.strings import MessageText
from app.use_cases.conversations.replies.reply_review import ReplyReview
from app.use_cases.conversations.replies.turn_progress import (
    TurnProgress,
    build_reply,
    reservation_lines,
)
from app.utilities.conversations.guard_rewrite_note import build_guard_rewrite_note
from app.utilities.deposits.payment_line_joining import with_payment_lines


def clean_reply(
    turn: PreparedTurn, progress: TurnProgress, text: MessageText, review: ReplyReview
) -> GeneratedReply:
    """A reply the guard let through; its checked claims are kept."""

    return build_reply(
        turn,
        progress,
        text=with_deposit_lines(guest_answer(turn, progress, text), progress),
        claim_findings=list(review.claim_findings),
        verifier_usage=list(review.verifier_usage),
    )


def rewritten_reply(
    turn: PreparedTurn,
    progress: TurnProgress,
    text: MessageText,
    first: ReplyReview,
    second: ReplyReview,
) -> GeneratedReply:
    """
    The rewritten reply, with what the guard found in the first one (the
    values, claims and reasons that made it ask for the rewrite).
    """

    return build_reply(
        turn,
        progress,
        text=with_deposit_lines(guest_answer(turn, progress, text), progress),
        guard_verdict=ReplyGuardVerdict.REWRITTEN,
        guard_reasons=first.reasons,
        unverified_values=first.flagged_values,
        claim_findings=list(first.claim_findings),
        verifier_usage=[*first.verifier_usage, *second.verifier_usage],
    )


def rewrite_request(first: ReplyReview) -> MessageText:
    """The platform's one request to rewrite what the first review found."""

    return MessageText(
        build_guard_rewrite_note(
            [str(value) for value in first.unverified_values],
            [
                str(finding.claim)
                for finding in first.unsupported_claims
                if str(finding.claim) not in first.booking_claims
            ],
            first.withheld_details,
            [str(link) for link in first.foreign_links],
            quotes_team_note=bool(first.quoted_notes),
            booking_claims=first.booking_claims,
        )
    )


# A reply left with fewer letters than this after the trim says nothing.
MIN_TRIMMED_LETTERS: int = 12
LETTER_PATTERN: re.Pattern[str] = re.compile(r"[^\W\d_]")


def trimmed_reply(
    turn: PreparedTurn,
    progress: TurnProgress,
    text: MessageText,
    first: ReplyReview,
    second: ReplyReview,
) -> GeneratedReply | None:
    """
    The rewrite without the policy or availability sentences the verifier
    still could not back, when they are all the guard found and the rest
    still says something; None to hand over instead (a booking said to be
    done, an invented value or another person's details are never cut out:
    those always go to a colleague).
    """

    if second.reasons != [ReplyGuardReason.UNSUPPORTED_CLAIMS] or (
        second.booking_claims
    ):
        return None

    rest: str = str(text)
    for finding in second.unsupported_claims:
        claim: str = str(finding.claim)
        if claim not in rest:
            return None

        rest = rest.replace(claim, " ")

    trimmed: str = re.sub(r"[ \t]+", " ", rest).strip()
    if len(LETTER_PATTERN.findall(trimmed)) < MIN_TRIMMED_LETTERS:
        return None

    return build_reply(
        turn,
        progress,
        text=with_deposit_lines(
            guest_answer(turn, progress, MessageText(trimmed)), progress
        ),
        guard_verdict=ReplyGuardVerdict.REWRITTEN,
        guard_reasons=first.reasons,
        unverified_values=first.flagged_values,
        claim_findings=[*first.claim_findings, *second.unsupported_claims],
        verifier_usage=[*first.verifier_usage, *second.verifier_usage],
    )


def handed_off_reply(
    turn: PreparedTurn,
    progress: TurnProgress,
    first: ReplyReview,
    second: ReplyReview | None,
) -> GeneratedReply:
    """
    No reply: the rewrite failed or still had what the guard holds back.
    What the last review found decides the failure (another person's
    contact details first, then values, then claims). A payment line the
    turn issued still goes to the customer, under the handoff text.
    """

    final: ReplyReview = first if second is None else second
    return build_reply(
        turn,
        progress,
        failure=final.failure,
        guard_verdict=ReplyGuardVerdict.HANDED_OFF,
        guard_reasons=final.reasons,
        unverified_values=final.flagged_values,
        claim_findings=list(final.claim_findings),
        verifier_usage=[
            *first.verifier_usage,
            *([] if second is None else second.verifier_usage),
        ],
    )


def with_deposit_lines(text: MessageText, progress: TurnProgress) -> MessageText:
    """
    The reply the customer reads: the assistant's words, then each payment
    line send_payment_link issued, as the server wrote it (the model can
    change neither its amount nor its link). A handed-off turn carries its
    lines too (`build_reply`), under the engine's handoff text.
    """

    return with_payment_lines(text, [line.line for line in progress.deposit_lines])


def guest_answer(
    turn: PreparedTurn, progress: TurnProgress, text: MessageText
) -> MessageText:
    """Use server facts after review and before appending issued payment links."""

    receipts = reservation_lines(turn, progress)
    if not receipts:
        return text
    if not (progress.disputed or progress.requires_clarification) and (
        progress.created_handoff_ids or progress.choices is not None
    ):
        receipts.append(text)
    return MessageText("\n".join(str(line) for line in receipts))
