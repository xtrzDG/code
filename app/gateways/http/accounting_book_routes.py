from typing import Annotated

from fastapi import APIRouter, Depends, Response
from fastapi.responses import StreamingResponse

from app.contracts.operator_contract import OperatorContract
from app.gateways.http.accounting_routes import attachment, business_key, file_responses
from app.gateways.http.openapi_error_contract import standard_error_responses
from app.gateways.http.strict_request_parsing import (
    build_json_body_dependency,
    describe_json_body,
    parse_path_identifier,
)
from app.gateways.http.user_authentication import CurrentUserDependency
from app.schemas.dto.accounting import AccountingMonthRequest
from app.schemas.dto.accounting_book_requests import AccountingBookChangeRequest
from app.schemas.dto.accounting_books import BookCommand, BookView
from app.schemas.dto.accounting_download import DocumentDownload
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.users.prefixed_id import UserId

read_command = build_json_body_dependency(BookCommand)


def accounting_book_router(
    read: OperatorContract[AccountingMonthRequest, BookView],
    change: OperatorContract[AccountingBookChangeRequest, BookView],
    export: OperatorContract[AccountingMonthRequest, DocumentDownload],
    current_user: CurrentUserDependency,
) -> APIRouter:
    router = APIRouter(
        prefix="/v1/businesses/{business_id}/documents/books/{month}",
        tags=["documents"],
        responses=standard_error_responses(),
    )

    @router.get("", response_model=BookView)
    def monthly_book(
        business_id: str, month: str, user_id: Annotated[UserId, Depends(current_user)]
    ) -> BookView:
        return read.operate(_month(business_id, month, user_id))

    @router.post(
        "", response_model=BookView, openapi_extra=describe_json_body(BookCommand)
    )
    def change_monthly_book(
        business_id: str,
        month: str,
        user_id: Annotated[UserId, Depends(current_user)],
        body: Annotated[BookCommand, Depends(read_command)],
    ) -> BookView:
        return change.operate(
            AccountingBookChangeRequest(
                business_id=business_key(business_id),
                month=_month_key(month),
                user_id=user_id,
                command=body,
            )
        )

    @router.get(
        "/export", response_class=Response, responses=file_responses("application/zip")
    )
    def export_monthly_book(
        business_id: str, month: str, user_id: Annotated[UserId, Depends(current_user)]
    ) -> StreamingResponse:
        return attachment(export.operate(_month(business_id, month, user_id)))

    return router


def _month_key(month: str) -> AccountingMonth:
    return parse_path_identifier(month, AccountingMonth, "Month")


def _month(business: str, month: str, user: UserId) -> AccountingMonthRequest:
    return AccountingMonthRequest(
        business_id=business_key(business), month=_month_key(month), user_id=user
    )
