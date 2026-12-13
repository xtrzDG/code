from datetime import date as CalendarDate

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import AccountingKind, ExpenseCategory
from app.schemas.constants.accounting_books import BookAction
from app.schemas.domain.accounting_books import BookEntry, BookEvent, BookMovement
from app.schemas.typings.accounting.constrained_strings import (
    AccountingMonth,
    DocumentValue,
    DocumentVendor,
)
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.bookkeeping.booleans import (
    BookClosed,
    BookStale,
    PaymentOverdue,
)
from app.schemas.typings.bookkeeping.integers import (
    BookAmount,
    BookBalanceMinor,
    BookRevision,
    BookSum,
)
from app.schemas.typings.bookkeeping.prefixed_id import BookEntryId
from app.schemas.typings.localization.constrained_strings import CurrencyCode


class BookRow(BookMovement):
    reference: DocumentValue | None = Field(default=None, repr=False)


class BookCommand(ImmutableDTO):
    expected_revision: BookRevision
    action: BookAction
    rows: list[BookRow] = Field(
        default_factory=list[BookRow], max_length=500, repr=False
    )
    entry_id: BookEntryId | None = None
    document_id: AccountingDocumentId | None = None
    currency: CurrencyCode | None = None
    opening_minor: BookBalanceMinor | None = None
    closing_minor: BookBalanceMinor | None = None


class BookSource(ImmutableDTO):
    document_id: AccountingDocumentId
    kind: AccountingKind
    date: CalendarDate
    vendor: DocumentVendor | None
    currency: CurrencyCode
    amount_minor: BookAmount
    category: ExpenseCategory | None
    due_date: CalendarDate | None
    entry_id: BookEntryId | None
    overdue: PaymentOverdue


class BookTotal(ImmutableDTO):
    currency: CurrencyCode
    income_minor: BookSum
    expense_minor: BookSum
    net_minor: BookSum
    movement_minor: BookSum
    unpaid_minor: BookSum
    opening_minor: BookBalanceMinor | None
    closing_minor: BookBalanceMinor | None
    difference_minor: BookSum | None


class BookView(ImmutableDTO):
    month: AccountingMonth
    revision: BookRevision
    closed: BookClosed
    stale: BookStale
    entries: list[BookEntry]
    documents: list[BookSource]
    totals: list[BookTotal]
    history: list[BookEvent]
    skipped_duplicates: AccountingDocumentCount
    purge_after: Microseconds | None = None
