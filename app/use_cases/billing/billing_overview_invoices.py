"""Show the newest invoices and every still payable invoice, including older debts."""

from collections.abc import Sequence

from app.schemas.constants.billing import InvoiceStatus
from app.schemas.domain.billing import InvoiceDocument
from app.schemas.dto.billing import Money
from app.schemas.dto.billing_cabinet import InvoiceView
from app.schemas.dto.catalog.plan_quotes import QuotedMoney
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.use_cases.shared.billing_records import OPEN_INVOICE_STATUSES
from app.use_cases.shared.subscription_pricing import quote_money
from app.utilities.billing.invoice_lines import word_invoice_line

MAX_RECENT_INVOICES: int = 50


def overview_invoices(
    invoices: Sequence[InvoiceDocument], language: LanguageTag
) -> list[InvoiceView]:
    return [
        invoice_view(invoice, language)
        for i, invoice in enumerate(invoices)
        if i < MAX_RECENT_INVOICES or invoice.status in OPEN_INVOICE_STATUSES
    ]


def invoice_view(
    invoice: InvoiceDocument,
    language: LanguageTag,
) -> InvoiceView:
    def money(amount_minor: MoneyAmountMinor) -> QuotedMoney:
        return quote_money(
            Money(amount_minor=amount_minor, currency_code=invoice.currency_code),
            False,
            language,
        )

    return InvoiceView(
        id=invoice.id,
        kind=invoice.kind,
        description=word_invoice_line(invoice, language),
        amount=money(invoice.amount_minor),
        status=invoice.status,
        period_start=invoice.period_start,
        period_end=invoice.period_end,
        issued_at=invoice.created_at,
        number=invoice.number,
        tax=money(invoice.tax_minor) if invoice.tax_minor else None,
        tax_rate_basis_points=invoice.tax_rate_basis_points,
        paid_at=invoice.paid_at,
        is_receipt_available=invoice.status is InvoiceStatus.PAID,
    )
