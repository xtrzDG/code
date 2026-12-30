"""Instant quotes for the current catalogue. Provider prices live in one registry."""

from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from app.contracts.registries import PlanRegistryContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.schemas.constants.billing import BillingPeriod, PlanKey
from app.schemas.domain.billing import VolumePackage
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.billing import Money
from app.schemas.dto.custom_volume import VolumeChoice, VolumeFloor, VolumeRules
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.billing.constrained_integers import (
    IncludedDialogs,
    IncludedVoiceMinutes,
    MoneyAmountMinor,
    QuoteFactor,
)
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.use_cases.shared.subscription_pricing import find_monthly_price
from app.utilities.billing.provider_unit_costs import (
    CHAT_USD_PER_DIALOG,
    NUMBER_USD_PER_MONTH,
    PAYMENT_FEE_FRACTION,
    PAYMENT_FEE_USD,
    VOICE_USD_PER_MINUTE,
)

# Fixed launch conversion in minor units, independent of exchange feeds.
# Product planning table 2026-12-12. Existing subscribers keep their quote.
MINOR_PER_USD: dict[str, int] = {
    "USD": 100,
    "EUR": 93,
    "GEL": 268,
    "AMD": 38_800,
    "ILS": 364,
    "KZT": 50_000,
    "PLN": 388,
}
MAX_LOCATIONS = 5
MAX_MINUTES = IncludedVoiceMinutes(18_000)
MAX_DIALOGS = IncludedDialogs(10_000)
MARKUP = Decimal("2.2")
# P = markup * (cost + processor_rate * P). Keep all terms integral until
# the last rounding, including the % fee on the actual payment.
SCALE = 10_000_000_000
NET = 1 - MARKUP * PAYMENT_FEE_FRACTION


def _units(cost: Decimal) -> QuoteFactor:
    return QuoteFactor(int(cost * MARKUP * SCALE))


def volume_rules(
    plans: PlanRegistryContract,
    businesses: BusinessRepoContract,
    business: BusinessDocument,
    currency: CurrencyCode,
) -> VolumeRules | None:
    if (
        business.brand_id is not None
        and len(businesses.list_by_brand(business.brand_id)) > MAX_LOCATIONS
    ):
        return None
    return catalog_volume_rules(plans, currency)


def catalog_volume_rules(
    plans: PlanRegistryContract, currency: CurrencyCode
) -> VolumeRules | None:
    factor = MINOR_PER_USD.get(currency)
    if factor is None:
        return None
    # The fixed fee and number are monthly overhead, never charged again per minute.
    rate = VOICE_USD_PER_MINUTE * MARKUP * factor / NET
    return VolumeRules(
        currency_code=currency,
        max_minutes=MAX_MINUTES,
        max_dialogs=MAX_DIALOGS,
        minimum_usd=QuoteFactor(49),
        minute_units=_units(VOICE_USD_PER_MINUTE),
        dialog_units=_units(CHAT_USD_PER_DIALOG),
        monthly_units=_units(NUMBER_USD_PER_MONTH + PAYMENT_FEE_USD),
        units_per_usd=QuoteFactor(int(SCALE * NET)),
        minor_per_usd=QuoteFactor(factor),
        overage_minor=MoneyAmountMinor(
            int(rate.to_integral_value(rounding=ROUND_CEILING))
        ),
        floors=[
            VolumeFloor(
                minutes=plan.included_voice_minutes,
                dialogs=plan.included_dialogs,
                amount_minor=find_monthly_price(plans, plan.key, currency).amount_minor,
            )
            for plan in plans.list_all()
        ],
    )


def volume_price(
    rules: VolumeRules,
    minutes: IncludedVoiceMinutes,
    dialogs: IncludedDialogs,
) -> Money:
    if (
        minutes > rules.max_minutes
        or dialogs > rules.max_dialogs
        or not (minutes or dialogs)
    ):
        raise ValidationFailedError("Custom volume outside the self-service range.")
    cost = (
        int(minutes) * int(rules.minute_units)
        + int(dialogs) * int(rules.dialog_units)
        + int(rules.monthly_units)
    )
    unit = int(rules.units_per_usd)
    # First whole USD amount ending in 9 that covers the fee-inclusive target.
    dollars = max(
        int(rules.minimum_usd), 10 * ((cost + 11 * unit - 1) // (10 * unit)) - 1
    )
    amount = dollars * int(rules.minor_per_usd)
    for floor in rules.floors:
        if minutes >= floor.minutes and dialogs >= floor.dialogs:
            amount = max(amount, int(floor.amount_minor))
    return Money(
        amount_minor=MoneyAmountMinor(amount), currency_code=rules.currency_code
    )


def resolve_volume(
    plans: PlanRegistryContract,
    businesses: BusinessRepoContract,
    business: BusinessDocument,
    currency: CurrencyCode,
    key: PlanKey,
    period: BillingPeriod,
    choice: VolumeChoice | None,
) -> VolumePackage | None:
    if choice is None:
        return None
    rules = volume_rules(plans, businesses, business, currency)
    if (
        rules is None
        or key is not PlanKey.VOICE_AND_CHAT
        or period is not BillingPeriod.MONTHLY
    ):
        raise ValidationFailedError("Custom packages require monthly volume pricing.")
    price = volume_price(rules, choice.minutes, choice.dialogs)
    if (
        price != choice.expected_price
        or rules.overage_minor != choice.expected_overage_minor
    ):
        raise ValidationFailedError(
            "The quote has changed. Refresh before subscribing."
        )
    return VolumePackage(
        minutes=choice.minutes,
        dialogs=choice.dialogs,
        monthly_minor=price.amount_minor,
        overage_minor=rules.overage_minor,
    )


def planned_volume_cost(package: VolumePackage, currency: CurrencyCode) -> Money:
    """US planning model for the selected volume, distinct from actual spend."""
    dollars = Decimal(int(package.monthly_minor)) / MINOR_PER_USD[currency]
    cost = (
        int(package.minutes) * VOICE_USD_PER_MINUTE
        + int(package.dialogs) * CHAT_USD_PER_DIALOG
        + NUMBER_USD_PER_MONTH
        + PAYMENT_FEE_USD
        + dollars * PAYMENT_FEE_FRACTION
    )
    cents = int((cost * 100).to_integral_value(rounding=ROUND_HALF_UP))
    return Money(
        amount_minor=MoneyAmountMinor(cents), currency_code=CurrencyCode("USD")
    )
