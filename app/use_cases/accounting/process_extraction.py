"""Attempt two independent reads of a saved original outside the workspace lock."""

from app.schemas.constants.accounting import DecisionAction, DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.constants.monitoring import PlatformSignal
from app.schemas.constants.spend import OwnerAction
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.accounting import AccountingDocumentView
from app.schemas.dto.spend_guard import OwnerActionAdmission
from app.schemas.exceptions.application_errors import (
    ConflictError,
    RateLimitedError,
)
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.accounting.autopilot import reassess
from app.use_cases.accounting.decision_record import apply_decision
from app.use_cases.accounting.document_access import DocumentAccess, view
from app.use_cases.shared.storage_transaction import in_unit_of_work
from app.utilities.accounting.decision import Decision


def save_unavailable(
    access: DocumentAccess, row: AccountingDocument, actor: UserId | None
) -> AccountingDocument:
    failed = apply_decision(
        row,
        Decision(row.fields, row.kind, DocumentReviewState.EXTRACTION_UNAVAILABLE),
        access.clock.now_unix(),
        DecisionAction.EXTRACTION_UNAVAILABLE,
    )
    access.repo.save(failed)
    access.record(row.business_id, AuditAction.UPDATE, actor, row.id)
    return failed


def finish_extraction(
    access: DocumentAccess,
    business: BusinessDocument,
    attempt: AccountingDocument,
    actor: UserId,
    content: bytes,
) -> AccountingDocumentView:
    readings: list[Reading] = []
    try:
        access.admit.run(
            OwnerActionAdmission(
                action=OwnerAction.DOCUMENT_EXTRACTION,
                user_id=actor,
                business_id=business.id,
            )
        )
    except ConflictError, RateLimitedError:
        # A tenant limit or platform spending brake made no provider call.
        pass
    else:
        try:
            readings = [
                access.extractor.extract(attempt.media_type, content, verifying=verify)
                for verify in (False, True)
            ]
        except Exception:
            # The provider is an external boundary. Preserve the original and
            # report the outage without logging document data or provider text.
            access.signals.count(PlatformSignal.DOCUMENT_EXTRACTION_UNAVAILABLE)

    with access.write(business.id), in_unit_of_work(access.unit):
        current = access.get(business.id, attempt.id)
        # A late response cannot overwrite a newer attempt or owner decision.
        if (
            current.state is DocumentReviewState.UPLOADING
            and current.updated_at == attempt.updated_at
        ):
            if len(readings) == 2:
                current = reassess(
                    access,
                    business,
                    current.model_copy(update={"readings": readings}),
                    actor,
                )
            else:
                current = save_unavailable(access, current, actor)
        return view(current)
