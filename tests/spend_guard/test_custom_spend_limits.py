"""The guard uses a paid, live custom package, with all outside brakes intact."""

from datetime import timedelta

import pytest
from typed_time_provider import Microseconds

from app.schemas.constants.billing import (
    BillingPeriod,
    PlanKey,
    SubscriptionStatus,
    UsageKind,
)
from app.schemas.constants.spend import SpendLevel
from app.schemas.domain.billing import SubscriptionDocument, VolumePackage
from app.schemas.typings.billing.constrained_integers import (
    IncludedDialogs,
    IncludedVoiceMinutes,
    MoneyAmountMinor,
)
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from tests.spend_guard.platform_brake_helpers import (
    budget_settings,
    pause,
    spend_elsewhere,
)
from tests.spend_guard.spend_world import DOLLAR, NOON, build_spend_world, micros
from tests.spend_guard.test_spend_limits import check


def large_subscription(business_id: BusinessId) -> SubscriptionDocument:
    package = VolumePackage(
        minutes=IncludedVoiceMinutes(18_000),
        dialogs=IncludedDialogs(10_000),
        monthly_minor=MoneyAmountMinor(428900),
        overage_minor=MoneyAmountMinor(23),
    )
    return SubscriptionDocument(
        business_id=business_id,
        plan_key=PlanKey.VOICE_AND_CHAT,
        billing_period=BillingPeriod.MONTHLY,
        price_minor=package.monthly_minor,
        currency_code=CurrencyCode("USD"),
        status=SubscriptionStatus.ACTIVE,
        custom_volume=package,
        period_start=micros(NOON - timedelta(days=7)),
        period_end=micros(NOON + timedelta(days=23)),
    )


def test_paid_volume_changes_default_brakes_and_respects_manual_and_global_stops() -> (
    None
):
    world = build_spend_world(PlanKey.VOICE_AND_CHAT, budget_settings(200))
    world.subscriptions.save(large_subscription(world.business.id))
    world.spend(UsageKind.LLM_INPUT_TOKENS, 1, 160 * DOLLAR)
    verdict = check(world)
    # Monthly planned cost rounds to USD 1,942.83, at 5x / 15x its daily share.
    assert verdict.limits.hard_limit_micro_usd == 64_761_000 * 15
    assert verdict.limits.soft_limit_micro_usd == 64_761_000 * 5
    assert verdict.level is SpendLevel.NORMAL
    world.set_limits(None, 100 * DOLLAR)
    assert check(world).level is SpendLevel.HARD_LIMIT
    world.set_limits(10 * DOLLAR, None)
    assert check(world).level is SpendLevel.SOFT_LIMIT
    pause(world)
    assert check(world).level is SpendLevel.HARD_LIMIT
    pause(world, False)
    world = build_spend_world(PlanKey.VOICE_AND_CHAT, budget_settings(50))
    world.subscriptions.save(large_subscription(world.business.id))
    spend_elsewhere(world, 80 * DOLLAR)
    assert check(world).level is SpendLevel.HARD_LIMIT


@pytest.mark.parametrize(
    "status",
    [
        SubscriptionStatus.INCOMPLETE,
        SubscriptionStatus.TRIALING,
        SubscriptionStatus.PAUSED,
        SubscriptionStatus.PAST_DUE,
        SubscriptionStatus.CANCELLED,
    ],
)
def test_unpaid_or_expired_volume_cannot_raise_a_default(
    status: SubscriptionStatus,
) -> None:
    world = build_spend_world(PlanKey.VOICE_AND_CHAT)
    defaults = check(world).limits
    subscription = large_subscription(world.business.id)
    subscription.status = status
    subscription.period_end = micros(NOON)
    subscription.grace_until = micros(NOON)
    world.subscriptions.save(subscription)
    assert check(world).limits == defaults


def test_paid_cancellation_lasts_only_to_the_boundary_and_latest_fixed_wins() -> None:
    world = build_spend_world(PlanKey.VOICE_AND_CHAT)
    fixed = check(world).limits
    subscription = large_subscription(world.business.id)
    subscription.status = SubscriptionStatus.CANCELLED
    world.subscriptions.save(subscription)
    assert check(world).limits != fixed
    subscription.period_end = micros(NOON)
    world.subscriptions.save(subscription)
    assert check(world).limits == fixed
    subscription.status = SubscriptionStatus.ACTIVE
    world.subscriptions.save(subscription)
    replacement = large_subscription(world.business.id)
    replacement.created_at = Microseconds(int(subscription.created_at) + 1)
    replacement.custom_volume = None
    world.subscriptions.save(replacement)
    assert check(world).limits == fixed
