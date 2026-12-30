from typing import Annotated

from fastapi import APIRouter, Depends, Response
from fastapi.responses import StreamingResponse

from app.contracts.operator_contract import OperatorContract
from app.gateways.http.accounting_routes import (
    attachment,
    business_key,
    document_key,
    file_responses,
)
from app.gateways.http.openapi_error_contract import standard_error_responses
from app.gateways.http.strict_request_parsing import (
    build_json_body_dependency,
    describe_json_body,
    parse_path_identifier,
)
from app.gateways.http.user_authentication import CurrentUserDependency
from app.schemas.dto.accounting import (
    AccountingDocumentView,
    AccountingItemRequest,
    AccountingRequest,
)
from app.schemas.dto.accounting_autopilot import (
    AccountingAnswerRequest,
    AccountingCropRequest,
    AccountingHistory,
    AccountingRevision,
    AccountingRevisionRequest,
    DocumentAnswer,
    DocumentPrecision,
    DocumentSettings,
    DocumentWeek,
    StrictModeSettings,
    UpdateDocumentSettings,
)
from app.schemas.dto.accounting_download import DocumentDownload
from app.schemas.typings.accounting.constrained_strings import AnswerKey
from app.schemas.typings.users.prefixed_id import UserId

PREFIX = "/v1/businesses/{business_id}/documents"
read_answer = build_json_body_dependency(DocumentAnswer)
read_revision = build_json_body_dependency(AccountingRevision)
read_settings = build_json_body_dependency(StrictModeSettings)


def autopilot_router(
    settings_op: OperatorContract[AccountingRequest, DocumentSettings],
    update_op: OperatorContract[UpdateDocumentSettings, DocumentSettings],
    weekly_op: OperatorContract[AccountingRequest, DocumentWeek],
    answer_op: OperatorContract[AccountingAnswerRequest, AccountingDocumentView],
    undo_op: OperatorContract[AccountingRevisionRequest, AccountingDocumentView],
    retry_op: OperatorContract[AccountingRevisionRequest, AccountingDocumentView],
    history_op: OperatorContract[AccountingItemRequest, AccountingHistory],
    crop_op: OperatorContract[AccountingCropRequest, DocumentDownload],
    precision_op: OperatorContract[UserId, DocumentPrecision],
    current_user: CurrentUserDependency,
) -> APIRouter:
    router = APIRouter(tags=["documents"], responses=standard_error_responses())

    @router.get(PREFIX + "/settings", response_model=DocumentSettings)
    def get_document_settings(
        business_id: str, user_id: Annotated[UserId, Depends(current_user)]
    ) -> DocumentSettings:
        return settings_op.operate(
            AccountingRequest(business_id=business_key(business_id), user_id=user_id)
        )

    @router.put(
        PREFIX + "/settings",
        response_model=DocumentSettings,
        openapi_extra=describe_json_body(StrictModeSettings),
    )
    def update_document_settings(
        business_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        body: Annotated[StrictModeSettings, Depends(read_settings)],
    ) -> DocumentSettings:
        return update_op.operate(
            UpdateDocumentSettings(
                business_id=business_key(business_id), user_id=user_id, settings=body
            )
        )

    @router.get(PREFIX + "/weekly", response_model=DocumentWeek)
    def weekly_documents(
        business_id: str, user_id: Annotated[UserId, Depends(current_user)]
    ) -> DocumentWeek:
        return weekly_op.operate(
            AccountingRequest(business_id=business_key(business_id), user_id=user_id)
        )

    @router.get(PREFIX + "/{document_id}/history", response_model=AccountingHistory)
    def document_history(
        business_id: str,
        document_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> AccountingHistory:
        return history_op.operate(
            AccountingItemRequest(
                business_id=business_key(business_id),
                document_id=document_key(document_id),
                user_id=user_id,
            )
        )

    @router.post(
        PREFIX + "/{document_id}/answer",
        response_model=AccountingDocumentView,
        openapi_extra=describe_json_body(DocumentAnswer),
    )
    def answer_document(
        business_id: str,
        document_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        body: Annotated[DocumentAnswer, Depends(read_answer)],
    ) -> AccountingDocumentView:
        return answer_op.operate(
            AccountingAnswerRequest(
                business_id=business_key(business_id),
                document_id=document_key(document_id),
                user_id=user_id,
                answer=body,
            )
        )

    @router.post(
        PREFIX + "/{document_id}/undo",
        response_model=AccountingDocumentView,
        openapi_extra=describe_json_body(AccountingRevision),
    )
    def undo_document(
        business_id: str,
        document_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        body: Annotated[AccountingRevision, Depends(read_revision)],
    ) -> AccountingDocumentView:
        return undo_op.operate(
            AccountingRevisionRequest(
                business_id=business_key(business_id),
                document_id=document_key(document_id),
                user_id=user_id,
                revision=body,
            )
        )

    @router.post(
        PREFIX + "/{document_id}/retry",
        response_model=AccountingDocumentView,
        openapi_extra=describe_json_body(AccountingRevision),
    )
    def retry_document_extraction(
        business_id: str,
        document_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        body: Annotated[AccountingRevision, Depends(read_revision)],
    ) -> AccountingDocumentView:
        return retry_op.operate(
            AccountingRevisionRequest(
                business_id=business_key(business_id),
                document_id=document_key(document_id),
                user_id=user_id,
                revision=body,
            )
        )

    @router.get(
        PREFIX + "/{document_id}/crop",
        response_class=Response,
        responses=file_responses("image/png"),
    )
    def document_crop(
        business_id: str,
        document_id: str,
        choice: str,
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> StreamingResponse:
        return attachment(
            crop_op.operate(
                AccountingCropRequest(
                    business_id=business_key(business_id),
                    document_id=document_key(document_id),
                    user_id=user_id,
                    choice=parse_path_identifier(choice, AnswerKey, "Choice"),
                )
            )
        )

    @router.get("/v1/admin/documents/precision", response_model=DocumentPrecision)
    def document_precision(
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> DocumentPrecision:
        return precision_op.operate(user_id)

    return router
