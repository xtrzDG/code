from typed_time_provider import Microseconds, Seconds, WallClock

from app.contracts.repositories.analytics_repositories import (
    CampaignVisitRepoContract,
    ProductEventRepoContract,
)
from app.contracts.repositories.billing_repositories import InvoiceRepoContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.repositories.user_repositories import UserRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.access import PlatformAdminPermission
from app.schemas.constants.analytics import ProductEventName
from app.schemas.domain.billing import InvoiceDocument
from app.schemas.domain.product_events import ProductEventDocument
from app.schemas.domain.users import UserDocument
from app.schemas.dto.analytics.outreach_view import (
    AdminOutreachQuery,
    AdminOutreachView,
)
from app.schemas.dto.payment_modes import PaymentLiveModes
from app.schemas.dto.platform_admins import PlatformAdminAccessRequest
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.use_cases.admin.outreach.outreach_rows import (
    business_names,
    created_businesses,
    newest_signups,
    payment_view,
    referral_summaries,
    signup_view,
    visit_view,
)

DAY_SECONDS: int = 24 * 60 * 60
LATEST_VISITS: DocumentQueryLimit = DocumentQueryLimit(50)
LATEST_ROWS: DocumentQueryLimit = DocumentQueryLimit(100)
SIGNUP_EVENTS: tuple[ProductEventName, ...] = (
    ProductEventName.SIGNED_UP,
    ProductEventName.BUSINESS_CREATED,
)


class GetAdminOutreachUseCase(UseCaseContract[AdminOutreachQuery, AdminOutreachView]):
    """
    The founder's outreach page (platform admins who may see the metrics):
    the public site's campaign visits per `ref` code in the last 7 and 30
    days with their main countries, and the 50 newest; the owners who
    signed up in the last 30 days (100 newest: their sign-in e-mail or
    phone, the businesses they created and the link they came by); the
    invoices paid in the last 30 days (100 newest, live or test mode); and
    Stripe's mode now (live, test or not configured, from the configured
    key's prefix; never the key). Every list is one indexed read
    (the businesses and people of a list in one more).
    """

    def __init__(
        self,
        authorize_platform_admin: UseCaseContract[
            PlatformAdminAccessRequest, UserDocument
        ],
        campaign_visit_repo: CampaignVisitRepoContract,
        product_event_repo: ProductEventRepoContract,
        user_repo: UserRepoContract,
        business_repo: BusinessRepoContract,
        invoice_repo: InvoiceRepoContract,
        wall_clock: WallClock[Microseconds],
        live_modes: PaymentLiveModes,
    ) -> None:
        self._authorize_platform_admin: UseCaseContract[
            PlatformAdminAccessRequest, UserDocument
        ] = authorize_platform_admin
        self._visits: CampaignVisitRepoContract = campaign_visit_repo
        self._product_events: ProductEventRepoContract = product_event_repo
        self._users: UserRepoContract = user_repo
        self._businesses: BusinessRepoContract = business_repo
        self._invoices: InvoiceRepoContract = invoice_repo
        self._wall_clock: WallClock[Microseconds] = wall_clock
        self._live_modes: PaymentLiveModes = live_modes

    def run(self, input_data: AdminOutreachQuery) -> AdminOutreachView:
        self._authorize_platform_admin.run(
            PlatformAdminAccessRequest(
                user_id=input_data.user_id,
                permission=PlatformAdminPermission.VIEW_METRICS,
            )
        )
        now: Microseconds = self._wall_clock.now_unix()
        after_now = Microseconds(int(now) + 1)
        month_ago: Microseconds = self._wall_clock.now_unix_with_delta(
            Seconds(-30 * DAY_SECONDS)
        )
        week_ago: Microseconds = self._wall_clock.now_unix_with_delta(
            Seconds(-7 * DAY_SECONDS)
        )
        events: list[ProductEventDocument] = self._product_events.list_named(
            SIGNUP_EVENTS, month_ago, after_now
        )
        signed_up: list[UserDocument] = sorted(
            self._users.get_many(newest_signups(events, LATEST_ROWS)),
            key=lambda user: -int(user.created_at),
        )
        created = created_businesses(events)
        paid: list[InvoiceDocument] = self._invoices.list_paid_between(
            month_ago, after_now, LATEST_ROWS
        )
        wanted: set[BusinessId] = {invoice.business_id for invoice in paid}
        wanted.update(b for user in signed_up for b in created.get(user.id, []))
        names = business_names(self._businesses.get_many(sorted(wanted, key=str)))
        return AdminOutreachView(
            generated_at=now,
            stripe_mode=self._live_modes.stripe_mode(),
            referrals=referral_summaries(
                self._visits.count_by_referral(month_ago, after_now),
                self._visits.count_by_referral(week_ago, after_now),
                self._visits.count_by_referral_and_country(month_ago, after_now),
            ),
            latest=[
                visit_view(visit)
                for visit in self._visits.list_latest(month_ago, LATEST_VISITS)
            ],
            owners=[
                signup_view(user, created.get(user.id, []), names) for user in signed_up
            ],
            payments=[row for invoice in paid if (row := payment_view(invoice, names))],
        )
