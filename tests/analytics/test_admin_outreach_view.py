"""
The founder's outreach page over in-memory repositories: the owners who
signed up in the last 30 days (newest first, with the businesses they
created and their link), the invoices paid in the last 30 days (newest
first, live or test) and whether Stripe runs live now.
"""

from typed_time_provider import Microseconds

from app.adapters.storage.in_memory_document_collection import (
    InMemoryDocumentCollectionAdapter,
)
from app.repositories.billing_repositories import InvoiceRepository
from app.repositories.campaign_visit_repository import CampaignVisitRepository
from app.schemas.constants.analytics import ProductEventName
from app.schemas.constants.billing import InvoiceStatus
from app.schemas.constants.payments import PaymentProviderMode
from app.schemas.domain.billing import InvoiceDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.campaign_visits import CampaignVisitDocument
from app.schemas.domain.signup_attribution import SignupAttribution
from app.schemas.dto.analytics.outreach_view import (
    AdminOutreachQuery,
    AdminOutreachView,
)
from app.schemas.dto.payment_modes import PaymentLiveModes
from app.schemas.typings.analytics.constrained_strings import ReferralCode
from app.schemas.typings.billing.booleans import IsLiveMode
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.billing.strings import InvoiceDescription
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.use_cases.admin.outreach.get_admin_outreach_use_case import (
    GetAdminOutreachUseCase,
)
from tests.analytics.metric_events import at_day, event
from tests.analytics.metrics_world import MetricsWorld
from tests.foundation.access_support import AuthorizeFlaggedAdmin


def paid_invoice(
    business: BusinessDocument,
    day: float | None,
    amount: int,
    is_live_mode: IsLiveMode | None = None,
) -> InvoiceDocument:
    paid_at: Microseconds | None = None if day is None else at_day(day)
    return InvoiceDocument(
        business_id=business.id,
        description=InvoiceDescription("Chat plan, December"),
        amount_minor=MoneyAmountMinor(amount),
        currency_code=CurrencyCode("GEL"),
        status=InvoiceStatus.ISSUED if paid_at is None else InvoiceStatus.PAID,
        period_start=at_day(10),
        period_end=at_day(40),
        paid_at=paid_at,
        is_live_mode=is_live_mode,
        created_at=at_day(10),
        updated_at=at_day(10),
    )


def outreach(world: MetricsWorld, invoices: InvoiceRepository) -> AdminOutreachView:
    use_case = GetAdminOutreachUseCase(
        authorize_platform_admin=AuthorizeFlaggedAdmin(world.users),
        campaign_visit_repo=CampaignVisitRepository(
            InMemoryDocumentCollectionAdapter(CampaignVisitDocument)
        ),
        product_event_repo=world.events,
        user_repo=world.users,
        business_repo=world.businesses,
        invoice_repo=invoices,
        wall_clock=world.clock.wall_clock(),
        live_modes=PaymentLiveModes(stripe=True, flitt=None),
    )
    return use_case.run(AdminOutreachQuery(user_id=world.admin.id))


def test_new_owners_and_paid_invoices_of_the_last_thirty_days() -> None:
    world = MetricsWorld(today=44)
    early = world.add_user(5)
    referred = world.add_user(
        30, SignupAttribution(referral_code=ReferralCode("hotel-tbilisi-7"))
    )
    plain = world.add_user(40)
    business = world.add_business(referred, 31)
    world.record(
        event(ProductEventName.SIGNED_UP, 5, user_id=early.id),
        event(ProductEventName.SIGNED_UP, 30, user_id=referred.id),
        event(ProductEventName.SIGNED_UP, 40, user_id=plain.id),
        event(
            ProductEventName.BUSINESS_CREATED,
            31,
            business_id=business.id,
            user_id=referred.id,
        ),
    )
    invoices = InvoiceRepository(InMemoryDocumentCollectionAdapter(InvoiceDocument))
    for invoice in (
        paid_invoice(business, 35, 4900, is_live_mode=True),
        paid_invoice(business, 42, 9900),
        paid_invoice(business, 2, 100),
        paid_invoice(business, None, 200),
    ):
        invoices.save(invoice)

    view = outreach(world, invoices)

    assert [owner.user_id for owner in view.owners] == [plain.id, referred.id]
    assert view.owners[1].referral_code == "hotel-tbilisi-7"
    assert [str(name) for name in view.owners[1].business_names] == ["Salobie Bia"]
    assert view.owners[0].business_names == []
    assert [
        (int(row.amount.amount_minor), row.is_live_mode, str(row.business_name))
        for row in view.payments
    ] == [(9900, None, "Salobie Bia"), (4900, True, "Salobie Bia")]
    assert view.stripe_mode is PaymentProviderMode.LIVE
    assert view.referrals == [] and view.latest == []
