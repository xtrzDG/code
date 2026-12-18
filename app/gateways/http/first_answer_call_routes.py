"""The same private preview by phone. Destination and call context come from storage."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.contracts.operator_contract import OperatorContract
from app.gateways.http.idempotency.idempotency_dependency import IdempotencyDependency
from app.gateways.http.openapi_error_contract import standard_error_responses
from app.gateways.http.setup_routes import SETUP_PATH, parse_business_id
from app.gateways.http.strict_request_parsing import (
    build_json_body_dependency,
    describe_json_body,
    parse_path_identifier,
)
from app.gateways.http.user_authentication import CurrentUserDependency
from app.schemas.dto.setup.first_answer_call import (
    FirstAnswerCallCommand,
    FirstAnswerCallInput,
    FirstAnswerCallView,
)
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId
from app.schemas.typings.users.prefixed_id import UserId

CALL_PATH = SETUP_PATH + "/first-call/{item_id}"
read_call_input = build_json_body_dependency(FirstAnswerCallInput, optional=True)


def build_first_answer_call_router(
    current_user: CurrentUserDependency,
    preview: OperatorContract[FirstAnswerCallCommand, FirstAnswerCallView],
    idempotent: IdempotencyDependency,
) -> APIRouter:
    router = APIRouter(tags=["setup"], responses=standard_error_responses())

    @router.get(CALL_PATH)
    def read_first_call(
        business_id: str,
        item_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> FirstAnswerCallView:
        return preview.operate(
            FirstAnswerCallCommand(
                business_id=parse_business_id(business_id),
                user_id=user_id,
                item_id=parse_path_identifier(
                    item_id, KnowledgeItemId, "knowledge item"
                ),
            )
        )

    @router.post(
        CALL_PATH,
        dependencies=[Depends(read_call_input), Depends(idempotent)],
        openapi_extra=describe_json_body(FirstAnswerCallInput, optional=True),
        status_code=status.HTTP_202_ACCEPTED,
    )
    def request_first_call(
        business_id: str,
        item_id: str,
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> FirstAnswerCallView:
        return preview.operate(
            FirstAnswerCallCommand(
                business_id=parse_business_id(business_id),
                user_id=user_id,
                item_id=parse_path_identifier(
                    item_id, KnowledgeItemId, "knowledge item"
                ),
                is_requested=True,
            )
        )

    return router
