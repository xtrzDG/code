from typing import Annotated

from fastapi import APIRouter, Depends, Header, Response
from fastapi.responses import StreamingResponse

from app.contracts.operator_contract import OperatorContract
from app.gateways.http.openapi_error_contract import standard_error_responses
from app.gateways.http.paging_query import parse_page_request
from app.gateways.http.query_parsing import parse_optional
from app.gateways.http.strict_request_parsing import (
    build_json_body_dependency,
    describe_json_body,
    parse_path_identifier,
)
from app.gateways.http.user_authentication import CurrentUserDependency
from app.schemas.dto.accounting import (
    AccountingAvailability,
    AccountingDocumentView,
    AccountingExportRequest,
    AccountingItemRequest,
    AccountingListRequest,
    AccountingMonthRequest,
    AccountingMonthView,
    AccountingPage,
    AccountingRequest,
    AccountingReview,
    AccountingReviewRequest,
    AccountingUpload,
    AccountingUploadRequest,
)
from app.schemas.dto.accounting_download import DocumentDownload
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.idempotency.constrained_strings import IdempotencyKey
from app.schemas.typings.users.prefixed_id import UserId


def file_responses(*media_types: str) -> dict[int | str, dict[str, object]]:
    return {
        200: {
            "description": "Private attachment",
            "content": {
                media: {"schema": {"type": "string", "format": "binary"}}
                for media in media_types
            },
        }
    }


read_upload = build_json_body_dependency(AccountingUpload)
read_review = build_json_body_dependency(AccountingReview)


def build_accounting_router(
    availability: OperatorContract[AccountingRequest, AccountingAvailability],
    documents: OperatorContract[AccountingListRequest, AccountingPage],
    upload: OperatorContract[AccountingUploadRequest, AccountingDocumentView],
    review: OperatorContract[AccountingReviewRequest, AccountingDocumentView],
    erase: OperatorContract[AccountingItemRequest, None],
    monthly: OperatorContract[AccountingMonthRequest, AccountingMonthView],
    original: OperatorContract[AccountingItemRequest, DocumentDownload],
    csv_export: OperatorContract[AccountingExportRequest, DocumentDownload],
    zip_export: OperatorContract[AccountingExportRequest, DocumentDownload],
    current_user: CurrentUserDependency,
) -> APIRouter:
    router = APIRouter(
        prefix="/v1/businesses/{business_id}/documents",
        tags=["documents"],
        responses=standard_error_responses(),
    )

    @router.get("/availability", response_model=AccountingAvailability)
    def documents_availability(
        business_id: str, user_id: Annotated[UserId, Depends(current_user)]
    ) -> AccountingAvailability:
        return availability.operate(
            AccountingRequest(business_id=business_key(business_id), user_id=user_id)
        )

    @router.get("", response_model=AccountingPage)
    def list_documents(
        business_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        limit: str | None = None,
        cursor: str | None = None,
    ) -> AccountingPage:
        return documents.operate(
            AccountingListRequest(
                business_id=business_key(business_id),
                user_id=user_id,
                page=parse_page_request(limit, cursor),
            )
        )

    @router.post(
        "",
        response_model=AccountingDocumentView,
        status_code=201,
        openapi_extra=describe_json_body(AccountingUpload),
    )
    def upload_document(
        business_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        body: Annotated[AccountingUpload, Depends(read_upload)],
        upload_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> AccountingDocumentView:
        return upload.operate(
            AccountingUploadRequest(
                business_id=business_key(business_id),
                user_id=user_id,
                upload=body,
                upload_key=parse_optional(
                    upload_key, IdempotencyKey, "Idempotency-Key"
                ),
            )
        )

    @router.put(
        "/{document_id}",
        response_model=AccountingDocumentView,
        openapi_extra=describe_json_body(AccountingReview),
    )
    def review_document(
        business_id: str,
        document_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        body: Annotated[AccountingReview, Depends(read_review)],
    ) -> AccountingDocumentView:
        return review.operate(
            AccountingReviewRequest(
                business_id=business_key(business_id),
                user_id=user_id,
                document_id=document_key(document_id),
                review=body,
            )
        )

    @router.delete("/{document_id}", status_code=204)
    def delete_document(
        business_id: str,
        document_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> Response:
        erase.operate(
            AccountingItemRequest(
                business_id=business_key(business_id),
                user_id=user_id,
                document_id=document_key(document_id),
            )
        )
        return Response(status_code=204)

    @router.get("/months/{month}", response_model=AccountingMonthView)
    def document_spend(
        business_id: str, month: str, user_id: Annotated[UserId, Depends(current_user)]
    ) -> AccountingMonthView:
        return monthly.operate(
            AccountingMonthRequest(
                business_id=business_key(business_id),
                user_id=user_id,
                month=parse_path_identifier(month, AccountingMonth, "Month"),
            )
        )

    @router.get(
        "/{document_id}/original",
        response_class=Response,
        responses=file_responses(
            "application/pdf", "image/jpeg", "image/png", "image/webp"
        ),
    )
    def download_original(
        business_id: str,
        document_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> StreamingResponse:
        return attachment(
            original.operate(
                AccountingItemRequest(
                    business_id=business_key(business_id),
                    user_id=user_id,
                    document_id=document_key(document_id),
                )
            )
        )

    @router.get(
        "/exports/csv", response_class=Response, responses=file_responses("text/csv")
    )
    def export_documents_csv(
        business_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        month: str | None = None,
    ) -> StreamingResponse:
        return attachment(csv_export.operate(export_query(business_id, user_id, month)))

    @router.get(
        "/exports/zip",
        response_class=Response,
        responses=file_responses("application/zip"),
    )
    def export_documents_zip(
        business_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
        month: str | None = None,
    ) -> StreamingResponse:
        return attachment(zip_export.operate(export_query(business_id, user_id, month)))

    return router


def business_key(raw: str) -> BusinessId:
    return parse_path_identifier(raw, BusinessId, "Business")


def document_key(raw: str) -> AccountingDocumentId:
    return parse_path_identifier(raw, AccountingDocumentId, "Document")


def export_query(raw: str, user: UserId, month: str | None) -> AccountingExportRequest:
    return AccountingExportRequest(
        business_id=business_key(raw),
        user_id=user,
        month=parse_optional(month, AccountingMonth, "month"),
    )


def attachment(file: DocumentDownload) -> StreamingResponse:
    return StreamingResponse(
        file.chunks,
        media_type=file.media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{file.name}"',
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "sandbox; default-src 'none'",
        },
    )
