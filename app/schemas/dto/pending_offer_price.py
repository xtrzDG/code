"""The price comparison delivered to a business editing a published service."""

from typing import Self

from base_pydantic_schemas import ImmutableDTO
from pydantic import model_validator

from app.schemas.domain.knowledge import SeasonalNightlyRate
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.localization.strings import FormattedMoneyText


class PendingOfferPriceView(ImmutableDTO):
    """The base price customers still get while an edit is pending. A changed
    seasonal schedule includes its published rates and currency. An empty
    list means there were no seasonal rates; null means they did not change.
    """

    customer_price: FormattedMoneyText | None = None
    customer_seasonal_rates: list[SeasonalNightlyRate] | None = None
    customer_currency_code: CurrencyCode | None = None

    @model_validator(mode="after")
    def priced_seasons_require_currency(self) -> Self:
        # The draft may have switched to a different currency or minor unit.
        if self.customer_seasonal_rates and self.customer_currency_code is None:
            raise ValueError("Published seasonal rates need their original currency")
        return self
