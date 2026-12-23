from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

from base_pydantic_schemas import ImmutableDTO
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import DecisionAction, DocumentReviewState
from app.schemas.domain.accounting_decisions import DecisionEvent
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.typings.accounting.constrained_strings import (
    AccountingMonth,
    DocumentValue,
)
from app.schemas.typings.accounting.integers import AccountingDocumentCount as Count
from app.schemas.typings.accounting.integers import DocumentPriority
from app.schemas.typings.users.prefixed_id import UserId
from app.utilities.accounting.decision import Decision
from app.utilities.accounting.normalization import FIELD_NAMES

ACCEPTED = (DocumentReviewState.AUTO_ACCEPTED, DocumentReviewState.REVIEWED)


def business_day(business: BusinessDocument, stamp: Microseconds) -> date:
    return (
        datetime.fromtimestamp(int(stamp) / 1_000_000, UTC)
        .astimezone(ZoneInfo(str(business.timezone)))
        .date()
    )


def changed(before: ImmutableDTO, after: ImmutableDTO) -> list[DocumentValue]:
    old = before.model_dump()
    return [DocumentValue(k) for k, v in after.model_dump().items() if old.get(k) != v]


def apply_decision(
    row: AccountingDocument,
    decision: Decision,
    stamp: Microseconds,
    action: DecisionAction,
    *,
    include: bool = True,
    actor: UserId | None = None,
) -> AccountingDocument:
    now = Microseconds(max(int(stamp), int(row.updated_at) + 1))
    fields = decision.fields
    verified = decision.state in ACCEPTED
    count = (
        verified
        and include
        and fields.amount_minor is not None
        and fields.document_date is not None
        and fields.currency is not None
    )
    changes = changed(row.fields, fields)
    if row.kind != decision.kind:
        changes.append(DocumentValue("kind"))
    if bool(row.include_in_spend) != bool(count):
        changes.append(DocumentValue("include_in_spend"))
    answered = (
        row.question.field
        if row.question and action is DecisionAction.ANSWERED
        else None
    )
    event = DecisionEvent(
        action=action,
        fields=changes,
        at=now,
        before=row.fields,
        after=fields,
        actor_id=actor,
        state=decision.state,
        kind=decision.kind,
        include_in_spend=count,
        answered_field=answered,
        answer=row.resolved.get(answered) if answered else None,
    )
    updates: dict[str, object] = {
        "fields": fields,
        "kind": decision.kind,
        "state": decision.state,
        "updated_at": now,
        "include_in_spend": count,
        "month": AccountingMonth(fields.document_date.strftime("%Y-%m"))
        if fields.document_date
        else None,
        "spend_currency": fields.currency if count else None,
        "spend_category": fields.category if count else None,
        "spend_amount": fields.amount_minor if count else None,
        "question": decision.question,
        "priority": DocumentPriority(
            0
            if decision.question
            else 1
            if decision.state
            in (
                DocumentReviewState.UNREADABLE,
                DocumentReviewState.EXTRACTION_UNAVAILABLE,
            )
            else 2
        ),
        "history": [*row.history, event],
        "reviewed_at": now if verified else None,
    }
    if decision.state is DocumentReviewState.AUTO_ACCEPTED and row.auto_fields is None:
        updates.update(auto_fields=fields, auto_kind=decision.kind)
    if action is DecisionAction.CORRECTED:
        updates["owner_confirmed"] = True
        if row.auto_fields:
            previous = row.auto_fields.model_dump()
            reference = fields.model_dump()
            verified_names = [k for k, v in previous.items() if v is not None]
            updates["audited_fields"] = Count(len(verified_names) + 1)
            updates["correct_fields"] = Count(
                sum(previous[k] == reference[k] for k in verified_names)
                + int(row.auto_kind == decision.kind)
            )
    if action is DecisionAction.ANSWERED and verified:
        updates["owner_confirmed"] = True
        if row.auto_fields and answered is not None and answered in FIELD_NAMES:
            # A one-tap answer labels only the field the owner saw.
            attribute = FIELD_NAMES[answered]
            updates["audited_fields"] = Count(1)
            updates["correct_fields"] = Count(
                int(getattr(row.auto_fields, attribute) == getattr(fields, attribute))
            )
    return row.model_copy(update=updates)


def action_of(state: DocumentReviewState) -> DecisionAction:
    return {
        DocumentReviewState.AUTO_ACCEPTED: DecisionAction.AUTO_ACCEPTED,
        DocumentReviewState.NEEDS_ONE_ANSWER: DecisionAction.QUESTION,
        DocumentReviewState.UNREADABLE: DecisionAction.UNREADABLE,
        DocumentReviewState.DUPLICATE: DecisionAction.DUPLICATE,
        DocumentReviewState.REVIEWED: DecisionAction.ANSWERED,
    }[state]
