"""
A payment page paid after the subscription moved on: the automatic charges
it set up start only while they still fit. A page set up for another plan
or period, for a period paid meanwhile, or for a pause the owner changed
since stops its charges at once, and the subscription's own charges, if
any, run on. Its bills still open are paid; a bill the change voided stays
void, and the money for it is owed back.
"""

from typed_time_provider import Microseconds

from app.schemas.constants.billing import (
    BillingPeriod,
    InvoiceKind,
    InvoiceStatus,
    PlanKey,
    SubscriptionStatus,
    UsageKind,
)
from app.schemas.constants.payments import PaymentStatus, PaymentWebhookOutcome
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.payments import PaymentOrderDocument
from app.schemas.domain.users import UserDocument
from app.schemas.dto.billing_cabinet import (
    ChangePlanCommand,
    ChangePlanRequest,
    StartCheckoutCommand,
    StartCheckoutRequest,
)
from tests.billing.billing_settings import ITALY
from tests.billing.paid_world import build_trial
from tests.payments.payment_world import (
    deliver_stripe,
    payment_method,
    reload,
    setup_order,
    stripe_invoice,
    stripe_session,
)
from tests.subscription_lifecycle.lifecycle_world import LifecycleWorld
from tests.subscription_lifecycle.pause_steps import (
    HOUR_MICROSECONDS,
    pause,
    pause_invoices,
    reach_pause_start,
    resume,
)


def open_pay_page(
    world: LifecycleWorld, owner: UserDocument, business: BusinessDocument
) -> PaymentOrderDocument:
    session = world.start_checkout.run(
        StartCheckoutCommand(
            user_id=owner.id, business_id=business.id, request=StartCheckoutRequest()
        )
    )
    order = world.payment_order_repo.get(session.payment_order_id)
    assert order is not None
    return order


def pay_page(
    world: LifecycleWorld, order: PaymentOrderDocument, payment_id: int
) -> PaymentWebhookOutcome:
    return world.deliver_flitt_callback(
        world.callback_parameters(order, "approved", payment_id=payment_id)
    ).outcome


def renew(
    world: LifecycleWorld, order: PaymentOrderDocument, payment_id: int
) -> PaymentWebhookOutcome:
    """Flitt charged the running schedule for the next period."""

    return world.deliver_flitt_callback(
        {
            **world.callback_parameters(
                order,
                "approved",
                payment_id=payment_id,
                amount=int(order.recurring_amount_minor),
            ),
            "order_id": f"{order.id}_{payment_id}",
            "parent_order_id": str(order.id),
        }
    ).outcome


def test_a_trial_setup_fee_page_paid_after_a_switch_to_annual_starts_no_charges() -> (
    None
):
    world = build_trial(ITALY)
    # The done-for-you trial's card page also takes the setup fee now.
    page = setup_order(world)
    assert [invoice.kind for invoice in world.testbed.invoices(world.business.id)] == [
        InvoiceKind.SETUP_FEE
    ]
    world.testbed.clock.advance(hours=1)
    subscription = world.testbed.subscription(world.business.id)
    world.testbed.change_plan.run(
        ChangePlanCommand(
            user_id=world.owner.id,
            business_id=world.business.id,
            request=ChangePlanRequest(
                plan_key=subscription.plan_key,
                billing_period=BillingPeriod.ANNUAL,
            ),
        )
    )
    world.testbed.clock.advance(hours=1)

    receipt = deliver_stripe(
        world, "checkout.session.completed", "evt_test_0700", stripe_session(page)
    )

    # The annual price includes the fee the switch voided: the money for it
    # is owed back, and the page's monthly charges at the old price never
    # run.
    assert receipt.outcome is PaymentWebhookOutcome.REFUND_DUE
    assert [
        invoice.status for invoice in world.testbed.invoices(world.business.id)
    ] == [InvoiceStatus.VOID]
    assert world.testbed.stripe.cancelled_subscriptions == ["sub_test_0001"]
    annual = world.testbed.subscription(world.business.id)
    assert annual.billing_period is BillingPeriod.ANNUAL
    assert annual.provider_reference is None
    assert annual.payment_method_summary is None
    assert not payment_method(world).has_auto_debit
    stored = reload(world, page)
    assert stored.status is PaymentStatus.APPROVED
    assert stored.is_initial_payment_settled and stored.is_refund_due
    assert stored.sealed_card_token is None

    # Had Stripe charged it all the same, the money would be owed back.
    late = deliver_stripe(
        world, "invoice.paid", "evt_test_0701", stripe_invoice(stored, "in_test_0701")
    )
    assert late.outcome is PaymentWebhookOutcome.REFUND_DUE


def test_a_bill_page_paid_after_the_running_charges_renewed_starts_none() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    [running] = world.payment_order_repo.list_by_business(business.id)
    first = world.current(business)
    world.record_usage(
        business.id, UsageKind.VOICE_SECONDS, 500 * 60, occurred_at=first.period_start
    )
    world.clock.move_to(first.period_end)
    assert renew(world, running, payment_id=2) is PaymentWebhookOutcome.APPLIED
    assert world.run_job(world.invoice_usage_overage, "invoice_usage_overage") == 1
    second = world.current(business)
    # Two hours before the next renewal the owner opens a page for the
    # minutes above the package: its charges would start at that renewal.
    world.clock.move_to(Microseconds(int(second.period_end) - 2 * HOUR_MICROSECONDS))
    page = open_pay_page(world, owner, business)
    [bill_id] = page.invoice_ids
    bill = world.invoice_repo.get(business.id, bill_id)
    assert bill is not None and bill.kind is InvoiceKind.USAGE_OVERAGE
    world.clock.move_to(second.period_end)
    assert renew(world, running, payment_id=3) is PaymentWebhookOutcome.APPLIED
    world.clock.advance(hours=1)

    outcome = pay_page(world, page, payment_id=9)

    # The bill is paid; the renewed month is never charged a second time.
    assert outcome is PaymentWebhookOutcome.APPLIED
    assert all(
        invoice.status is InvoiceStatus.PAID for invoice in world.invoices(business.id)
    )
    assert world.flitt.stopped_orders == [str(page.id)]
    assert str(world.current(business).provider_reference) == str(running.id)


def test_a_pay_page_opened_before_a_pause_was_scheduled_starts_no_charges() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    # Another plan stopped the automatic charges; the owner pays the next
    # month ahead, then schedules a pause before paying the page.
    world.change_plan.run(
        ChangePlanCommand(
            user_id=owner.id,
            business_id=business.id,
            request=ChangePlanRequest(
                plan_key=PlanKey.CHAT,
                billing_period=BillingPeriod.MONTHLY,
            ),
        )
    )
    stopped = list(world.flitt.stopped_orders)
    page = open_pay_page(world, owner, business)
    [month_id] = page.invoice_ids
    world.clock.advance(hours=1)
    pause(world, owner, business, months=1)
    world.clock.advance(hours=1)

    outcome = pay_page(world, page, payment_id=9)

    # The month the pause covers stays void and its full price is owed
    # back; full-price charges from the pause's first month never start.
    assert outcome is PaymentWebhookOutcome.REFUND_DUE
    month = world.invoice_repo.get(business.id, month_id)
    assert month is not None and month.status is InvoiceStatus.VOID
    assert world.flitt.stopped_orders == [*stopped, str(page.id)]
    paused = world.current(business)
    assert paused.provider_reference is None
    assert paused.pause_starts_at is not None
    # The pause bills its month at its own share of the price.
    reach_pause_start(world, business)
    assert [invoice.status for invoice in pause_invoices(world, business)] == [
        InvoiceStatus.ISSUED
    ]


def test_a_pause_month_page_paid_after_the_pause_ended_starts_no_charges() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    pause(world, owner, business, months=2)
    reach_pause_start(world, business)
    stopped = list(world.flitt.stopped_orders)
    # The pause month's page starts the charges when the pause ends...
    page = open_pay_page(world, owner, business)
    world.clock.advance(hours=1)
    # ...but the owner ends the pause now: the month's bill is voided and
    # the next period is due at once.
    resume(world, owner, business)
    period_end = world.current(business).period_end
    world.clock.advance(hours=1)

    outcome = pay_page(world, page, payment_id=9)

    # The pause fee buys no month of full service: it is owed back.
    assert outcome is PaymentWebhookOutcome.REFUND_DUE
    assert world.flitt.stopped_orders == [*stopped, str(page.id)]
    resumed = world.current(business)
    assert resumed.status is SubscriptionStatus.ACTIVE
    assert resumed.provider_reference is None
    assert resumed.period_end == period_end


def test_a_pause_month_page_paid_after_the_pause_ran_out_starts_its_charges() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    pause(world, owner, business, months=1)
    reach_pause_start(world, business)
    pause_until = world.current(business).pause_until
    assert pause_until is not None
    # The owner opens the pause month's page shortly before the pause ends.
    world.clock.move_to(Microseconds(int(pause_until) - HOUR_MICROSECONDS))
    page = open_pay_page(world, owner, business)
    # The pause job ends the pause on time, then the payment arrives.
    world.clock.move_to(Microseconds(int(pause_until) + HOUR_MICROSECONDS))
    assert world.run_pause_job() == 1
    world.clock.advance(hours=1)

    outcome = pay_page(world, page, payment_id=9)

    # Its charges start at the pause's end, as set: they are kept.
    assert outcome is PaymentWebhookOutcome.APPLIED
    assert str(page.id) not in world.flitt.stopped_orders
    assert str(world.current(business).provider_reference) == str(page.id)
