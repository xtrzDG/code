"""
The minor-unit digits of a currency are part of every stored amount's
meaning: a price is kept in minor units (MoneyAmountMinor), so a library
update that changes a currency's digits reads every stored price in it 10
or 100 times off. Babel 2.19's CLDR data did that (HUF, IDR and COP to 0,
RSD to 2), so pyproject.toml keeps Babel below 2.19. Changing a digit here
needs a data migration of the stored amounts in that currency first.
"""

import pytest

from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.utilities.money.money_math import get_currency_minor_unit_digits

STORED_DIGITS: dict[str, int] = {
    "GEL": 2,
    "EUR": 2,
    "USD": 2,
    "GBP": 2,
    "JPY": 0,
    "KRW": 0,
    "KWD": 3,
    "HUF": 2,
    "IDR": 2,
    "COP": 2,
    "RSD": 0,
}


@pytest.mark.parametrize(("currency_code", "digits"), sorted(STORED_DIGITS.items()))
def test_minor_unit_digits_of_stored_amounts_do_not_change(
    currency_code: str, digits: int
) -> None:
    assert int(get_currency_minor_unit_digits(CurrencyCode(currency_code))) == digits, (
        f"{currency_code}'s minor-unit digits changed: every stored amount in it would "
        "be read differently. Keep the library that changed them back, or migrate "
        "the stored amounts first."
    )
