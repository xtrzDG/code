"""Invoice and preview use the rate in force when each extra minute started."""

from typed_time_provider import Microseconds

from app.contracts.catalog_registries import ExchangeRateRegistryContract
from app.contracts.registries import PlanRegistryContract
from app.schemas.domain.billing import UsageEventDocument, VoicePackageTerms
from app.schemas.dto.billing import Money
from app.schemas.typings.billing.booleans import IsPriceEstimated
from app.schemas.typings.billing.constrained_integers import (
    MoneyAmountMinor,
    OverageVoiceMinutes,
)
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.use_cases.shared.subscription_pricing import price_overage_per_minute
from app.utilities.billing.voice_packages import extra_minutes_by_package


def voice_charges(
    plans: PlanRegistryContract,
    exchange: ExchangeRateRegistryContract,
    currency: CurrencyCode,
    events: list[UsageEventDocument],
    history: list[VoicePackageTerms],
    start: Microseconds,
    end: Microseconds,
    launch_pricing_at: Microseconds | None,
) -> tuple[OverageVoiceMinutes, Money, IsPriceEstimated]:
    """Round only once over the entire month. Never add unlike currencies.

    If a fixed plan needs a missing exchange rate we cannot bill the window.
    Keep the standard fallback preview in the plan's own currency for fixed
    plans. In a mixed window show only the priced portion as an estimate.
    """
    total = minutes = 0
    estimated = False
    code = currency
    for term, quantity in extra_minutes_by_package(events, history, start, end):
        minutes += int(quantity)
        rate, approximate = price_overage_per_minute(
            plans.get(term.plan_key),
            currency,
            exchange,
            plans,
            custom=term.custom_volume,
            legacy=launch_pricing_at is not None
            and max(start, term.effective_at) < launch_pricing_at,
        )
        estimated = estimated or approximate
        if rate.currency_code != currency:
            if code == currency:
                estimated = estimated or total > 0
                total = 0
            code = rate.currency_code
        if rate.currency_code == code:
            total += int(rate.amount_minor) * int(quantity)
        else:
            estimated = True
    return (
        OverageVoiceMinutes(minutes),
        Money(amount_minor=MoneyAmountMinor(total), currency_code=code),
        estimated,
    )
