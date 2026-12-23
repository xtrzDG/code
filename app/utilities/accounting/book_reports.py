"""Rebuild projections from original journal rows, without storing running totals."""

import hashlib
from collections.abc import Sequence
from datetime import date

from app.schemas.constants.accounting import DocumentReviewState
from app.schemas.constants.accounting_books import BookKind
from app.schemas.domain.accounting_books import AccountingBookDocument, BookEntry
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.dto.accounting_books import BookSource, BookTotal, BookView
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.bookkeeping.integers import BookAmount, BookSum
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyRequestFingerprint,
)
from app.schemas.typings.localization.constrained_strings import CurrencyCode

ACCEPTED = {DocumentReviewState.REVIEWED, DocumentReviewState.AUTO_ACCEPTED}


def fingerprint(
    documents: Sequence[AccountingDocument],
) -> IdempotencyRequestFingerprint:
    """Include corrections and new exceptions, ignore time and reminder state."""
    digest = hashlib.sha256()
    for row in sorted(documents, key=lambda doc: str(doc.id)):
        digest.update(
            row.model_dump_json(
                include={
                    "id",
                    "state",
                    "kind",
                    "fields",
                    "include_in_spend",
                    "original_hash",
                }
            ).encode()
        )
    return IdempotencyRequestFingerprint(digest.hexdigest())


def compatible(entry: BookEntry, source: BookSource) -> bool:
    return (
        not entry.voided
        and entry.kind is BookKind.EXPENSE
        and entry.currency == source.currency
        and entry.amount_minor == source.amount_minor
    )


def sources(
    book: AccountingBookDocument, documents: Sequence[AccountingDocument], today: date
) -> list[BookSource]:
    linked = {
        entry.document_id: entry
        for entry in book.entries
        if not entry.voided and entry.document_id
    }
    result: list[BookSource] = []
    for doc in documents:
        if doc.business_id != book.business_id or doc.month != book.month:
            raise ConflictError("This document is outside the selected book.")
        if not doc.include_in_spend or doc.state not in ACCEPTED:
            continue
        issued = doc.fields.document_date
        if not doc.spend_amount:
            continue
        if (
            not issued
            or issued.isoformat()[:7] != book.month
            or not doc.spend_currency
            or doc.spend_amount > 999_999_999_999
        ):
            raise ConflictError("A document is outside the supported ledger range.")
        item = BookSource(
            document_id=doc.id,
            kind=doc.kind,
            date=issued,
            currency=doc.spend_currency,
            amount_minor=BookAmount(doc.spend_amount),
            category=doc.spend_category,
            vendor=doc.fields.vendor,
            due_date=doc.fields.due_date,
            entry_id=None,
            overdue=bool(doc.fields.due_date and doc.fields.due_date < today),
        )
        entry = linked.get(doc.id)
        if entry and compatible(entry, item):
            item = item.model_copy(update={"entry_id": entry.id, "overdue": False})
        result.append(item)
    return sorted(
        result,
        key=lambda row: (
            not row.overdue,
            row.due_date or date.max,
            row.date,
            str(row.document_id),
        ),
    )


def _summary(
    book: AccountingBookDocument, items: list[BookSource], currency: CurrencyCode
) -> BookTotal:
    values = dict.fromkeys(BookKind, 0)
    for entry in book.entries:
        if not entry.voided and entry.currency == currency:
            values[entry.kind] += entry.amount_minor
    income = values[BookKind.INCOME] - values[BookKind.REFUND]
    cost = values[BookKind.EXPENSE] - values[BookKind.REIMBURSEMENT]
    net = income - cost
    movement = net + values[BookKind.TRANSFER_IN] - values[BookKind.TRANSFER_OUT]
    unpaid = sum(
        item.amount_minor
        for item in items
        if not item.entry_id and item.currency == currency
    )
    balance = next((b for b in book.balances if b.currency == currency), None)
    return BookTotal(
        currency=currency,
        income_minor=BookSum(income),
        expense_minor=BookSum(cost),
        net_minor=BookSum(net),
        movement_minor=BookSum(movement),
        unpaid_minor=BookSum(unpaid),
        opening_minor=balance.opening_minor if balance else None,
        closing_minor=balance.closing_minor if balance else None,
        difference_minor=BookSum(
            balance.closing_minor - balance.opening_minor - movement
        )
        if balance
        else None,
    )


def book_view(
    book: AccountingBookDocument, documents: Sequence[AccountingDocument], today: date
) -> BookView:
    items = sources(book, documents, today)
    matched = {row.entry_id for row in items if row.entry_id}
    stale = any(
        not e.voided and e.document_id and e.id not in matched for e in book.entries
    )
    codes = {row.currency for row in items} | {
        e.currency for e in book.entries if not e.voided
    }
    codes.update(b.currency for b in book.balances)
    return BookView(
        month=book.month,
        revision=book.version,
        closed=book.closed,
        stale=stale or (book.closed and book.snapshot != fingerprint(documents)),
        entries=book.entries,
        documents=items,
        history=book.history,
        skipped_duplicates=book.skipped_duplicates,
        totals=[_summary(book, items, code) for code in sorted(codes)],
    )
