"""Estimated monthly expense at full included usage for a single US location.

The admin margin itself uses recorded costs and paid invoices. The full-package
estimate also sets the scale for the spend guard's default daily limits.
"""

from decimal import ROUND_HALF_UP, Decimal

from app.schemas.constants.billing import PlanKey
from app.schemas.dto.billing import Money
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.utilities.billing.launch_price_snapshot import (
    LAUNCH_BOOKS,
    LAUNCH_VOLUMES,
    PLAN_ORDER,
)
from app.utilities.billing.provider_unit_costs import (
    CHAT_USD_PER_DIALOG,
    NUMBER_USD_PER_MONTH,
    PAYMENT_FEE_FRACTION,
    PAYMENT_FEE_USD,
    VOICE_USD_PER_MINUTE,
)


def planned_cost(key: PlanKey, monthly_usd: int) -> Money:
    minutes, dialogs = LAUNCH_VOLUMES[key]
    cost = (
        minutes * VOICE_USD_PER_MINUTE
        + dialogs * CHAT_USD_PER_DIALOG
        + NUMBER_USD_PER_MONTH
        + monthly_usd * PAYMENT_FEE_FRACTION
        + PAYMENT_FEE_USD
    )
    return Money(
        amount_minor=MoneyAmountMinor(
            int((cost * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
        ),
        currency_code=CurrencyCode("USD"),
    )


PLANNED_MONTHLY_PROVIDER_COSTS = {
    key: planned_cost(key, monthly)
    for key, monthly in zip(PLAN_ORDER, LAUNCH_BOOKS["USD"].monthly, strict=True)
}
