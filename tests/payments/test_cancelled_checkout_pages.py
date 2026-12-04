"""
A payment page finished after the owner cancelled, or closed the business,
starts nothing: the subscription stays cancelled, the page's charges stop
at once and its money is owed back. A page opened after a cancellation
(paying again) still resumes the subscription, and so does paying while a
business closes for non-payment. A repeated attempt of a payment keeps what
an earlier attempt applied.
"""

import pytest
from typed_time_provider import Microseconds

from app.schemas.constants.billing import InvoiceStatus, SubscriptionStatus
from app.schemas.constants.business_closures import BusinessClosureReason
from app.schemas.constants.businesses import BusinessStatus
from app.schemas.constants.payments import PaymentWebhookOutcome
from app.schemas.domain.business_closures import BusinessClosureDocument
from app.schemas.dto.billing import Money
from app.schemas.dto.billing_cabinet import CancelSubscriptionCommand
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.billing.strings import PaymentProviderReference
from app.use_cases.billing.payment_webhook.card_on_file_recording import (
    apply_card_setup,
)
from app.use_cases.billing.payment_webhook.payment_page_fit import (
    is_checkout_schedule_current,
)
from app.use_cases.shared.recurring_charges import stop_recurring_charges
from app.utilities.business_closures.closure_identity import closure_id_for
from tests.billing.billing_settings import ITALY
from tests.billing.paid_world import PaidWorld, build_trial, checkout, payment_order
from tests.payments.payment_world import (
    card_callback,
    deliver_stripe,
    reload,
    setup_order,
    stripe_session,
)
from tests.payments.test_dunning_retries import build_declined_charge

DAY_MICROSECONDS: int = 24 * 60 * 60 * 1_000_000


def cancel(world: PaidWorld) -> None:
    world.testbed.cancel_subscription.run(
        CancelSubscriptionCommand(user_id=world.owner.id, business_id=world.business.id)
    )


def close_business(world: PaidWorld, reason: BusinessClosureReason) -> None:
    """A closure opens; an owner's also stops billing (ClosureEffects.stop_billing)."""

    now = world.testbed.clock.now()
    world.testbed.business_closure_repo.open(
        BusinessClosureDocument(
            id=closure_id_for(world.business.id),
            business_id=world.business.id,
            reason=reason,
            requested_at=now,
            delete_after=Microseconds(int(now) + 30 * DAY_MICROSECONDS),
            status_before=BusinessStatus.LIVE,
            created_at=now,
            updated_at=now,
        )
    )
    if reason is BusinessClosureReason.OWNER_REQUEST:
        subscription = world.testbed.subscription(world.business.id)
        stop_recurring_charges(
            world.testbed.payment_gateway,
            world.testbed.payment_order_repo,
            subscription,
        )
        subscription.status = SubscriptionStatus.CANCELLED
        subscription.grace_until = None
        world.testbed.subscription_repo.save(subscription)


def test_a_pay_page_finished_after_cancelling_keeps_the_subscription_cancelled() -> (
    None
):
    # To pay the declined month and leave, the owner opens Pay, then cancels.
    world, running, _ = build_declined_charge()
    page = payment_order(world, checkout(world))
    world.testbed.clock.advance(hours=1)
    cancel(world)
    world.testbed.clock.advance(hours=1)

    receipt = world.testbed.deliver_flitt_callback(
        card_callback(world, page, "approved", 9)
    )

    # The cancel voided the bills it paid for: the money is owed back, and
    # nothing is charged again.
    assert receipt.outcome is PaymentWebhookOutcome.REFUND_DUE
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.status is SubscriptionStatus.CANCELLED
    assert subscription.provider_reference is None
    assert subscription.payment_method_summary is None
    assert world.testbed.flitt.stopped_orders == [str(running.id), str(page.id)]
    assert all(
        invoice.status is InvoiceStatus.VOID
        for invoice in world.testbed.invoices(world.business.id)
        if invoice.id in page.invoice_ids
    )
    assert reload(world, page).is_refund_due


def test_a_trial_setup_fee_page_finished_after_cancelling_starts_nothing() -> None:
    world = build_trial(ITALY)
    # The done-for-you trial's card page also takes the setup fee now.
    page = setup_order(world)
    world.testbed.clock.advance(hours=1)
    cancel(world)
    world.testbed.clock.advance(hours=1)

    receipt = deliver_stripe(
        world, "checkout.session.completed", "evt_test_0720", stripe_session(page)
    )

    # As a card page that charges nothing: the trial stays cancelled, the
    # page's Stripe subscription is cancelled and the fee is owed back.
    assert receipt.outcome is PaymentWebhookOutcome.REFUND_DUE
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.status is SubscriptionStatus.CANCELLED
    assert subscription.provider_reference is None
    assert subscription.payment_method_summary is None
    assert world.testbed.stripe.cancelled_subscriptions == ["sub_test_0001"]
    assert [
        invoice.status for invoice in world.testbed.invoices(world.business.id)
    ] == [InvoiceStatus.VOID]


def test_a_pay_page_finished_after_closing_the_business_charges_nothing() -> None:
    world = build_trial()
    page = payment_order(world, checkout(world))
    world.testbed.clock.advance(hours=1)
    close_business(world, BusinessClosureReason.OWNER_REQUEST)
    world.testbed.clock.advance(hours=1)

    receipt = world.testbed.deliver_flitt_callback(
        card_callback(world, page, "approved", 9)
    )

    assert receipt.outcome is PaymentWebhookOutcome.REFUND_DUE
    subscription = world.testbed.subscription(world.business.id)
    assert subscription.status is SubscriptionStatus.CANCELLED
    assert subscription.provider_reference is None
    assert world.testbed.flitt.stopped_orders == [str(page.id)]
    assert all(
        invoice.status is not InvoiceStatus.PAID
        for invoice in world.testbed.invoices(world.business.id)
    )


def test_paying_while_the_business_closes_for_non_payment_keeps_it() -> None:
    world = build_trial()
    page = payment_order(world, checkout(world))
    world.testbed.clock.advance(hours=1)
    close_business(world, BusinessClosureReason.UNPAID_SUBSCRIPTION)
    world.testbed.clock.advance(hours=1)

    receipt = world.testbed.deliver_flitt_callback(
        card_callback(world, page, "approved", 9)
    )

    assert receipt.outcome is PaymentWebhookOutcome.APPLIED
    assert world.testbed.subscription(world.business.id).provider_reference == (
        PaymentProviderReference(str(page.id))
    )


def test_a_repeated_attempt_keeps_the_charges_an_earlier_one_adopted() -> None:
    world = build_trial()
    page = payment_order(world, checkout(world))
    subscription = world.testbed.subscription(world.business.id)
    other_price = Money(
        amount_minor=MoneyAmountMinor(int(page.recurring_amount_minor) + 100),
        currency_code=page.currency_code,
    )
    assert not is_checkout_schedule_current(
        page, subscription, [], other_price, [], None
    )

    # An earlier attempt adopted the page's charges before it failed.
    subscription.provider_reference = PaymentProviderReference(str(page.id))

    assert is_checkout_schedule_current(page, subscription, [], other_price, [], None)


def test_a_repeated_card_setup_attempt_keeps_the_charges_it_adopted() -> None:
    world, _, _ = build_declined_charge()
    setup = setup_order(world)
    subscription = world.testbed.subscription(world.business.id)
    # An earlier attempt adopted the card's charges; the subscription has
    # since moved on (cancelled), which would refuse a new setup.
    subscription.provider_reference = PaymentProviderReference(str(setup.id))
    subscription.status = SubscriptionStatus.CANCELLED
    stopped = list(world.testbed.flitt.stopped_orders)

    outcome = apply_card_setup(
        world.testbed.payment_gateway,
        world.testbed.payment_order_repo,
        setup,
        subscription,
        [],
        Money(
            amount_minor=setup.recurring_amount_minor,
            currency_code=setup.currency_code,
        ),
    )

    assert outcome is PaymentWebhookOutcome.APPLIED
    assert world.testbed.flitt.stopped_orders == stopped


def test_a_first_payment_applied_again_after_a_failure_is_not_owed_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = build_trial()
    page = payment_order(world, checkout(world))
    earnings = world.testbed.referral_earnings
    record = earnings.record_paid_invoices
    calls: list[int] = []

    def fail_once(*args: object, **kwargs: object) -> None:
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("storage unavailable")
        record(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(earnings, "record_paid_invoices", fail_once)
    callback = world.testbed.callback_parameters(page, "approved", payment_id=1)
    # The first attempt saved the bills as paid, then failed.
    with pytest.raises(RuntimeError):
        world.testbed.deliver_flitt_callback(callback)

    receipt = world.testbed.deliver_flitt_callback(callback)

    # The queue's retry of the same payment counts the bills it paid.
    assert receipt.outcome is PaymentWebhookOutcome.APPLIED
    assert not reload(world, page).is_refund_due
