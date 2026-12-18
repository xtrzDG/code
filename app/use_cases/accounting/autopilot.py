from app.schemas.constants.accounting import (
    DecisionAction,
    DisputedField,
    DocumentReviewState,
)
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.accounting.decision_record import (
    action_of,
    apply_decision,
    business_day,
)
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.accounting.policy import is_strict, started
from app.use_cases.accounting.vendor_context import duplicate_or_memory
from app.utilities.accounting.decision import Decision, choice, decide
from app.utilities.accounting.normalization import vendor_key


def reassess(
    access: DocumentAccess,
    business: BusinessDocument,
    row: AccountingDocument,
    actor: UserId | None,
    *,
    answered: bool = False,
) -> AccountingDocument:
    now = access.clock.now_unix()
    strict = is_strict(started(access, business.id), now)
    if len(row.readings) != 2:
        empty = AccountingFields()
        duplicate, _ = duplicate_or_memory(access.repo, row, empty, strict=strict)
        row = row.model_copy(
            update={"duplicate_of": duplicate.id if duplicate else None}
        )
        choice_key = row.resolved.get(DisputedField.DUPLICATE)
        if duplicate and choice_key is None:
            blank = Reading(fields=empty)
            question = choice(DisputedField.DUPLICATE, blank, blank, duplicate=True)
            decision = Decision(
                empty, row.kind, DocumentReviewState.NEEDS_ONE_ANSWER, question
            )
        else:
            decision = Decision(
                empty,
                row.kind,
                DocumentReviewState.DUPLICATE
                if choice_key == "same"
                else DocumentReviewState.UNREADABLE,
            )
    else:
        left, right = row.readings
        today = business_day(business, now)
        preliminary = decide(
            left,
            right,
            today=today,
            strict=strict,
            duplicate=False,
            resolved=row.resolved,
            supplied_kind=row.kind,
        )
        duplicate, memory = duplicate_or_memory(
            access.repo, row, preliminary.fields, strict=strict
        )
        row = row.model_copy(
            update={
                "vendor_key": vendor_key(preliminary.fields.vendor),
                "duplicate_of": duplicate.id if duplicate else None,
            }
        )
        decision = decide(
            left,
            right,
            today=today,
            strict=strict,
            duplicate=duplicate is not None,
            resolved=row.resolved,
            memory=memory,
            supplied_kind=row.kind,
        )
    event = DecisionAction.ANSWERED if answered else action_of(decision.state)
    updated = apply_decision(
        row, decision, now, event, actor=actor if answered else None
    )
    access.repo.save(updated)
    access.record(business.id, AuditAction.UPDATE, actor, row.id)
    if row.replaces_document_id and decision.state in (
        DocumentReviewState.AUTO_ACCEPTED,
        DocumentReviewState.REVIEWED,
        DocumentReviewState.NEEDS_ONE_ANSWER,
    ):
        old = access.repo.get(business.id, row.replaces_document_id)
        if old and old.state is DocumentReviewState.UNREADABLE:
            superseded = Decision(old.fields, old.kind, DocumentReviewState.SUPERSEDED)
            access.repo.save(
                apply_decision(
                    old, superseded, now, DecisionAction.SUPERSEDED, actor=actor
                )
            )
            access.record(business.id, AuditAction.UPDATE, actor, old.id)
    return updated
