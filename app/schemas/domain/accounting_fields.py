from datetime import date

from base_pydantic_schemas import ImmutableDTO

from app.schemas.constants.accounting import ExpenseCategory
from app.schemas.typings.accounting.constrained_strings import (
    DocumentVendor,
    TaxIdentifier,
)
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import CurrencyCode


class AccountingFields(ImmutableDTO):
    """Source facts, each optional. Currency amounts use the currency's minor units."""

    document_date: date | None = None
    amount_minor: MoneyAmountMinor | None = None
    subtotal_minor: MoneyAmountMinor | None = None
    tax_minor: MoneyAmountMinor | None = None
    currency: CurrencyCode | None = None
    vendor: DocumentVendor | None = None
    tax_id: TaxIdentifier | None = None
    category: ExpenseCategory | None = None
    due_date: date | None = None
    expiry_date: date | None = None
