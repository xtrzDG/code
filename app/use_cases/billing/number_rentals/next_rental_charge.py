"""Read-only forecast using the worker's own month, eligibility and price rules."""

from collections.abc import Sequence

from app.contracts.catalog_registries import ExchangeRateRegistryContract
from app.schemas.constants.billing import InvoiceKind, InvoiceStatus
from app.schemas.constants.phone_numbers import PhoneNumberStatus, RentalMonthOutcome
from app.schemas.domain.billing import InvoiceDocument, SubscriptionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.phone_numbers import PhoneNumberDocument
from app.schemas.dto.rental_charge_estimate import RentalChargeEstimate
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.use_cases.billing.number_rentals.rental_bills import rental_price_in
from app.use_cases.billing.number_rentals.rental_months import (
    BILLED_STATUSES,
    decide_rental_month,
    rental_months,
)
from app.use_cases.shared.subscription_pricing import quote_money
from app.utilities.storage.release_gates import PHONE_NUMBER_RENTAL_GATE, is_gate_open


def next_rental_charge(
    business: BusinessDocument,
    number: PhoneNumberDocument | None,
    subscription: SubscriptionDocument | None,
    invoices: Sequence[InvoiceDocument],
    exchange_rates: ExchangeRateRegistryContract,
    language: LanguageTag,
) -> RentalChargeEstimate | None:
    if (
        number is None
        or number.status is not PhoneNumberStatus.ACTIVE
        or subscription is None
        or subscription.status not in BILLED_STATUSES
        or not is_gate_open(PHONE_NUMBER_RENTAL_GATE)
    ):
        return None

    # An interrupted run may already have issued the invoice without advancing
    # billed_until. That amount is never forecast as a second future invoice.
    posted = {
        invoice.period_start
        for invoice in invoices
        if invoice.kind is InvoiceKind.NUMBER_RENTAL
        and invoice.status is not InvoiceStatus.VOID
    }
    for start, _ in rental_months(number, business.timezone):
        outcome = decide_rental_month(number, subscription, start)
        if outcome is RentalMonthOutcome.RELEASED:
            return None
        if start in posted or outcome is RentalMonthOutcome.INCLUDED:
            continue
        price = rental_price_in(number, subscription.currency_code, exchange_rates)
        return RentalChargeEstimate(
            starts_at=start,
            amount=quote_money(
                price, number.currency_code != subscription.currency_code, language
            )
            if price is not None
            else None,
        )
    return None
