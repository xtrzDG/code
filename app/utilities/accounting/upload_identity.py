import hashlib
import uuid

from app.schemas.dto.accounting import AccountingUploadRequest
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyRequestFingerprint,
)


def upload_identity(request: AccountingUploadRequest) -> AccountingDocumentId:
    if request.upload_key is None:
        return AccountingDocumentId()
    # The same caller can retry, but cannot choose another tenant's key.
    scope = f"{request.business_id}:{request.user_id}:{request.upload_key}"
    digest = hashlib.sha256(scope.encode()).digest()
    return AccountingDocumentId(uuid.UUID(bytes=digest[:16], version=4))


def upload_fingerprint(
    request: AccountingUploadRequest, content: bytes
) -> IdempotencyRequestFingerprint:
    digest = hashlib.sha256()
    digest.update(
        f"{request.upload.kind}:{request.upload.media_type}:{request.upload.replaces_document_id}:".encode()
    )
    digest.update(content)
    return IdempotencyRequestFingerprint(digest.hexdigest())
