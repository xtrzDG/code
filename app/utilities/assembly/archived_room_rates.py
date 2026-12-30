"""Read the canonical nightly tariffs in an archived room's checked fact."""

import re
from decimal import Decimal

from app.schemas.constants.knowledge import KnowledgeItemKind
from app.schemas.domain.knowledge import OfferPrice, SeasonalNightlyRate
from app.schemas.dto.billing import Money
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.knowledge.constrained_integers import NightlyRateMinor
from app.schemas.typings.knowledge.constrained_strings import SeasonDay
from app.schemas.typings.knowledge.strings import SeasonName
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.utilities.assembly.fact_formatting import format_money_amount
from app.utilities.knowledge.offer_checks import check_seasonal_rates
from app.utilities.money.money_math import build_money_from_major_units

AMOUNT = r"(\d{1,18}(?:\.\d{1,4})?) ([A-Z]{3})"
BASE = re.compile("Price: " + AMOUNT)
SEASON = re.compile(r"(\d{2}-\d{2}) to (\d{2}-\d{2}) " + AMOUNT + r"(?: \(([^;]*)\))?")
# A comma in a season name is ordinary text. Only a date range delimits
# canonical entries. Ambiguous or truncated legacy fields give no quote.
NEXT_SEASON = re.compile(r", (?=\d{2}-\d{2} to \d{2}-\d{2} )")
SEASON_PREFIX = "Nightly rate by season: "


def _money(amount: str, code: str) -> Money | None:
    money = build_money_from_major_units(Decimal(amount), CurrencyCode(code))
    if (
        format_money_amount(money.amount_minor, money.currency_code)
        != f"{amount} {code}"
    ):
        return None
    return money


def read_archived_price(value: str, kind: KnowledgeItemKind) -> OfferPrice | None:
    """Recover only canonical, unambiguous fields from the archived version."""
    field, _, rest = value.partition("; ")
    base = BASE.fullmatch(field)
    money = _money(base[1], base[2]) if base else None
    if base:
        if money is None:
            return None
        field = rest.partition("; ")[0]
    currency = money.currency_code if money else None
    rates: list[SeasonalNightlyRate] = []
    if field.startswith(SEASON_PREFIX):
        for part in NEXT_SEASON.split(field.removeprefix(SEASON_PREFIX)):
            match = SEASON.fullmatch(part)
            if match is None:
                return None
            amount = _money(match[3], match[4])
            if amount is None or (currency and amount.currency_code != currency):
                return None
            currency = amount.currency_code
            try:
                rates.append(
                    SeasonalNightlyRate(
                        starts_on=SeasonDay(match[1]),
                        ends_on=SeasonDay(match[2]),
                        nightly_rate_minor=NightlyRateMinor(int(amount.amount_minor)),
                        name=SeasonName(match[5]) if match[5] is not None else None,
                    )
                )
            except ValueError:
                return None
    if money is None and not rates:
        return None
    try:
        checked = check_seasonal_rates(kind, rates)
    except ValidationFailedError:
        return None
    return OfferPrice(
        amount_minor=money.amount_minor if money else None,
        currency_code=currency,
        seasonal_rates=checked if kind is KnowledgeItemKind.ROOM_TYPE else None,
    )
