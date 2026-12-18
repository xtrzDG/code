from app.schemas.constants.accounting import (
    DecisionAction,
    DisputedField,
    DocumentReviewState,
)
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_decisions import DecisionEvent
from app.schemas.dto.accounting import AccountingDocumentView, AccountingItemRequest
from app.schemas.dto.accounting_autopilot import (
    AccountingAnswerRequest,
    AccountingHistory,
    AccountingRevisionRequest,
    HistoryItem,
)
from app.schemas.exceptions.application_errors import (
    ConflictError,
    ValidationFailedError,
)
from app.schemas.typings.accounting.constrained_strings import DocumentValue
from app.use_cases.accounting.autopilot import reassess
from app.use_cases.accounting.decision_record import apply_decision
from app.use_cases.accounting.document_access import (
    DocumentAccess,
    current_question,
    view,
)
from app.use_cases.accounting.review_accounting_document_use_case import check_revision
from app.use_cases.shared.storage_transaction import in_unit_of_work
from app.utilities.accounting.decision import Decision, choice
from app.utilities.accounting.normalization import FIELD_NAMES


class DocumentActions:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def answer(self, request: AccountingAnswerRequest) -> AccountingDocumentView:
        access = self._access
        business = access.owner(request)
        with access.write(business.id), in_unit_of_work(access.unit):
            row = access.get(business.id, request.document_id)
            check_revision(row, request.answer.expected_updated_at)
            question = current_question(row)
            if (
                row.state is not DocumentReviewState.NEEDS_ONE_ANSWER
                or question is None
            ):
                raise ConflictError("There is no pending document question.")
            if not any(opt.key == request.answer.choice for opt in question.options):
                raise ValidationFailedError(
                    "The choice is not available for this document."
                )
            resolved = {
                **row.resolved,
                question.field: DocumentValue(request.answer.choice),
            }
            return view(
                reassess(
                    access,
                    business,
                    row.model_copy(update={"resolved": resolved, "question": question}),
                    request.user_id,
                    answered=True,
                )
            )

    def undo(self, request: AccountingRevisionRequest) -> AccountingDocumentView:
        access = self._access
        business = access.owner(request)
        with access.write(business.id), in_unit_of_work(access.unit):
            row = access.get(business.id, request.document_id)
            check_revision(row, request.revision.expected_updated_at)
            if not view(row).can_undo or len(row.readings) != 2:
                raise ConflictError("There is no automatic acceptance to undo.")
            field = (
                DisputedField.TOTAL
                if row.fields.amount_minor is not None
                else DisputedField.DOCUMENT_DATE
            )
            question = choice(field, *row.readings)
            updated = apply_decision(
                row,
                Decision(
                    row.fields, row.kind, DocumentReviewState.NEEDS_ONE_ANSWER, question
                ),
                access.clock.now_unix(),
                DecisionAction.UNDONE,
                include=False,
                actor=request.user_id,
            )
            access.repo.save(updated)
            access.record(business.id, AuditAction.UPDATE, request.user_id, row.id)
            return view(updated)

    def history(self, request: AccountingItemRequest) -> AccountingHistory:
        access = self._access
        business = access.owner(request)
        row = access.get(business.id, request.document_id)
        access.record(business.id, AuditAction.VIEW, request.user_id, row.id)
        return AccountingHistory(items=[history_item(e) for e in reversed(row.history)])


def history_item(event: DecisionEvent) -> HistoryItem:
    fields = list(event.fields)
    if event.answered_field:
        answered = DocumentValue(
            FIELD_NAMES.get(event.answered_field, event.answered_field.value)
        )
        if answered not in fields:
            fields.append(answered)
    return HistoryItem(action=event.action, fields=fields, at=event.at)
