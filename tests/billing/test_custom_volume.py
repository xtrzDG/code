"""Custom quotes, persisted allowances, approval and renewal through the real flows."""

from decimal import Decimal

import pytest

from app.registries.billing.plan_registry import PlanRegistry
from app.schemas.constants.billing import BillingPeriod, InvoiceKind, PlanKey, UsageKind
from app.schemas.dto.billing import Money
from app.schemas.dto.billing_cabinet import (
    ChangePlanCommand,
    ChangePlanRequest,
    StartTrialCommand,
    StartTrialRequest,
    SubscribeCommand,
    SubscribeRequest,
)
from app.schemas.dto.custom_volume import VolumeChoice, VolumeRules
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.billing.constrained_integers import (
    IncludedDialogs,
    IncludedVoiceMinutes,
    MoneyAmountMinor,
)
from app.schemas.typings.brands.prefixed_id import BrandId
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.use_cases.shared.custom_volume import (
    catalog_volume_rules,
    volume_price,
    volume_rules,
)
from tests.billing.billing_settings import USA
from tests.billing.billing_testbed import BillingTestbed
from tests.billing.plan_steps import change_plan
from tests.billing.subscribe_world import World
from tests.billing.usage_steps import read_usage

BASE = PlanKey.VOICE_AND_CHAT


def rules_for(currency: str = "USD") -> VolumeRules:
    rules = catalog_volume_rules(PlanRegistry(), CurrencyCode(currency))
    assert rules is not None
    return rules


def choose(minutes: int, chats: int, currency: str = "USD") -> VolumeChoice:
    m, c = IncludedVoiceMinutes(minutes), IncludedDialogs(chats)
    rules = rules_for(currency)
    return VolumeChoice(
        minutes=m,
        dialogs=c,
        expected_price=volume_price(rules, m, c),
        expected_overage_minor=rules.overage_minor,
    )


@pytest.mark.parametrize(
    ("minutes", "dialogs", "dollars"),
    [
        (0, 1, 49),
        (1, 0, 49),
        (450, 300, 119),
        (1000, 0, 239),
        (780, 1000, 209),
        (2600, 2500, 649),
        (9000, 5000, 2139),
    ],
)
def test_fee_is_part_of_the_cost_and_the_next_friendly_price_is_minimal(
    minutes: int, dialogs: int, dollars: int
) -> None:
    price = choose(minutes, dialogs).expected_price
    assert price.amount_minor == dollars * 100
    cost = (
        Decimal("0.0965") * minutes
        + Decimal("0.008") * dialogs
        + Decimal("1.15")
        + Decimal("0.30")
    )
    assert dollars >= Decimal("2.2") * (cost + Decimal("0.029") * dollars)
    lower = dollars - 10
    assert lower < 49 or lower < Decimal("2.2") * (cost + Decimal("0.029") * lower)
    assert rules_for().overage_minor == 23


@pytest.mark.parametrize("currency", ["USD", "EUR", "GEL", "AMD", "ILS", "KZT", "PLN"])
def test_equal_or_larger_cannot_undercut_an_existing_plan(currency: str) -> None:
    rules = rules_for(currency)
    for floor in rules.floors:
        for delta in [0, 1]:
            quote = choose(
                int(floor.minutes) + delta, int(floor.dialogs) + delta, currency
            )
            assert quote.expected_price.amount_minor >= floor.amount_minor
            assert quote.expected_price.currency_code == currency


def test_even_a_future_expensive_catalogue_tier_sets_a_floor() -> None:
    original = rules_for()
    floor = original.floors[0].model_copy(
        update={"amount_minor": MoneyAmountMinor(900_000)}
    )
    rules = original.model_copy(update={"floors": [floor]})
    assert volume_price(rules, floor.minutes, floor.dialogs).amount_minor == 900_000


@pytest.mark.parametrize(("minutes", "chats"), [(0, 0), (18001, 0), (0, 10001)])
def test_volume_outside_self_service_has_no_price(minutes: int, chats: int) -> None:
    with pytest.raises(ValidationFailedError):
        choose(minutes, chats)
    assert choose(18000, 10000).expected_price.amount_minor > 0


def test_six_locations_need_sales_even_for_a_small_package() -> None:
    w = World()
    brand = BrandId()
    for count in range(1, 7):
        business = w.testbed.add_business(w.owner, name=f"Branch {count}")
        business.brand_id = brand
        w.testbed.business_repo.save(business)
        result = volume_rules(
            w.testbed.plan_registry,
            w.testbed.business_repo,
            business,
            business.currency_code,
        )
        assert (result is None) == (count > 5)


@pytest.mark.parametrize(
    ("key", "period", "currency", "minor"),
    [
        (BASE, BillingPeriod.MONTHLY, "GEL", 1),
        (BASE, BillingPeriod.MONTHLY, "USD", 11900),
        (BASE, BillingPeriod.ANNUAL, "GEL", 31892),
        (PlanKey.CHAT, BillingPeriod.MONTHLY, "GEL", 31892),
    ],
)
def test_an_invalid_quote_cannot_create_bills_or_open_checkout(
    key: PlanKey, period: BillingPeriod, currency: str, minor: int
) -> None:
    w = World()
    selection = VolumeChoice(
        expected_overage_minor=rules_for(currency).overage_minor,
        minutes=IncludedVoiceMinutes(450),
        dialogs=IncludedDialogs(300),
        expected_price=Money(
            amount_minor=MoneyAmountMinor(minor), currency_code=CurrencyCode(currency)
        ),
    )
    with pytest.raises(ValidationFailedError):
        w.testbed.subscribe.execute(
            SubscribeCommand(
                user_id=w.owner.id,
                business_id=w.business.id,
                request=SubscribeRequest(
                    plan_key=key, billing_period=period, custom_volume=selection
                ),
            )
        )
    assert not w.testbed.subscription_repo.list_by_business(w.business.id)
    assert not w.testbed.invoices(w.business.id)
    assert not w.testbed.flitt.checkout_orders


def test_volume_bills_and_renews_at_the_accepted_price() -> None:
    w = World()
    choice = choose(450, 300, "GEL")
    session = w.testbed.subscribe.execute(
        SubscribeCommand(
            user_id=w.owner.id,
            business_id=w.business.id,
            request=SubscribeRequest(plan_key=BASE, custom_volume=choice),
        )
    )
    order = w.testbed.payment_order_repo.get(session.payment_order_id)
    assert order is not None
    assert order.recurring_amount_minor == 31_892
    assert w.testbed.flitt.checkout_orders[0]["amount"] == 31_892
    w.pay(session)
    first = w.testbed.subscription(w.business.id)
    assert first.custom_volume is not None
    assert first.custom_volume.minutes == 450
    assert first.custom_volume.dialogs == 300
    w.testbed.clock.move_to(first.period_end)
    w.testbed.clock.advance(hours=2)
    w.testbed.deliver_flitt_callback(
        {
            **w.testbed.callback_parameters(
                order, "approved", payment_id=2, amount=31892
            ),
            "order_id": f"{order.id}_2",
            "parent_order_id": str(order.id),
        }
    )
    renewed = w.testbed.subscription(w.business.id)
    assert renewed.custom_volume == first.custom_volume
    assert renewed.period_start == first.period_end
    assert [int(i.amount_minor) for i in w.testbed.invoices(w.business.id)] == [
        31892,
        31892,
    ]


def test_same_key_resize_and_downgrade_preserve_prior_coverage_and_custom_rate() -> (
    None
):
    bed = BillingTestbed()
    owner = bed.add_user(email="volume@example.test")
    business = bed.add_business(owner, USA)
    initial = choose(450, 300)
    view = bed.start_trial.run(
        StartTrialCommand(
            user_id=owner.id,
            business_id=business.id,
            request=StartTrialRequest(plan_key=BASE, custom_volume=initial),
        )
    )
    assert view.subscription and view.subscription.custom_volume == initial
    assert view.subscription.plan_name == "Custom volume"
    assert view.usage and view.usage.included_dialogs == 300
    bed.record_usage(business.id, UsageKind.VOICE_SECONDS, 399 * 60)
    bed.clock.advance(days=1)
    for minutes in [101, 100]:
        bed.clock.advance(hours=1)
        choice = choose(minutes, 100)
        changed = bed.change_plan.run(
            ChangePlanCommand(
                user_id=owner.id,
                business_id=business.id,
                request=ChangePlanRequest(
                    plan_key=BASE,
                    billing_period=BillingPeriod.MONTHLY,
                    custom_volume=choice,
                ),
            )
        )
        assert changed.usage and changed.usage.included_voice_minutes == minutes
    bed.record_usage(business.id, UsageKind.VOICE_SECONDS, 120)
    usage = read_usage(bed, owner, business)
    assert usage.overage_voice_minutes == 2
    assert usage.overage_cost.money.amount_minor == 46
    assert len(bed.subscription(business.id).voice_package_history) == 3
    # Terms apply inclusively. Keep the earlier calls strictly before the switch.
    bed.clock.advance(hours=1)
    fixed = change_plan(bed, owner, business, BASE, BillingPeriod.MONTHLY)
    assert fixed.subscription and fixed.subscription.custom_volume is None
    assert fixed.usage and fixed.usage.overage_cost.money.amount_minor == 46
    assert (
        fixed.usage
        and fixed.usage.included_voice_minutes
        == bed.plan_registry.get(BASE).included_voice_minutes
    )


def test_paid_overage_uses_stored_custom_price_and_is_idempotent() -> None:
    w = World()
    choice = choose(50, 150, "GEL")
    session = w.testbed.subscribe.execute(
        SubscribeCommand(
            user_id=w.owner.id,
            business_id=w.business.id,
            request=SubscribeRequest(plan_key=BASE, custom_volume=choice),
        )
    )
    w.pay(session)
    paid = w.testbed.subscription(w.business.id)
    w.testbed.record_usage(w.business.id, UsageKind.VOICE_SECONDS, 52 * 60)
    w.testbed.clock.move_to(paid.period_end)
    job = w.testbed.invoice_usage_overage
    assert w.testbed.run_job(job, "invoice_usage_overage") == 1
    assert w.testbed.run_job(job, "invoice_usage_overage") == 0
    [bill] = [
        i
        for i in w.testbed.invoices(w.business.id)
        if i.kind is InvoiceKind.USAGE_OVERAGE
    ]
    assert bill.amount_minor == 122
