import json
from datetime import date

from typed_time_provider import Microseconds

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DocumentReviewState,
    ExpenseCategory,
)
from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.domain.accounting_documents import AccountingDocument, AccountingFields
from app.schemas.dto.accounting_books import BookCommand
from app.schemas.typings.accounting.constrained_strings import (
    AccountingMonth,
    DocumentVendor,
)
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.users.prefixed_id import UserId
from app.utilities.accounting.books import apply_command

TODAY = date(2026, 12, 13)
OWNER = UserId()


def empty() -> AccountingBookDocument:
    return AccountingBookDocument(
        business_id=BusinessId(), month=AccountingMonth("2026-12")
    )


def invoice(book: AccountingBookDocument, amount: int = 14230) -> AccountingDocument:
    value = MoneyAmountMinor(amount)
    code = CurrencyCode("USD")
    category = ExpenseCategory.SUPPLIES
    return AccountingDocument(
        business_id=book.business_id,
        month=book.month,
        kind=AccountingKind.INVOICE,
        media_type=AccountingMediaType.PDF,
        state=DocumentReviewState.AUTO_ACCEPTED,
        include_in_spend=True,
        spend_category=category,
        spend_amount=value,
        spend_currency=code,
        fields=AccountingFields(
            vendor=DocumentVendor("Supplies & Co."),
            document_date=date(2026, 12, 2),
            due_date=date(2026, 12, 10),
            amount_minor=value,
            currency=code,
            category=category,
        ),
    )


def row(
    kind: str = "expense", amount: int = 14230, **values: object
) -> dict[str, object]:
    return dict(
        {
            "kind": kind,
            "description": "Supplies Co",
            "amount_minor": amount,
            "currency": "USD",
            "date": "2026-12-05",
        },
        **values,
    )


def post(
    book: AccountingBookDocument,
    action: str,
    *docs: AccountingDocument,
    **fields: object,
) -> AccountingBookDocument:
    payload = {"action": action, "expected_revision": book.version, **fields}
    cmd = BookCommand.model_validate_json(json.dumps(payload, default=str))
    updated = apply_command(
        book, docs, cmd, TODAY, Microseconds(100 + book.version), OWNER
    )
    return AccountingBookDocument.model_validate_json(updated.model_dump_json())
