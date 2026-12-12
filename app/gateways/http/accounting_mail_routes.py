"""Authenticated mailbox relay. Acknowledge only after durable storage.

The deduplication record holds a digest and an empty success. Even after the
owner deletes a file a signed retry cannot restore it while the key lives.
"""

import hashlib
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Response
from typed_time_provider import Microseconds, WallClock

from app.contracts.operator_contract import OperatorContract
from app.gateways.http.openapi_error_contract import standard_error_responses
from app.gateways.http.strict_request_parsing import (
    describe_json_body,
    parse_json_body,
    read_raw_request_body,
)
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.constants.idempotency import IdempotencyClaimVerdict
from app.schemas.dto.accounting import (
    AccountingDocumentView,
    AccountingUpload,
    AccountingUploadRequest,
)
from app.schemas.dto.accounting_mail import ForwardedAttachment, MailRoute
from app.schemas.dto.idempotency import (
    IdempotencyClaim,
    IdempotencyClaimDecision,
    IdempotentRequestOutcome,
    StoredResponse,
)
from app.schemas.exceptions.application_errors import AccessDeniedError, ConflictError
from app.schemas.typings.idempotency.constrained_integers import StoredResponseStatus
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyKey,
    IdempotencyRequestFingerprint,
    IdempotentOperation,
    StoredResponseMediaType,
)
from app.schemas.typings.idempotency.strings import StoredResponseBody
from app.schemas.typings.users.prefixed_id import UserId
from app.utilities.accounting_mail import destination_business, require_relay_signature

MAIL_PATH = "/v1/documents/mail/webhook"
EMPTY_RECEIPT = StoredResponse(
    status=StoredResponseStatus(204),
    media_type=StoredResponseMediaType("application/octet-stream"),
    body=StoredResponseBody(""),
)


def build_mail_router(
    settings: AppSettings,
    clock: WallClock[Microseconds],
    sender: OperatorContract[MailRoute, UserId],
    upload: OperatorContract[AccountingUploadRequest, AccountingDocumentView],
    claim: OperatorContract[IdempotencyClaim, IdempotencyClaimDecision],
    finish: OperatorContract[IdempotentRequestOutcome, None],
) -> APIRouter:
    router = APIRouter(tags=["documents"], responses=standard_error_responses())

    @router.post(
        MAIL_PATH,
        status_code=204,
        openapi_extra=describe_json_body(ForwardedAttachment),
    )
    def receive_document_mail(
        body: Annotated[bytes, Depends(read_raw_request_body)],
        signature: Annotated[str, Header(alias="X-Documents-Signature")] = "",
    ) -> Response:
        require_relay_signature(body, signature, settings, clock.now_unix())
        item = parse_json_body(ForwardedAttachment, body)
        business = destination_business(item.recipient, settings)
        if business is None:
            raise AccessDeniedError("Document delivery refused.")
        user = sender.operate(
            MailRoute(business_id=business, sender=item.verified_sender)
        )
        key = IdempotencyKey(f"mail:{business}:{item.delivery_id}")
        decision = claim.operate(
            IdempotencyClaim(
                user_id=user,
                operation=IdempotentOperation(f"POST {MAIL_PATH}"),
                key=key,
                fingerprint=IdempotencyRequestFingerprint(
                    hashlib.sha256(body).hexdigest()
                ),
            )
        )
        if decision.verdict is IdempotencyClaimVerdict.REPLAY:
            return Response(status_code=204)
        if decision.claim_id is None:
            raise ConflictError("The attachment is already being processed.")
        success = False
        try:
            upload.operate(
                AccountingUploadRequest(
                    business_id=business,
                    user_id=user,
                    upload_key=key,
                    upload=AccountingUpload(
                        media_type=item.media_type, data_base64=item.data_base64
                    ),
                )
            )
            success = True
        finally:
            finish.operate(
                IdempotentRequestOutcome(
                    record_id=decision.record_id,
                    claim_id=decision.claim_id,
                    response=EMPTY_RECEIPT if success else None,
                )
            )
        return Response(status_code=204)

    return router
