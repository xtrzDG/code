"""
A card page (Flitt's zero-amount check) whose card arrives after the
subscription moved on is refused: its charges stop at once, its card is not
kept and the earlier charges, if any, run on. So is a Pay page whose
charges were set up for a price that changed since.
"""

from app.schemas.constants.billing import (
    BillingPeriod,
    PlanKey,
    SetupOption,
    SubscriptionStatus,
)
from app.schemas.constants.payments import PaymentStatus, PaymentWebhookOutcome
from app.schemas.dto.billing_cabinet import ChangePlanCommand, ChangePlanRequest
from tests.billing.paid_world import (
    PaidWorld,
    build_active_subscription,
    build_trial,
    checkout,
    payment_order,
)
from tests.payments.payment_world import (
    card_callback,
    confirm_card,
    reload,
    setup_order,
)
from tests.subscription_lifecycle.lifecycle_world import LifecycleWorld
from tests.subscription_lifecycle.pause_steps import pause


def change_to_chat(world: PaidWorld) -> None:
    """Another plan for the same monthly period: another price."""

    world.testbed.change_plan.run(
        ChangePlanCommand(
            user_id=world.owner.id,
            business_id=world.business.id,
            request=ChangePlanRequest(
                plan_key=PlanKey.CHAT,
                billing_period=BillingPeriod.MONTHLY,
            ),
        )
    )


def test_a_card_page_finished_after_the_trial_ended_unpaid_is_refused() -> None:
    world = build_trial(setup_option=SetupOption.SELF_SERVE)
    page = setup_order(world)
    world.testbed.clock.advance(days=15, hours=2)
    assert world.testbed.run_job(world.testbed.end_trials, "end_trials") == 1
    # Past due with no charges running: the open bill is paid instead.
    assert world.testbed.subscription(world.business.id).status is (
        SubscriptionStatus.PAST_DUE
    )

    assert confirm_card(world, page) is PaymentWebhookOutcome.IGNORED

    assert reload(world, page).status is PaymentStatus.EXPIRED
    assert world.testbed.flitt.stopped_orders == [str(page.id)]
    assert world.testbed.subscription(world.business.id).provider_reference is None


def test_a_card_page_finished_after_a_change_of_price_is_refused() -> None:
    world, running = build_active_subscription()
    page = setup_order(world)
    world.testbed.clock.advance(hours=1)
    change_to_chat(world)
    world.testbed.clock.advance(hours=1)

    assert confirm_card(world, page) is PaymentWebhookOutcome.IGNORED

    assert reload(world, page).status is PaymentStatus.EXPIRED
    assert world.testbed.flitt.stopped_orders == [str(running.id), str(page.id)]
    assert world.testbed.subscription(world.business.id).provider_reference is None


def test_a_card_page_finished_after_a_pause_was_scheduled_is_refused() -> None:
    testbed = LifecycleWorld()
    owner, business = testbed.paying_business()
    world = PaidWorld(testbed=testbed, owner=owner, business=business)
    [running] = testbed.payment_order_repo.list_by_business(business.id)
    page = setup_order(world)
    testbed.clock.advance(hours=1)
    pause(testbed, owner, business, months=1)
    testbed.clock.advance(hours=1)

    assert confirm_card(world, page) is PaymentWebhookOutcome.IGNORED

    assert reload(world, page).status is PaymentStatus.EXPIRED
    assert testbed.flitt.stopped_orders == [str(running.id), str(page.id)]
    paused = testbed.current(business)
    assert paused.provider_reference is None
    assert paused.pause_starts_at is not None


def test_a_pay_page_finished_after_a_change_of_price_starts_no_charges() -> None:
    world = build_trial(setup_option=SetupOption.SELF_SERVE)
    page = payment_order(world, checkout(world))
    world.testbed.clock.advance(hours=1)
    change_to_chat(world)
    world.testbed.clock.advance(hours=1)

    receipt = world.testbed.deliver_flitt_callback(
        card_callback(world, page, "approved", 9)
    )

    # The month it paid for at the old price was voided by the change.
    assert receipt.outcome is PaymentWebhookOutcome.REFUND_DUE
    assert world.testbed.flitt.stopped_orders == [str(page.id)]
    assert world.testbed.subscription(world.business.id).provider_reference is None
