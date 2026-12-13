"""Every shelf price, including minute overage, is explicit in the launch catalogue."""

from decimal import Decimal

import pytest

from app.registries.billing.plan_registry import PlanRegistry
from app.schemas.constants.billing import BillingPeriod, SetupOption
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.use_cases.shared.subscription_pricing import price_subscription
from app.utilities.billing.provider_unit_costs import (
    CHAT_USD_PER_DIALOG,
    NUMBER_USD_PER_MONTH,
    PAYMENT_FEE_FRACTION,
    PAYMENT_FEE_USD,
    VOICE_USD_PER_MINUTE,
)


@pytest.mark.parametrize(
    ("code", "monthly", "further", "setup", "minute"),
    [
        ("USD", (159, 399, 1249), (149, 369, 1149), 69, 35),
        ("EUR", (149, 369, 1149), (139, 339, 1059), 65, 35),
        ("GEL", (429, 1069, 3349), (399, 989, 3079), 185, 95),
        ("AMD", (61900, 154900, 484900), (57900, 142900, 445900), 26900, 13500),
        ("ILS", (579, 1449, 4549), (539, 1349, 4179), 249, 125),
        ("KZT", (79900, 199900, 624900), (74900, 184900, 574900), 34900, 17500),
        ("PLN", (619, 1549, 4849), (579, 1429, 4459), 269, 135),
    ],
)
def test_all_location_and_setup_prices_have_an_exact_minute_rate(
    code: str,
    monthly: tuple[int, int, int],
    further: tuple[int, int, int],
    setup: int,
    minute: int,
) -> None:
    registry = PlanRegistry()
    currency = CurrencyCode(code)
    for plan, first, additional in zip(
        registry.list_all(), monthly, further, strict=True
    ):
        values = [
            registry.find_local_monthly_price(plan.key, currency),
            registry.find_local_additional_location_price(plan.key, currency),
            registry.find_setup_fee(plan.key, SetupOption.DONE_FOR_YOU, currency),
            registry.find_setup_fee(plan.key, SetupOption.SELF_SERVE, currency),
            registry.find_local_overage_price(plan.key, currency),
        ]
        assert [
            (value.amount_minor, value.currency_code) for value in values if value
        ] == [
            (first * 100, code),
            (additional * 100, code),
            (setup * 100, code),
            (0, code),
            (minute, code),
        ]


def test_discounted_annual_us_location_covers_full_allowance_and_card_costs() -> None:
    plans = PlanRegistry()
    for plan in plans.list_all():
        annual = price_subscription(
            plans, plan.key, BillingPeriod.ANNUAL, CurrencyCode("USD"), True
        )
        revenue = Decimal(int(annual.amount_minor)) / 100
        usage = (
            int(plan.included_voice_minutes) * VOICE_USD_PER_MINUTE
            + int(plan.included_dialogs) * CHAT_USD_PER_DIALOG
            + NUMBER_USD_PER_MONTH
        )
        assert revenue > 12 * usage + PAYMENT_FEE_FRACTION * revenue + PAYMENT_FEE_USD
