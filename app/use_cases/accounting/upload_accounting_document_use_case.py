import hashlib

from app.schemas.constants.accounting import DecisionAction, DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_decisions import DecisionEvent
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.dto.accounting import AccountingDocumentView, AccountingUploadRequest
from app.schemas.exceptions.application_errors import (
    ConflictError,
)
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyRequestFingerprint,
)
from app.use_cases.accounting.document_access import DocumentAccess, view
from app.use_cases.accounting.policy import started
from app.use_cases.accounting.process_extraction import finish_extraction
from app.utilities.accounting.upload_identity import upload_fingerprint, upload_identity
from app.utilities.accounting.upload_validation import read_original


class UploadAccountingDocumentUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingUploadRequest) -> AccountingDocumentView:
        access = self._access
        business = access.owner(input_data)
        upload = input_data.upload
        content = read_original(upload.media_type, upload.data_base64)
        now = access.clock.now_unix()
        row = AccountingDocument(
            id=upload_identity(input_data),
            business_id=business.id,
            kind=upload.kind,
            media_type=upload.media_type,
            upload_fingerprint=upload_fingerprint(input_data, content),
            original_hash=IdempotencyRequestFingerprint(
                hashlib.sha256(content).hexdigest()
            ),
            replaces_document_id=upload.replaces_document_id,
            state=DocumentReviewState.UPLOADING,
            created_at=now,
            updated_at=now,
            history=[
                DecisionEvent(
                    action=DecisionAction.UPLOADED,
                    fields=[],
                    at=now,
                    actor_id=input_data.user_id,
                    state=DocumentReviewState.UPLOADING,
                    kind=upload.kind,
                )
            ],
        )
        with access.write(business.id):
            previous = access.repo.get(business.id, row.id)
            if previous:
                if (
                    previous.upload_fingerprint != row.upload_fingerprint
                    or previous.state
                    in (DocumentReviewState.UPLOADING, DocumentReviewState.DELETING)
                ):
                    raise ConflictError(
                        "This upload is pending or its key belongs to another file."
                    )
                return view(previous)
            if upload.replaces_document_id is not None:
                old = access.get(business.id, upload.replaces_document_id)
                if old.state is not DocumentReviewState.UNREADABLE:
                    raise ConflictError("Only an unreadable original can be replaced.")
            started(access, business.id)
            access.repo.save(row)
            access.vault.put(business.id, row.id, content)
            row = row.model_copy(update={"original_saved": True})
            access.repo.save(row)
            access.record(business.id, AuditAction.CREATE, input_data.user_id, row.id)
        return finish_extraction(access, business, row, input_data.user_id, content)
