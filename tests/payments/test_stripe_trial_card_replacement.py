"""
A saved Stripe card replaced during the trial: another Checkout that
charges nothing now and no second setup fee, whose subscription starts
charging when the trial ends; the earlier one is cancelled.
"""

from app.schemas.constants.billing import (
    InvoiceKind,
    InvoiceStatus,
    SetupOption,
    SubscriptionStatus,
)
from app.schemas.constants.payments import PaymentOrderPurpose, PaymentWebhookOutcome
from app.schemas.typings.billing.strings import PaymentProviderReference
from tests.billing.billing_settings import ITALY
from tests.billing.paid_world import build_trial
from tests.billing.stripe_sandbox import MASTERCARD
from tests.payments.payment_world import (
    MICROSECONDS_PER_SECOND,
    deliver_stripe,
    payment_method,
    reload,
    setup_order,
    stripe_invoice,
    stripe_session,
)


def test_a_self_serve_trial_replaces_its_stripe_card() -> None:
    world = build_trial(ITALY, setup_option=SetupOption.SELF_SERVE)
    first = setup_order(world)
    saved = deliver_stripe(
        world,
        "checkout.session.completed",
        "evt_test_0500",
        {**stripe_session(first, "no_payment_required"), "invoice": None},
    )
    assert saved.outcome is PaymentWebhookOutcome.APPLIED
    trial_ends_at = world.testbed.subscription(world.business.id).trial_ends_at
    assert trial_ends_at is not None
    world.testbed.clock.advance(days=3)

    second = setup_order(world)

    assert second.purpose is PaymentOrderPurpose.CARD_SETUP
    form = world.testbed.stripe.checkout_sessions[-1]
    assert len(world.testbed.stripe.checkout_sessions) == 2
    assert "line_items[1][price_data][unit_amount]" not in form
    assert int(form["subscription_data[trial_end]"]) == (
        int(trial_ends_at) // MICROSECONDS_PER_SECOND
    )
    world.testbed.stripe.payment_method = MASTERCARD
    replaced = deliver_stripe(
        world,
        "checkout.session.completed",
        "evt_test_0501",
        {
            **stripe_session(second, "no_payment_required", "sub_test_0002"),
            "customer": "cus_test_0002",
            "invoice": None,
        },
    )
    assert replaced.outcome is PaymentWebhookOutcome.APPLIED
    assert world.testbed.stripe.cancelled_subscriptions == ["sub_test_0001"]
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.status is SubscriptionStatus.TRIALING
    assert subscription.provider_reference == PaymentProviderReference("sub_test_0002")
    summary = subscription.payment_method_summary
    assert summary is not None and str(summary.last_digits) == "4444"

    # The trial ends: the trial job leaves it to the new subscription, whose
    # first charge pays the first month.
    world.testbed.clock.move_to(trial_ends_at)
    world.testbed.clock.advance(hours=1)
    assert world.testbed.run_job(world.testbed.end_trials, "end_trials") == 0
    paid = deliver_stripe(
        world,
        "invoice.paid",
        "evt_test_0502",
        stripe_invoice(
            reload(world, second), "in_test_0502", subscription_id="sub_test_0002"
        ),
    )
    assert paid.outcome is PaymentWebhookOutcome.APPLIED
    assert world.testbed.subscription(world.business.id).status is (
        SubscriptionStatus.ACTIVE
    )
    # A late first charge of the replaced subscription is owed back.
    late = deliver_stripe(
        world,
        "invoice.paid",
        "evt_test_0503",
        stripe_invoice(reload(world, first), "in_test_0503"),
    )
    assert late.outcome is PaymentWebhookOutcome.REFUND_DUE
    assert [
        (invoice.kind, invoice.status)
        for invoice in world.testbed.invoices(world.business.id)
    ] == [(InvoiceKind.SERVICE_PERIOD, InvoiceStatus.PAID)]


def test_a_done_for_you_trial_replaces_its_card_without_a_second_fee() -> None:
    world = build_trial(ITALY, setup_option=SetupOption.DONE_FOR_YOU)
    first = setup_order(world)
    assert first.purpose is PaymentOrderPurpose.CHECKOUT  # it pays the setup fee
    deliver_stripe(
        world,
        "checkout.session.completed",
        "evt_test_0510",
        {**stripe_session(first, "paid"), "invoice": None},
    )
    [fee] = world.testbed.invoices(world.business.id)
    assert (fee.kind, fee.status) == (InvoiceKind.SETUP_FEE, InvoiceStatus.PAID)
    view = payment_method(world)
    assert view.can_save_card
    assert view.setup_fee_due is None

    second = setup_order(world)

    assert second.purpose is PaymentOrderPurpose.CARD_SETUP
    assert int(second.amount_minor) == 0
    form = world.testbed.stripe.checkout_sessions[-1]
    assert "line_items[1][price_data][unit_amount]" not in form
    assert [invoice.id for invoice in world.testbed.invoices(world.business.id)] == [
        fee.id
    ]
