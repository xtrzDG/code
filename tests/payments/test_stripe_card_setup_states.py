"""
A Stripe card page finished after the subscription moved on (cancelled,
another plan, a charge declined): the page stays open for hours, so its card
is checked again when it arrives, and a page that no longer fits starts no
charges. The subscription it started at Stripe is cancelled at once.
"""

from app.schemas.constants.billing import (
    BillingPeriod,
    InvoiceStatus,
    SetupOption,
    SubscriptionStatus,
)
from app.schemas.constants.payments import PaymentStatus, PaymentWebhookOutcome
from app.schemas.domain.payments import PaymentOrderDocument
from app.schemas.dto.billing_cabinet import (
    CancelSubscriptionCommand,
    ChangePlanCommand,
    ChangePlanRequest,
)
from app.schemas.dto.payments import PaymentWebhookReceipt
from app.schemas.typings.billing.strings import PaymentProviderReference
from tests.billing.billing_settings import ITALY
from tests.billing.paid_world import PaidWorld, build_trial, checkout, payment_order
from tests.billing.stripe_sandbox import MASTERCARD
from tests.payments.payment_world import (
    deliver_stripe,
    payment_method,
    reload,
    setup_order,
    stripe_invoice,
    stripe_session,
)
from tests.payments.test_stripe_renewals import (
    build_stripe_subscription,
    decline_renewal,
    run_dunning,
)


def finish_card_page(
    world: PaidWorld, setup: PaymentOrderDocument, event_id: str
) -> PaymentWebhookReceipt:
    """Stripe says the card page finished: a second subscription, a new card."""

    world.testbed.stripe.payment_method = MASTERCARD
    return deliver_stripe(
        world,
        "checkout.session.completed",
        event_id,
        {
            **stripe_session(setup, "no_payment_required", "sub_test_0002"),
            "customer": "cus_test_0002",
            "invoice": None,
        },
    )


def test_a_card_page_finished_after_cancelling_starts_no_charges() -> None:
    world, _ = build_stripe_subscription()
    period_end = world.testbed.subscription(world.business.id).period_end
    setup = setup_order(world)
    world.testbed.cancel_subscription.run(
        CancelSubscriptionCommand(user_id=world.owner.id, business_id=world.business.id)
    )

    receipt = finish_card_page(world, setup, "evt_test_0310")

    assert receipt.outcome is PaymentWebhookOutcome.IGNORED
    # The subscription Stripe started for the late card is stopped at once.
    assert world.testbed.stripe.cancelled_subscriptions == [
        "sub_test_0001",
        "sub_test_0002",
    ]
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.status is SubscriptionStatus.CANCELLED
    assert subscription.provider_reference is None
    assert subscription.payment_method_summary is None
    assert not payment_method(world).has_auto_debit
    stored = reload(world, setup)
    assert stored.status is PaymentStatus.EXPIRED
    assert stored.is_initial_payment_settled
    assert stored.sealed_card_token is None

    # Had Stripe charged it all the same, the money would be owed back.
    world.testbed.clock.move_to(period_end)
    late = deliver_stripe(
        world,
        "invoice.paid",
        "evt_test_0311",
        stripe_invoice(stored, "in_test_0311", subscription_id="sub_test_0002"),
    )
    assert late.outcome is PaymentWebhookOutcome.REFUND_DUE


def test_a_card_page_opened_before_a_plan_change_is_not_kept() -> None:
    world, order = build_stripe_subscription()
    setup = setup_order(world)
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

    receipt = finish_card_page(world, setup, "evt_test_0320")

    # The page's charges were monthly at the old price: none of them start.
    assert receipt.outcome is PaymentWebhookOutcome.IGNORED
    assert world.testbed.stripe.cancelled_subscriptions == [
        "sub_test_0001",
        "sub_test_0002",
    ]
    changed = world.testbed.subscription(world.business.id)
    assert changed.billing_period is BillingPeriod.ANNUAL
    assert changed.provider_reference is None
    assert reload(world, setup).status is PaymentStatus.EXPIRED
    assert reload(world, order).schedule_reference == PaymentProviderReference(
        "sub_test_0001"
    )


def test_a_card_page_finished_during_stripe_retries_leaves_the_retried_one() -> None:
    world, order = build_stripe_subscription()
    period_end = world.testbed.subscription(world.business.id).period_end
    world.testbed.clock.move_to(period_end)
    world.testbed.clock.advance(hours=-3)
    setup = setup_order(world)
    failed = decline_renewal(world, order)
    world.testbed.clock.advance(hours=2)

    receipt = finish_card_page(world, setup, "evt_test_0300")

    # The retries pay the declined invoice of the subscription that runs:
    # the late card's subscription is stopped instead of that one.
    assert receipt.outcome is PaymentWebhookOutcome.IGNORED
    assert world.testbed.stripe.cancelled_subscriptions == ["sub_test_0002"]
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.status is SubscriptionStatus.PAST_DUE
    assert subscription.provider_reference == PaymentProviderReference("sub_test_0001")
    summary = subscription.payment_method_summary
    assert summary is not None
    assert str(summary.last_digits) == "4242"

    world.testbed.clock.advance(days=1)
    assert run_dunning(world) == 1
    paid = deliver_stripe(
        world,
        "invoice.paid",
        "evt_test_0301",
        stripe_invoice(order, "in_test_0010", attempt_count=2),
    )

    assert paid.outcome is PaymentWebhookOutcome.APPLIED
    [retried] = [
        invoice
        for invoice in world.testbed.invoices(world.business.id)
        if invoice.id == failed.id
    ]
    assert retried.status is InvoiceStatus.PAID
    assert world.testbed.subscription(world.business.id).status is (
        SubscriptionStatus.ACTIVE
    )


def test_a_card_page_whose_notice_comes_after_the_renewal_is_not_kept() -> None:
    world, order = build_stripe_subscription()
    period_end = world.testbed.subscription(world.business.id).period_end
    world.testbed.clock.move_to(period_end)
    world.testbed.clock.advance(hours=-3)
    setup = setup_order(world)
    world.testbed.clock.advance(hours=4)
    renewal = deliver_stripe(
        world, "invoice.paid", "evt_test_0340", stripe_invoice(order, "in_test_0340")
    )
    assert renewal.outcome is PaymentWebhookOutcome.APPLIED

    # The earlier charges paid the period the late card's first charge was
    # set up for: that charge would pay it again.
    receipt = finish_card_page(world, setup, "evt_test_0341")

    assert receipt.outcome is PaymentWebhookOutcome.IGNORED
    assert world.testbed.stripe.cancelled_subscriptions == ["sub_test_0002"]
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.provider_reference == PaymentProviderReference("sub_test_0001")


def test_a_card_page_opened_before_paying_ahead_in_the_trial_is_not_kept() -> None:
    world = build_trial(ITALY, setup_option=SetupOption.SELF_SERVE)
    setup = setup_order(world)
    world.testbed.clock.advance(hours=1)
    paid = payment_order(world, checkout(world))
    deliver_stripe(
        world, "checkout.session.completed", "evt_test_0350", stripe_session(paid)
    )

    receipt = finish_card_page(world, setup, "evt_test_0351")

    # Its charges would start at the trial's end, inside the month paid ahead.
    assert receipt.outcome is PaymentWebhookOutcome.IGNORED
    assert world.testbed.stripe.cancelled_subscriptions == ["sub_test_0002"]
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.status is SubscriptionStatus.TRIALING
    assert subscription.provider_reference == PaymentProviderReference("sub_test_0001")


def test_a_card_page_that_still_fits_takes_over_after_a_wait() -> None:
    world, _ = build_stripe_subscription()
    setup = setup_order(world)
    world.testbed.clock.advance(hours=20)

    receipt = finish_card_page(world, setup, "evt_test_0330")

    assert receipt.outcome is PaymentWebhookOutcome.APPLIED
    assert world.testbed.stripe.cancelled_subscriptions == ["sub_test_0001"]
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.provider_reference == PaymentProviderReference("sub_test_0002")
    assert reload(world, setup).status is PaymentStatus.APPROVED
