"""Launch prices in fixed local currency, independent of exchange-rate movements.

The table stores whole units for each subscription, one-time assisted setup and
additional location. Voice overage is priced in minor units to support fractions.
"""

from app.schemas.constants.billing import PlanKey
from app.schemas.dto.billing import Money
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.utilities.billing.launch_price_snapshot import (
    LAUNCH_BOOKS,
    PLAN_ORDER,
    LaunchBook,
)

# Every currency of the books has two minor-unit digits (ISO 4217).
MINOR_UNITS_PER_MAJOR: int = 100

# Whole units of each currency, per plan: (monthly price, done-for-you
# setup fee, monthly price of each further location of a brand).
type PlanPrices = tuple[int, int, int]

EURO: CurrencyCode = CurrencyCode("EUR")


def plan_prices(book: LaunchBook) -> dict[PlanKey, PlanPrices]:
    return {
        key: (monthly, book.setup, additional)
        for key, monthly, additional in zip(
            PLAN_ORDER, book.monthly, book.additional, strict=True
        )
    }


EUR_PRICES = plan_prices(LAUNCH_BOOKS["EUR"])
PRICE_TABLE = {
    CurrencyCode(code): plan_prices(book)
    for code, book in LAUNCH_BOOKS.items()
    if code != "EUR"
}
VOICE_OVERAGE_MINOR = {
    CurrencyCode(code): MoneyAmountMinor(book.overage_minor)
    for code, book in LAUNCH_BOOKS.items()
}

MONTHLY_PRICE_COLUMN: int = 0
SETUP_FEE_COLUMN: int = 1
ADDITIONAL_LOCATION_COLUMN: int = 2


def build_local_price(currency_code: CurrencyCode, whole_units: int) -> Money:
    """A price-book amount: whole units of the currency, in minor units."""

    return Money(
        amount_minor=MoneyAmountMinor(whole_units * MINOR_UNITS_PER_MAJOR),
        currency_code=currency_code,
    )


def build_price_book(column: int) -> dict[PlanKey, tuple[Money, ...]]:
    """One column of the table as the plan registry reads it: per plan, every
    currency's price."""

    book: dict[PlanKey, tuple[Money, ...]] = {}
    for currency_code, plans in PRICE_TABLE.items():
        for plan_key, prices in plans.items():
            book[plan_key] = (
                *book.get(plan_key, ()),
                build_local_price(currency_code, prices[column]),
            )

    return book


LOCAL_MONTHLY_PRICE_BOOK: dict[PlanKey, tuple[Money, ...]] = build_price_book(
    MONTHLY_PRICE_COLUMN
)
# The DONE_FOR_YOU setup fee; SELF_SERVE is free in every currency.
LOCAL_SETUP_FEE_BOOK: dict[PlanKey, tuple[Money, ...]] = build_price_book(
    SETUP_FEE_COLUMN
)
LOCAL_ADDITIONAL_LOCATION_PRICE_BOOK: dict[PlanKey, tuple[Money, ...]] = (
    build_price_book(ADDITIONAL_LOCATION_COLUMN)
)
