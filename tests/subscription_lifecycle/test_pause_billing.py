"""A seasonal pause: billed at its share of the price, leads only, back on time."""

import pytest

from app.schemas.constants.billing import InvoiceStatus, SubscriptionStatus
from app.schemas.constants.businesses import ServiceMode
from app.schemas.constants.subscription_lifecycle import SubscriptionEventKind
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.billing_cabinet import StartCheckoutCommand, StartCheckoutRequest
from app.schemas.dto.payment_methods import (
    PaymentMethodQuery,
    StartCardSetupCommand,
    StartCardSetupRequest,
)
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.utilities.billing.billing_periods import (
    add_calendar_months,
    to_local_calendar_day,
)
from tests.billing.grace_steps import enforce, pay_open_invoices
from tests.subscription_lifecycle.lifecycle_world import LifecycleWorld
from tests.subscription_lifecycle.pause_steps import (
    HOUR_MICROSECONDS,
    pause,
    pause_invoices,
    reach_pause_start,
    reach_period_end,
)


def test_a_pause_starts_when_the_paid_period_ends_and_stops_full_price_charges() -> (
    None
):
    world = LifecycleWorld()
    owner, business = world.paying_business()
    paid_until = world.current(business).period_end
    reference = world.current(business).provider_reference
    assert reference is not None

    overview = pause(world, owner, business, months=2)

    assert overview.subscription is not None
    assert overview.subscription.pause_starts_at == paid_until
    assert overview.subscription.pause_until == add_calendar_months(
        paid_until, 2, business.timezone
    )
    assert overview.subscription.has_auto_debit is False
    assert world.flitt.stopped_orders == [str(reference)]
    assert overview.subscription.status is SubscriptionStatus.ACTIVE
    # Full service until the paid period ends.
    assert world.run_pause_job() == 0
    assert world.business(business.id).service_mode is ServiceMode.FULL
    scheduled = [s for s in world.steps(business) if s.kind.value == "pause_scheduled"]
    assert len(scheduled) == 1 and scheduled[0].pause_months == 2


def italian_owner(world: LifecycleWorld, business: BusinessDocument) -> None:
    """The owner reads the business's notices in Italian."""

    stored = world.business(business.id)
    stored.owner_language = LanguageTag("it")
    world.business_repo.save(stored)


def test_billing_while_paused_bills_each_month_at_fifteen_percent() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    italian_owner(world, business)
    pause(world, owner, business, months=2)

    reach_pause_start(world, business)

    paused = world.current(business)
    assert paused.status is SubscriptionStatus.PAUSED
    assert world.business(business.id).service_mode is ServiceMode.LEADS_ONLY
    [first_month] = pause_invoices(world, business)
    assert first_month.status is InvoiceStatus.ISSUED
    assert int(first_month.subtotal_minor or first_month.amount_minor) == 16035
    assert first_month.period_start == paused.pause_starts_at
    assert first_month.period_end == paused.period_end
    assert any(
        "seasonal pause, requests only" in str(line.text)
        for line in first_month.line_texts
    )
    assert any(
        "è iniziata la pausa stagionale" in text for text in world.notifier.texts()
    )
    assert [s.kind for s in world.steps(business)][-1] is (
        SubscriptionEventKind.PAUSE_STARTED
    )

    # The grace job keeps a pause to requests only and bills no renewal.
    world.clock.advance(days=3)
    enforce(world)
    assert world.business(business.id).service_mode is ServiceMode.LEADS_ONLY
    assert len(world.invoices(business.id)) == len(world.open_invoices_of(business)) + 1

    reach_period_end(world, business)
    assert world.run_pause_job() == 1
    months = pause_invoices(world, business)
    assert len(months) == 2
    assert months[1].period_start == months[0].period_end
    # Running the job again bills nothing twice.
    world.run_pause_job()
    assert len(pause_invoices(world, business)) == 2


def test_a_paid_pause_month_keeps_the_pause_and_automatic_charges_start_after_it() -> (
    None
):
    world = LifecycleWorld()
    owner, business = world.paying_business()
    pause(world, owner, business, months=3)
    reach_pause_start(world, business)
    pause_until = world.current(business).pause_until
    assert pause_until is not None

    pay_open_invoices(world, owner, business, payment_id=7)

    recurring = world.flitt.checkout_orders[-1]["recurring_data"]
    assert isinstance(recurring, dict)
    assert recurring["start_time"] == str(
        to_local_calendar_day(pause_until, business.timezone)
    )
    paused = world.current(business)
    assert paused.status is SubscriptionStatus.PAUSED
    # A page opened during the pause fits it: its charges are kept.
    assert str(paused.provider_reference) == str(
        world.flitt.checkout_orders[-1]["order_id"]
    )
    assert world.business(business.id).service_mode is ServiceMode.LEADS_ONLY
    assert pause_invoices(world, business)[0].status is InvoiceStatus.PAID


def test_a_pause_month_left_unpaid_is_paid_later_at_its_share_of_the_price() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    pause(world, owner, business, months=2)
    reach_pause_start(world, business)
    reach_period_end(world, business)
    assert world.run_pause_job() == 1
    months = pause_invoices(world, business)
    assert [month.status for month in months] == [InvoiceStatus.ISSUED] * 2
    pause_until = world.current(business).pause_until
    assert pause_until is not None

    # In the second month the owner pays both: the first one ended unpaid.
    pay_open_invoices(world, owner, business, payment_id=7)

    sent = world.flitt.checkout_orders[-1]
    assert int(str(sent["amount"])) == sum(int(month.amount_minor) for month in months)
    assert [month.status for month in pause_invoices(world, business)] == [
        InvoiceStatus.PAID
    ] * 2
    recurring = sent["recurring_data"]
    assert isinstance(recurring, dict)
    assert recurring["start_time"] == str(
        to_local_calendar_day(pause_until, business.timezone)
    )
    assert world.current(business).status is SubscriptionStatus.PAUSED


def test_auto_resume_brings_full_service_back_when_the_pause_ends() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    italian_owner(world, business)
    pause(world, owner, business, months=1)
    reach_pause_start(world, business)
    pause_until = world.current(business).pause_until
    assert pause_until is not None

    world.clock.move_to(type(pause_until)(int(pause_until) + HOUR_MICROSECONDS))
    assert world.run_pause_job() == 1

    resumed = world.current(business)
    assert resumed.status is SubscriptionStatus.ACTIVE
    assert resumed.pause_starts_at is None and resumed.pause_until is None
    assert resumed.period_end == pause_until
    assert world.business(business.id).service_mode is ServiceMode.FULL
    assert any(
        "la pausa stagionale è finita" in text for text in world.notifier.texts()
    )
    last = world.steps(business)[-1]
    assert last.kind is SubscriptionEventKind.RESUMED and last.actor_id is None
    assert last.pause_until == pause_until

    # Automatic charges are off: a day later the renewal is billed in full
    # with the plan's grace.
    world.clock.advance(days=1, hours=1)
    enforce(world)
    renewal = world.invoices(business.id)[-1]
    assert int(renewal.subtotal_minor or renewal.amount_minor) == 106900
    assert renewal.period_start == pause_until
    assert world.current(business).status is SubscriptionStatus.PAST_DUE
    assert world.business(business.id).service_mode is ServiceMode.FULL


def test_a_late_job_resumes_a_pause_that_ran_out_without_billing_its_months() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    pause(world, owner, business, months=2)
    reach_pause_start(world, business)
    pause_until = world.current(business).pause_until
    assert pause_until is not None

    world.clock.move_to(type(pause_until)(int(pause_until) + 5 * HOUR_MICROSECONDS))
    world.run_pause_job()

    assert world.current(business).status is SubscriptionStatus.ACTIVE
    assert len(pause_invoices(world, business)) == 1


def test_a_scheduled_pause_leaves_nothing_to_pay_at_full_price() -> None:
    world = LifecycleWorld()
    owner, business = world.paying_business()
    pause(world, owner, business, months=1)
    issued = len(world.invoices(business.id))

    with pytest.raises(ConflictError):
        world.start_checkout.run(
            StartCheckoutCommand(
                user_id=owner.id,
                business_id=business.id,
                request=StartCheckoutRequest(),
            )
        )

    assert len(world.invoices(business.id)) == issued


def test_no_card_is_saved_while_a_pause_is_scheduled() -> None:
    # The pause stopped the automatic charges: a card saved now would start
    # full-price charges when the pause starts.
    world = LifecycleWorld()
    owner, business = world.paying_business()
    pause(world, owner, business, months=2)
    opened = len(world.flitt.checkout_orders)

    view = world.payments.get_payment_method.run(
        PaymentMethodQuery(user_id=owner.id, business_id=business.id)
    )

    assert not view.can_save_card
    with pytest.raises(ConflictError):
        world.payments.start_card_setup.run(
            StartCardSetupCommand(
                user_id=owner.id,
                business_id=business.id,
                request=StartCardSetupRequest(),
            )
        )
    assert len(world.flitt.checkout_orders) == opened
