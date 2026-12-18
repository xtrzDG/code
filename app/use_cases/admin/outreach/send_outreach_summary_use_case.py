from app.contracts.analytics import OutreachNoticeFacilitatorContract
from app.contracts.repositories.analytics_repositories import (
    CampaignVisitRepoContract,
    ProductEventRepoContract,
)
from app.contracts.repositories.billing_repositories import InvoiceRepoContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.repositories.user_repositories import UserRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.domain.billing import InvoiceDocument
from app.schemas.domain.product_events import ProductEventDocument
from app.schemas.domain.users import UserDocument
from app.schemas.dto.jobs import JobReport, JobTick
from app.schemas.dto.outreach_notices import OutreachDailySummary
from app.schemas.dto.payment_modes import PaymentLiveModes
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.platform.constrained_integers import ProcessedItemCount
from app.use_cases.admin.outreach.outreach_rows import (
    SIGNUP_EVENTS,
    business_names,
    created_businesses,
    newest_signups,
    payment_view,
    signup_view,
)
from app.utilities.outreach.outreach_summary_schedule import (
    OUTREACH_SUMMARY_START,
    SUMMARY_ROW_LIMIT,
    summary_window,
)


class SendOutreachSummaryUseCase(UseCaseContract[JobTick, JobReport]):
    """
    The `send_outreach_summary` job, once a day from 08:00 in New York: the
    founder's outreach of the 24 hours up to that 08:00 (the campaign visits
    per `ref` code, the owners who signed up, the invoices paid, Stripe's
    mode now) as one e-mail to each address of PLATFORM_ALERT_EMAILS; the
    run reports how many e-mails were queued (0 without addresses). The
    actual sending is the `send_platform_alert` job's. The period comes from
    the run's time, so a run that is late or retried covers the same day.
    Reads the same records as the outreach page, one indexed read each.
    """

    def __init__(
        self,
        campaign_visit_repo: CampaignVisitRepoContract,
        product_event_repo: ProductEventRepoContract,
        user_repo: UserRepoContract,
        business_repo: BusinessRepoContract,
        invoice_repo: InvoiceRepoContract,
        live_modes: PaymentLiveModes,
        outreach_notices: OutreachNoticeFacilitatorContract,
    ) -> None:
        self._visits: CampaignVisitRepoContract = campaign_visit_repo
        self._product_events: ProductEventRepoContract = product_event_repo
        self._users: UserRepoContract = user_repo
        self._businesses: BusinessRepoContract = business_repo
        self._invoices: InvoiceRepoContract = invoice_repo
        self._live_modes: PaymentLiveModes = live_modes
        self._outreach_notices: OutreachNoticeFacilitatorContract = outreach_notices

    def run(self, input_data: JobTick) -> JobReport:
        start, end = summary_window(input_data.scheduled_at)
        events: list[ProductEventDocument] = self._product_events.list_named(
            SIGNUP_EVENTS, start, end
        )
        signed_up: list[UserDocument] = sorted(
            self._users.get_many(newest_signups(events, SUMMARY_ROW_LIMIT)),
            key=lambda user: -int(user.created_at),
        )
        created = created_businesses(events)
        paid: list[InvoiceDocument] = self._invoices.list_paid_between(
            start, end, SUMMARY_ROW_LIMIT
        )
        wanted: set[BusinessId] = {invoice.business_id for invoice in paid}
        wanted.update(b for user in signed_up for b in created.get(user.id, []))
        names = business_names(self._businesses.get_many(sorted(wanted, key=str)))
        queued: ProcessedItemCount = self._outreach_notices.send_daily_summary(
            OutreachDailySummary(
                time_zone=OUTREACH_SUMMARY_START.time_zone,
                window_start=start,
                window_end=end,
                stripe_mode=self._live_modes.stripe_mode(),
                visits=self._visits.count_by_referral(start, end),
                signups=[
                    signup_view(user, created.get(user.id, []), names)
                    for user in signed_up
                ],
                payments=[
                    row for invoice in paid if (row := payment_view(invoice, names))
                ],
            )
        )
        return JobReport(processed_count=queued)
