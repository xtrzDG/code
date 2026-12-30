"""Integration regressions at the boundary of launch and negotiated packages."""

from typed_time_provider import Microseconds

from app.adapters.storage.persisted_document_codec import PersistedDocumentCodec
from app.schemas.constants.billing import BillingPeriod, InvoiceKind, PlanKey, UsageKind
from app.schemas.constants.payments import PaymentProvider
from app.schemas.domain.billing import SubscriptionDocument
from app.schemas.dto.billing_cabinet import SubscribeCommand, SubscribeRequest
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.storage.constrained_strings import DocumentCollectionName
from app.use_cases.shared.voice_charges import voice_charges
from app.utilities.billing.voice_packages import voice_package_history
from tests.billing.billing_settings import USA
from tests.billing.billing_testbed import BillingTestbed
from tests.billing.exchange_rate_fixtures import rate_registry
from tests.billing.paid_world import PaidWorld, payment_order
from tests.billing.plan_steps import change_plan
from tests.billing.subscribe_world import World
from tests.billing.test_custom_volume import BASE, choose
from tests.billing.test_launch_subscription_migration import (
    RENEWAL,
    START,
    old_document,
)
from tests.billing.usage_steps import read_usage
from tests.payments.payment_world import deliver_stripe, stripe_invoice, stripe_session
from tests.storage.document_evolution.evolution_files import REPOSITORY_FILES


def test_negotiated_package_crosses_launch_cutoff_and_stripe_renews_exact_price() -> (
    None
):
    bed = BillingTestbed()
    owner = bed.add_user(email="stripe-union@example.test")
    business = bed.add_business(owner, USA)
    w = PaidWorld(bed, owner, business)
    session = bed.subscribe.execute(
        SubscribeCommand(
            user_id=owner.id,
            business_id=business.id,
            request=SubscribeRequest(plan_key=BASE, custom_volume=choose(450, 300)),
        )
    )
    order = payment_order(w, session)
    assert order.provider is PaymentProvider.STRIPE
    assert order.amount_minor == order.recurring_amount_minor == 11900
    deliver_stripe(
        w, "checkout.session.completed", "evt_test_union_first", stripe_session(order)
    )
    stored = bed.subscription(business.id)
    assert stored.custom_volume is not None
    cutoff = Microseconds(int(stored.period_start) + 24 * 60 * 60 * 1_000_000)
    stored.launch_pricing_at = cutoff
    bed.subscription_repo.save(stored)
    before = read_usage(bed, owner, business)
    assert (
        before.included_voice_minutes,
        before.included_dialogs,
        before.overage_price_per_minute.money.amount_minor,
    ) == (450, 300, 23)
    bed.record_usage(business.id, UsageKind.VOICE_SECONDS, 449 * 60)
    bed.clock.move_to(cutoff)
    bed.record_usage(business.id, UsageKind.VOICE_SECONDS, 3 * 60)
    after = read_usage(bed, owner, business)
    assert (
        after.included_voice_minutes,
        after.included_dialogs,
        after.overage_price_per_minute.money.amount_minor,
    ) == (450, 300, 23)
    assert (after.overage_voice_minutes, after.overage_cost.money.amount_minor) == (
        2,
        46,
    )
    bed.clock.move_to(stored.period_end)
    deliver_stripe(
        w,
        "invoice.paid",
        "evt_test_union_renewal",
        stripe_invoice(order, "in_union_next"),
    )
    renewed = bed.subscription(business.id)
    assert (renewed.custom_volume, renewed.period_start, renewed.price_minor) == (
        stored.custom_volume,
        stored.period_end,
        11900,
    )
    assert [
        i.amount_minor
        for i in bed.invoices(business.id)
        if i.kind is InvoiceKind.SERVICE_PERIOD
    ] == [11900, 11900]


def test_two_negotiated_minutes_and_one_fixed_minute_have_their_own_rates() -> None:
    w = World()
    bed = w.testbed
    session = bed.subscribe.execute(
        SubscribeCommand(
            user_id=w.owner.id,
            business_id=w.business.id,
            request=SubscribeRequest(
                plan_key=BASE, custom_volume=choose(50, 150, "GEL")
            ),
        )
    )
    w.pay(session)
    stored = bed.subscription(w.business.id)
    stored.launch_pricing_at = stored.period_start
    bed.subscription_repo.save(stored)
    bed.record_usage(w.business.id, UsageKind.VOICE_SECONDS, 52 * 60)
    bed.clock.advance(hours=1)
    change_plan(bed, w.owner, w.business, PlanKey.CHAT, BillingPeriod.MONTHLY)
    bed.record_usage(w.business.id, UsageKind.VOICE_SECONDS, 731 * 60)
    usage = read_usage(bed, w.owner, w.business)
    assert (usage.overage_voice_minutes, usage.overage_cost.money.amount_minor) == (
        3,
        2 * 61 + 95,
    )
    assert (
        usage.included_voice_minutes,
        usage.included_dialogs,
        usage.overage_price_per_minute.money.amount_minor,
    ) == (780, 1000, 95)
    bed.clock.move_to(stored.period_end)
    assert bed.run_job(bed.invoice_usage_overage, "invoice_usage_overage") == 1
    assert bed.run_job(bed.invoice_usage_overage, "invoice_usage_overage") == 0
    [bill] = [
        i for i in bed.invoices(w.business.id) if i.kind is InvoiceKind.USAGE_OVERAGE
    ]
    assert (bill.currency_code, bill.amount_minor) == ("GEL", 217)


def test_old_fixed_rate_ends_at_launch_boundary_and_price_history_decodes() -> None:
    bed = BillingTestbed()
    row = old_document()
    end = Microseconds(int(RENEWAL) + 2)
    for moment, minutes in ((START, 401), (RENEWAL, 2201)):
        bed.record_usage(
            row.business_id, UsageKind.VOICE_SECONDS, minutes * 60, occurred_at=moment
        )
    minutes, cost, estimated = voice_charges(
        bed.plan_registry,
        rate_registry(),
        CurrencyCode("EUR"),
        bed.usage_event_repo.list_by_business_between(row.business_id, START, end),
        voice_package_history(row, bed.plan_registry),
        START,
        end,
        row.launch_pricing_at,
    )
    assert (minutes, cost.currency_code, cost.amount_minor, estimated) == (
        2,
        "EUR",
        15 + 35,
        False,
    )
    collection = DocumentCollectionName("subscriptions")
    codec = PersistedDocumentCodec(SubscriptionDocument, collection)
    for version in range(1, 9):
        read = codec.decode(REPOSITORY_FILES.read_golden_text(collection, version))
        assert read.schema_version == "8"
        assert read.launch_pricing_at is not None
        assert (read.custom_volume is None) == (version < 8)
        assert codec.decode(codec.encode(read)) == read
