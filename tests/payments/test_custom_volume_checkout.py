"""The trial can be converted straight to a custom monthly Stripe order."""

from app.schemas.constants.billing import InvoiceStatus, PlanKey, SetupOption
from app.schemas.constants.payments import PaymentProvider, PaymentWebhookOutcome
from app.schemas.dto.billing_cabinet import SubscribeCommand, SubscribeRequest
from app.schemas.dto.billing_ledger import ClientCostQuery
from tests.billing.billing_settings import USA
from tests.billing.paid_world import build_trial, payment_order
from tests.billing.test_custom_volume import choose
from tests.payments.payment_world import deliver_stripe, stripe_invoice, stripe_session


def test_stripe_uses_the_us_quote_for_initial_payment_and_renewal() -> None:
    world = build_trial(USA, setup_option=SetupOption.SELF_SERVE)
    bed = world.testbed
    business_id = world.business.id
    selection = choose(450, 300)
    session = bed.subscribe.execute(
        SubscribeCommand(
            user_id=world.owner.id,
            business_id=business_id,
            request=SubscribeRequest(
                plan_key=PlanKey.VOICE_AND_CHAT, custom_volume=selection
            ),
        )
    )
    order = payment_order(world, session)
    assert order.provider is PaymentProvider.STRIPE
    assert order.currency_code == "USD"
    assert order.recurring_amount_minor == 11_900
    assert order.amount_minor == 11_900
    deliver_stripe(
        world, "checkout.session.completed", "evt_test_0411", stripe_session(order)
    )
    bed.clock.advance(days=14, hours=1)
    bed.run_job(bed.end_trials, "end_trials")
    initial = bed.subscription(business_id)
    assert initial.custom_volume is not None
    assert initial.custom_volume.minutes == 450
    bed.clock.move_to(initial.period_end)
    bed.clock.advance(hours=1)
    receipt = deliver_stripe(
        world, "invoice.paid", "evt_test_0412", stripe_invoice(order, "in_test_0412")
    )
    assert receipt.outcome is PaymentWebhookOutcome.APPLIED
    renewal = bed.invoices(business_id)[-1]
    assert renewal.status is InvoiceStatus.PAID
    assert renewal.period_start == initial.period_end
    assert renewal.amount_minor == 11900
    report = bed.compute_client_cost.run(
        ClientCostQuery(
            business_id=business_id,
            period_start=initial.period_start,
            period_end=initial.period_end,
        )
    )
    assert report.planned_monthly_provider_cost is not None
    assert report.planned_monthly_provider_cost.amount_minor == 5073
    assert report.planned_monthly_provider_cost.currency_code == "USD"
