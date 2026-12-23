"""
When a new card's Stripe charges start, and when no card can be saved: a
card page charges nothing now, so it must be finished before the first
automatic charge it sets up. No page opens from an hour before a paid
period or trial ends until its charge is booked, a page anchored less than
two days ahead expires before its anchor, and a month paid ahead in the
trial comes before the new card's first charge.
"""

import pytest
from typed_time_provider import Microseconds

from app.schemas.constants.billing import (
    BillingPeriod,
    SetupOption,
    SubscriptionStatus,
)
from app.schemas.constants.payments import PaymentWebhookOutcome
from app.schemas.exceptions.application_errors import ConflictError
from tests.billing.billing_settings import ITALY
from tests.billing.paid_world import PaidWorld, build_trial, checkout, payment_order
from tests.payments.payment_world import (
    MICROSECONDS_PER_SECOND,
    deliver_stripe,
    payment_method,
    save_card,
    setup_order,
    stripe_invoice,
    stripe_session,
)
from tests.payments.test_stripe_renewals import (
    build_stripe_subscription,
    decline_renewal,
)

MINUTE_MICROSECONDS: int = 60 * MICROSECONDS_PER_SECOND
# Checkout pages anchored near their first charge expire this much before it.
ANCHOR_EXPIRY_MARGIN_SECONDS: int = 10 * 60


def move_near(world: PaidWorld, instant: Microseconds, minutes: int) -> None:
    """The clock this many minutes after `instant` (before it when negative)."""

    world.testbed.clock.move_to(
        Microseconds(int(instant) + minutes * MINUTE_MICROSECONDS)
    )


@pytest.mark.parametrize(
    "billing_period", [BillingPeriod.MONTHLY, BillingPeriod.ANNUAL]
)
def test_a_new_card_in_a_trial_paid_ahead_is_charged_after_the_paid_period(
    billing_period: BillingPeriod,
) -> None:
    world = build_trial(ITALY, billing_period=billing_period)
    trial_ends_at = world.testbed.subscription(world.business.id).trial_ends_at
    assert trial_ends_at is not None
    # "Pay now" in the trial, without a card: the first period after the
    # trial is paid ahead, and Stripe charges again only when it ends.
    first = payment_order(world, checkout(world))
    paid_until = int(
        world.testbed.stripe.checkout_sessions[-1]["subscription_data[trial_end]"]
    )
    assert paid_until > int(trial_ends_at) // MICROSECONDS_PER_SECOND
    deliver_stripe(
        world, "checkout.session.completed", "evt_test_0400", stripe_session(first)
    )
    assert world.testbed.subscription(world.business.id).status is (
        SubscriptionStatus.TRIALING
    )
    world.testbed.clock.advance(days=3)

    setup_order(world)

    form = world.testbed.stripe.checkout_sessions[-1]
    assert int(form["subscription_data[trial_end]"]) == paid_until
    assert "line_items[1][price_data][unit_amount]" not in form


def test_no_card_is_saved_from_an_hour_before_the_renewal_until_it_is_booked() -> None:
    world, order = build_stripe_subscription()
    period_end = world.testbed.subscription(world.business.id).period_end
    move_near(world, period_end, -61)
    assert payment_method(world).can_save_card

    move_near(world, period_end, -59)
    assert not payment_method(world).can_save_card
    with pytest.raises(ConflictError):
        save_card(world)

    # The period ended and Stripe's renewal is not booked yet: still none.
    move_near(world, period_end, 10)
    assert not payment_method(world).can_save_card
    renewal = deliver_stripe(
        world, "invoice.paid", "evt_test_0410", stripe_invoice(order, "in_test_0410")
    )

    assert renewal.outcome is PaymentWebhookOutcome.APPLIED
    assert payment_method(world).can_save_card
    assert len(world.testbed.stripe.checkout_sessions) == 1


def test_a_card_page_near_its_first_charge_expires_before_it() -> None:
    world, _ = build_stripe_subscription()
    period_end = world.testbed.subscription(world.business.id).period_end
    world.testbed.clock.move_to(period_end)
    world.testbed.clock.advance(hours=-3)

    setup_order(world)

    form = world.testbed.stripe.checkout_sessions[-1]
    anchor = int(period_end) // MICROSECONDS_PER_SECOND
    assert int(form["subscription_data[billing_cycle_anchor]"]) == anchor
    assert form["subscription_data[proration_behavior]"] == "none"
    assert int(form["expires_at"]) == anchor - ANCHOR_EXPIRY_MARGIN_SECONDS
    assert "subscription_data[trial_end]" not in form


def test_a_card_page_days_before_its_first_charge_keeps_stripes_day() -> None:
    world, _ = build_stripe_subscription()

    setup_order(world)

    form = world.testbed.stripe.checkout_sessions[-1]
    assert "subscription_data[trial_end]" in form
    assert "expires_at" not in form


def test_a_trial_that_ended_waiting_for_its_first_charge_takes_no_new_card() -> None:
    world = build_trial(ITALY, setup_option=SetupOption.SELF_SERVE)
    first = setup_order(world)
    deliver_stripe(
        world,
        "checkout.session.completed",
        "evt_test_0420",
        {**stripe_session(first, "no_payment_required"), "invoice": None},
    )
    trial_ends_at = world.testbed.subscription(world.business.id).trial_ends_at
    assert trial_ends_at is not None
    move_near(world, trial_ends_at, 15)
    world.testbed.run_job(world.testbed.end_trials, "end_trials")

    assert world.testbed.subscription(world.business.id).status is (
        SubscriptionStatus.TRIALING
    )
    assert not payment_method(world).can_save_card
    with pytest.raises(ConflictError):
        save_card(world)


def test_paying_a_declined_charge_starts_the_new_charges_after_that_period() -> None:
    world, order = build_stripe_subscription()
    failed = decline_renewal(world, order)
    world.testbed.clock.advance(days=1)

    paid = payment_order(world, checkout(world))

    assert paid.invoice_ids == [failed.id]
    form = world.testbed.stripe.checkout_sessions[-1]
    assert form["line_items[1][price_data][unit_amount]"] == str(
        int(failed.amount_minor)
    )
    # The new subscription's first automatic charge is for the period after
    # the one this page pays, never that period again.
    assert int(form["subscription_data[trial_end]"]) == (
        int(failed.period_end) // MICROSECONDS_PER_SECOND
    )
    assert "subscription_data[billing_cycle_anchor]" not in form
