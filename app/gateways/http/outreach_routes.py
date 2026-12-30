"""The founder's outreach: campaign visits of the public site, the admin page."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from app.contracts.operator_contract import OperatorContract
from app.gateways.http.openapi_error_contract import standard_error_responses
from app.gateways.http.strict_request_parsing import (
    build_json_body_dependency,
    describe_json_body,
    read_client_ip_address,
)
from app.gateways.http.user_authentication import CurrentUserDependency
from app.schemas.dto.analytics.campaign_visits import (
    CampaignVisitCommand,
    CampaignVisitReceipt,
    CampaignVisitRequest,
)
from app.schemas.dto.analytics.outreach_view import (
    AdminOutreachQuery,
    AdminOutreachView,
)
from app.schemas.typings.users.prefixed_id import UserId

type GetAdminOutreachOperator = OperatorContract[AdminOutreachQuery, AdminOutreachView]
type RecordCampaignVisitOperator = OperatorContract[
    CampaignVisitCommand, CampaignVisitReceipt
]

read_campaign_visit = build_json_body_dependency(CampaignVisitRequest)


def build_outreach_router(
    get_admin_outreach_operator: GetAdminOutreachOperator,
    record_campaign_visit_operator: RecordCampaignVisitOperator,
    current_user: CurrentUserDependency,
) -> APIRouter:
    """
    Routes:
        POST /v1/site/campaign-visits   (no token) a public page opened by a
                                        link with a `ref` code or utm_*:
                                        the cabinet's proxy reports it;
                                        202, 422 without a campaign, 429
                                        past 30 a minute per network
        GET  /v1/admin/outreach         (bearer token) visits per code, the
                                        newest visits, sign-ups and paid
                                        invoices of the last 30 days
                                        (platform admins with the metrics;
                                        others get 403)
    """

    router = APIRouter(tags=["outreach"], responses=standard_error_responses())

    @router.post(
        "/v1/site/campaign-visits",
        status_code=status.HTTP_202_ACCEPTED,
        openapi_extra=describe_json_body(CampaignVisitRequest),
    )
    def record_campaign_visit(
        request: Request,
        body: Annotated[CampaignVisitRequest, Depends(read_campaign_visit)],
    ) -> CampaignVisitReceipt:
        return record_campaign_visit_operator.operate(
            CampaignVisitCommand(
                visit=body, client_ip_address=read_client_ip_address(request)
            )
        )

    @router.get("/v1/admin/outreach")
    def get_admin_outreach(
        user_id: Annotated[UserId, Depends(current_user)],
    ) -> AdminOutreachView:
        return get_admin_outreach_operator.operate(AdminOutreachQuery(user_id=user_id))

    return router
