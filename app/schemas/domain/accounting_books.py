"""One owner's single-currency-per-posting cash journal for a calendar month."""

from datetime import date

from base_pydantic_schemas import BaseDocument, ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import ExpenseCategory
from app.schemas.constants.accounting_books import BookAction, BookKind, BookOrigin
from app.schemas.typings.accounting.constrained_strings import (
    AccountingMonth,
    DocumentValue,
)
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.bookkeeping.booleans import BookClosed, EntryVoided
from app.schemas.typings.bookkeeping.integers import (
    BookAmount,
    BookBalanceMinor,
    BookRevision,
)
from app.schemas.typings.bookkeeping.prefixed_id import BookEntryId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyRequestFingerprint,
)
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.users.prefixed_id import UserId


class BookMovement(ImmutableDTO):
    date: date
    description: DocumentValue
    kind: BookKind
    amount_minor: BookAmount
    currency: CurrencyCode
    category: ExpenseCategory | None = None
    document_id: AccountingDocumentId | None = None


class BookEntry(BookMovement):
    id: BookEntryId = Field(default_factory=BookEntryId)
    source: BookOrigin
    voided: EntryVoided = False


class BookBalance(ImmutableDTO):
    currency: CurrencyCode
    opening_minor: BookBalanceMinor
    closing_minor: BookBalanceMinor


class BookEvent(ImmutableDTO):
    revision: BookRevision
    action: BookAction
    at: Microseconds
    count: AccountingDocumentCount
    actor_id: UserId | None = None
    entry_ids: list[BookEntryId] = Field(default_factory=list[BookEntryId])
    balance: BookBalance | None = None


class StatementImportKey(ImmutableDTO):
    """Private deduplication index entry, independent of the exported journal."""

    fingerprint: IdempotencyRequestFingerprint
    entry_id: BookEntryId


class AccountingBookDocument(BaseDocument):
    business_id: BusinessId
    month: AccountingMonth
    version: BookRevision = BookRevision(0)
    closed: BookClosed = False
    snapshot: IdempotencyRequestFingerprint | None = None
    entries: list[BookEntry] = Field(default_factory=list[BookEntry])
    balances: list[BookBalance] = Field(default_factory=list[BookBalance])
    history: list[BookEvent] = Field(default_factory=list[BookEvent])
    imported: list[StatementImportKey] = Field(default_factory=list[StatementImportKey])
    skipped_duplicates: AccountingDocumentCount = AccountingDocumentCount(0)
