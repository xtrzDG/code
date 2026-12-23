"""Retry a failed attempt using the encrypted original and its observed revision."""

from app.schemas.constants.accounting import DecisionAction, DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.constants.monitoring import PlatformSignal
from app.schemas.dto.accounting import AccountingDocumentView
from app.schemas.dto.accounting_autopilot import AccountingRevisionRequest
from app.schemas.exceptions.application_errors import (
    ConflictError,
    ExternalServiceError,
)
from app.use_cases.accounting.decision_record import apply_decision
from app.use_cases.accounting.document_access import (
    DocumentAccess,
    view,
)
from app.use_cases.accounting.process_extraction import (
    finish_extraction,
    save_unavailable,
)
from app.use_cases.shared.storage_transaction import in_unit_of_work
from app.utilities.accounting.decision import Decision


class RetryDocumentExtractionUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingRevisionRequest) -> AccountingDocumentView:
        access = self._access
        business = access.owner(input_data)
        with access.write(business.id), in_unit_of_work(access.unit):
            row = access.get(business.id, input_data.document_id)
            if row.updated_at != input_data.revision.expected_updated_at:
                raise ConflictError("The document changed. Refresh before retrying.")
            if not view(row, access.clock.now_unix()).can_retry:
                raise ConflictError("This document is not awaiting extraction.")
            pieces = access.vault.read(business.id, row.id)
            if pieces is None:
                raise ExternalServiceError(
                    "The saved original is temporarily unavailable."
                )
            content = b"".join(pieces)
            if row.state is DocumentReviewState.UPLOADING:
                row = save_unavailable(access, row, None)
                access.signals.count(PlatformSignal.DOCUMENT_EXTRACTION_UNAVAILABLE)
            attempt = apply_decision(
                row,
                Decision(row.fields, row.kind, DocumentReviewState.UPLOADING),
                access.clock.now_unix(),
                DecisionAction.RETRY_STARTED,
                actor=input_data.user_id,
            )
            attempt = attempt.model_copy(update={"original_saved": True})
            access.repo.save(attempt)
            access.record(business.id, AuditAction.UPDATE, input_data.user_id, row.id)
        return finish_extraction(access, business, attempt, input_data.user_id, content)
