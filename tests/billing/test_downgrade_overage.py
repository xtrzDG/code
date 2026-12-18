"""Paid voice minutes remain covered when the owner later buys a smaller package."""

import json
from contextlib import AbstractContextManager

import pytest
from typed_time_provider import Microseconds

from app.adapters.storage.persisted_document_codec import PersistedDocumentCodec
from app.schemas.constants.billing import BillingPeriod, InvoiceKind, PlanKey, UsageKind
from app.schemas.domain.billing import SubscriptionDocument
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_strings import DocumentCollectionName
from app.utilities.billing.billing_periods import add_calendar_months
from app.utilities.billing.voice_packages import voice_overage_in_window
from tests.admin_actions.action_steps import override
from tests.admin_actions.action_world import ActionWorld
from tests.billing.billing_settings import ITALY, MICROSECONDS_PER_DAY
from tests.billing.billing_testbed import BillingTestbed
from tests.billing.plan_steps import change_plan
from tests.billing.plan_steps import start_trial as start_plan_trial
from tests.billing.test_package_overage_billing import pay_ahead_and_end_trial
from tests.billing.usage_steps import SECONDS_IN_MINUTE, read_usage, start_trial


def test_closed_paid_month_is_not_repriced_after_repeated_plan_changes() -> None:
    testbed = BillingTestbed()
    owner, business = start_trial(testbed, ITALY)
    pay_ahead_and_end_trial(testbed, owner, business)
    period = testbed.subscription(business.id)
    testbed.record_usage(
        business.id,
        UsageKind.VOICE_SECONDS,
        2599 * SECONDS_IN_MINUTE,
        occurred_at=period.period_start,
    )
    testbed.clock.move_to(period.period_end)
    assert testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 0
    testbed.clock.advance(days=1)

    for plan in (PlanKey.CHAT, PlanKey.PLUS, PlanKey.CHAT):
        change_plan(testbed, owner, business, plan, BillingPeriod.MONTHLY)
        assert (
            testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 0
        )
    assert not any(
        i.kind is InvoiceKind.USAGE_OVERAGE for i in testbed.invoices(business.id)
    )


def test_only_new_overage_is_billed_after_a_mid_month_downgrade() -> None:
    testbed = BillingTestbed()
    owner, business = start_trial(testbed, ITALY)
    pay_ahead_and_end_trial(testbed, owner, business)
    period = testbed.subscription(business.id)
    before_change = Microseconds(int(period.period_start) + MICROSECONDS_PER_DAY)
    testbed.clock.move_to(Microseconds(int(before_change) + MICROSECONDS_PER_DAY))
    change_plan(testbed, owner, business, PlanKey.CHAT, BillingPeriod.MONTHLY)
    # Telemetry can arrive after the plan changes. Its date determines its coverage.
    testbed.record_usage(
        business.id,
        UsageKind.VOICE_SECONDS,
        2599 * SECONDS_IN_MINUTE,
        occurred_at=before_change,
    )
    testbed.record_usage(business.id, UsageKind.VOICE_SECONDS, 2 * SECONDS_IN_MINUTE)
    assert read_usage(testbed, owner, business).overage_voice_minutes == 2
    testbed.clock.move_to(period.period_end)
    assert testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 1
    [bill] = [
        i for i in testbed.invoices(business.id) if i.kind is InvoiceKind.USAGE_OVERAGE
    ]
    assert int(bill.amount_minor) == 70
    assert testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 0


def test_annual_payment_resets_the_allowance_each_month_after_a_downgrade() -> None:
    testbed = BillingTestbed()
    owner = testbed.add_user(email="owner@example.test")
    business = testbed.add_business(owner, ITALY)
    start_plan_trial(testbed, owner, business, PlanKey.PLUS, BillingPeriod.ANNUAL)
    pay_ahead_and_end_trial(testbed, owner, business)
    period = testbed.subscription(business.id)
    next_month = add_calendar_months(period.period_start, 1, business.timezone)
    testbed.record_usage(
        business.id,
        UsageKind.VOICE_SECONDS,
        8999 * SECONDS_IN_MINUTE,
        occurred_at=period.period_start,
    )
    testbed.clock.move_to(next_month)
    change_plan(testbed, owner, business, PlanKey.VOICE_AND_CHAT, BillingPeriod.ANNUAL)
    testbed.record_usage(business.id, UsageKind.VOICE_SECONDS, 2601 * SECONDS_IN_MINUTE)
    testbed.clock.move_to(
        add_calendar_months(period.period_start, 2, business.timezone)
    )

    assert testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 1
    [bill] = [
        invoice
        for invoice in testbed.invoices(business.id)
        if invoice.kind is InvoiceKind.USAGE_OVERAGE
    ]
    assert (bill.period_start, int(bill.amount_minor)) == (next_month, 35)


def test_a_pre_history_row_charges_only_usage_under_known_terms() -> None:
    testbed = BillingTestbed()
    _, business = start_trial(testbed, ITALY, PlanKey.CHAT)
    period = testbed.subscription(business.id)
    last_write = Microseconds(int(period.period_start) + MICROSECONDS_PER_DAY)
    old = period.model_dump(mode="json", exclude={"voice_package_history"})
    old.update(schema_version="5", updated_at=int(last_write))
    codec = PersistedDocumentCodec(
        SubscriptionDocument, DocumentCollectionName("subscriptions")
    )
    loaded = codec.decode(json.dumps(old))
    testbed.record_usage(
        business.id,
        UsageKind.VOICE_SECONDS,
        399 * SECONDS_IN_MINUTE,
        occurred_at=period.period_start,
    )
    testbed.record_usage(
        business.id, UsageKind.VOICE_SECONDS, 1, occurred_at=last_write
    )
    events = testbed.usage_event_repo.list_by_business_between(
        business.id, period.period_start, period.period_end
    )

    assert loaded.voice_package_history[0].effective_at == last_write
    assert (
        voice_overage_in_window(
            events,
            loaded.voice_package_history,
            period.period_start,
            period.period_end,
        )
        == 1
    )


def test_a_stale_subscription_cannot_overwrite_a_paid_plans_history() -> None:
    testbed = BillingTestbed()
    owner, business = start_trial(testbed, ITALY)
    pay_ahead_and_end_trial(testbed, owner, business)
    stale = testbed.subscription(business.id)
    change_plan(testbed, owner, business, PlanKey.PLUS, BillingPeriod.MONTHLY)
    with pytest.raises(ConflictError):
        testbed.subscription_repo.save(stale)
    assert testbed.subscription(business.id).plan_key is PlanKey.PLUS


@pytest.mark.parametrize("plus_seconds", [0, 1, 60])
def test_a_higher_plan_never_rewrites_earlier_overage(plus_seconds: int) -> None:
    testbed = BillingTestbed()
    owner, business = start_trial(testbed, ITALY)
    pay_ahead_and_end_trial(testbed, owner, business)
    period = testbed.subscription(business.id)
    testbed.record_usage(business.id, UsageKind.VOICE_SECONDS, 2700 * SECONDS_IN_MINUTE)
    assert read_usage(testbed, owner, business).overage_voice_minutes == 100

    testbed.clock.advance(days=1)
    change_plan(testbed, owner, business, PlanKey.PLUS, BillingPeriod.MONTHLY)
    if plus_seconds:
        testbed.record_usage(business.id, UsageKind.VOICE_SECONDS, plus_seconds)
    assert read_usage(testbed, owner, business).overage_voice_minutes == 100
    testbed.clock.advance(days=1)
    change_plan(testbed, owner, business, PlanKey.VOICE_AND_CHAT, BillingPeriod.MONTHLY)
    assert read_usage(testbed, owner, business).overage_voice_minutes == 100

    testbed.clock.move_to(period.period_end)
    assert testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 1
    [bill] = [
        i for i in testbed.invoices(business.id) if i.kind is InvoiceKind.USAGE_OVERAGE
    ]
    assert int(bill.amount_minor) == 3500


def test_an_admin_waiting_for_an_owner_switch_does_not_void_new_terms(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    world = ActionWorld()
    testbed = world.testbed
    take_lock = testbed.plan_change_lock.lock_for
    attempts: list[BusinessId] = []

    def owner_switches_first(business_id: BusinessId) -> AbstractContextManager[object]:
        attempts.append(business_id)
        if len(attempts) == 1:
            # After the admin's admission, before their turn under the shared lock.
            change_plan(
                testbed,
                world.owner,
                world.business,
                PlanKey.PLUS,
                BillingPeriod.MONTHLY,
            )
        return take_lock(business_id)

    monkeypatch.setattr(testbed.plan_change_lock, "lock_for", owner_switches_first)
    with pytest.raises(ConflictError, match="subscription changed"):
        override(world, world.accountant)
    assert attempts == [world.business.id, world.business.id]
    assert world.client().plan_key is PlanKey.PLUS
    assert testbed.subscription(world.business.id).plan_key is PlanKey.PLUS
    assert testbed.voice_agent_removals.business_ids == []
