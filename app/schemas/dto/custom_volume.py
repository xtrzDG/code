from base_pydantic_schemas import ImmutableDTO

from app.schemas.dto.billing import Money
from app.schemas.typings.billing.constrained_integers import (
    IncludedDialogs,
    IncludedVoiceMinutes,
    MoneyAmountMinor,
    QuoteFactor,
)
from app.schemas.typings.localization.constrained_strings import CurrencyCode


class VolumeChoice(ImmutableDTO):
    """Desired monthly package and both displayed rates in the quote currency."""

    minutes: IncludedVoiceMinutes
    dialogs: IncludedDialogs
    expected_price: Money
    expected_overage_minor: MoneyAmountMinor


class VolumeFloor(ImmutableDTO):
    """A package cannot undercut a fixed plan that it completely covers."""

    minutes: IncludedVoiceMinutes
    dialogs: IncludedDialogs
    amount_minor: MoneyAmountMinor


class VolumeRules(ImmutableDTO):
    """Integer quote coefficients for offline, instant previews in the cabinet."""

    currency_code: CurrencyCode
    max_minutes: IncludedVoiceMinutes
    max_dialogs: IncludedDialogs
    minimum_usd: QuoteFactor
    minute_units: QuoteFactor
    dialog_units: QuoteFactor
    monthly_units: QuoteFactor
    units_per_usd: QuoteFactor
    minor_per_usd: QuoteFactor
    overage_minor: MoneyAmountMinor
    floors: list[VolumeFloor]
