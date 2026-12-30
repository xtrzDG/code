"""Atomic import with bank references, duplicate counts and bijective matching."""

import hashlib
import json
from collections import Counter, defaultdict
from datetime import date

from babel.numbers import is_currency

from app.schemas.constants.accounting_books import BookAction, BookKind, BookOrigin
from app.schemas.domain.accounting_books import (
    AccountingBookDocument,
    BookEntry,
    BookMovement,
    StatementImportKey,
)
from app.schemas.dto.accounting_books import BookCommand, BookSource
from app.schemas.exceptions.application_errors import (
    ConflictError,
    ValidationFailedError,
)
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.bookkeeping.prefixed_id import BookEntryId
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyRequestFingerprint,
)
from app.utilities.accounting.book_reports import compatible
from app.utilities.accounting.normalization import vendor_text


def validate_currency(code: str) -> None:
    if not is_currency(code) or code in ("XXX", "XTS"):
        raise ValidationFailedError("Use a recognised currency.")


type BankIdentity = tuple[date, str, int, str]
_OUTGOING = {BookKind.EXPENSE, BookKind.TRANSFER_OUT, BookKind.REFUND}


def _identity(row: BookMovement) -> BankIdentity:
    # Reclassifying a debit from expense to transfer does not create new cash.
    name = vendor_text(row.description) or row.description.strip()
    signed = -row.amount_minor if row.kind in _OUTGOING else row.amount_minor
    return row.date, row.currency, signed, name


def _overlap(first: BankIdentity, second: BankIdentity) -> bool:
    a, b = first[-1], second[-1]
    if first[1:3] != second[1:3] or abs((first[0] - second[0]).days) > 3:
        return False
    return a == b or (min(len(a), len(b)) >= 4 and (a in b or b in a))


def conflicts_on_restore(entry: BookEntry, entries: list[BookEntry]) -> bool:
    """A voided manual payment may have since been replaced by its statement."""
    bank = entry.source is BookOrigin.STATEMENT
    name = _identity(entry)
    return any(
        not other.voided
        and bank != (other.source is BookOrigin.STATEMENT)
        and _overlap(name, _identity(other))
        for other in entries
    )


def _key(
    identity: BankIdentity, ordinal: int, reference: str | None = None
) -> IdempotencyRequestFingerprint:
    raw = json.dumps(
        [identity[1], reference.strip()] if reference else [*identity, ordinal],
        default=str,
    )
    return IdempotencyRequestFingerprint(hashlib.sha256(raw.encode()).hexdigest())


def _modes(
    book: AccountingBookDocument,
    imported: dict[IdempotencyRequestFingerprint, BookEntryId],
) -> set[tuple[BankIdentity, bool]]:
    """Identify previously used column mappings without storing bank references."""
    seen: Counter[BankIdentity] = Counter()
    modes: set[tuple[BankIdentity, bool]] = set()
    for previous in book.entries:
        if previous.source is not BookOrigin.STATEMENT:
            continue
        identity = _identity(previous)
        anonymous = _key(identity, seen[identity] + 1)
        referenced = imported.get(anonymous) != previous.id
        modes.add((identity, referenced))
        if not referenced:
            seen[identity] += 1
    return modes


def _match(
    entries: list[BookEntry], available: list[BookSource], prior: list[BookEntry]
) -> list[BookEntry]:
    groups: dict[tuple[str, int, str], list[BookSource]] = defaultdict(list)
    for item in available:
        name = vendor_text(item.vendor)
        if not item.entry_id and name:
            groups[item.currency, item.amount_minor, name].append(item)
    candidates: list[list[BookSource]] = []
    hits: Counter[AccountingDocumentId] = Counter()
    # Earlier unlinked payments compete too. Never silently undo an unmatch.
    for entry in [*entries, *[e for e in prior if not e.document_id and not e.voided]]:
        group = groups[
            entry.currency, entry.amount_minor, vendor_text(entry.description)
        ]
        choices = [
            item
            for item in group
            if compatible(entry, item) and abs((entry.date - item.date).days) <= 3
        ]
        candidates.append(choices)
        hits.update(item.document_id for item in choices)
    for i, choices in enumerate(candidates[: len(entries)]):
        if len(choices) == 1 and hits[choices[0].document_id] == 1:
            entries[i] = link(entries[i], choices[0])
    return entries


def link(entry: BookEntry, item: BookSource) -> BookEntry:
    if not compatible(entry, item) or item.entry_id:
        raise ConflictError("This payment does not match an open item.")
    return entry.model_copy(
        update={
            "document_id": item.document_id,
            "category": entry.category or item.category,
        }
    )


def add_rows(
    book: AccountingBookDocument,
    command: BookCommand,
    items: list[BookSource],
    today: date,
) -> AccountingBookDocument:
    statement = command.action is BookAction.IMPORT
    if not command.rows or (not statement and len(command.rows) != 1):
        raise ValidationFailedError("Supply one movement or a nonempty statement.")
    added: list[BookEntry] = []
    existing = {e.id: e for e in book.entries}
    manual = {
        _identity(e)
        for e in book.entries
        if not e.voided and e.source is not BookOrigin.STATEMENT
    }
    imported = {item.fingerprint: item.entry_id for item in book.imported}
    new_keys: list[StatementImportKey] = []
    modes = _modes(book, imported) if statement else set[tuple[BankIdentity, bool]]()
    seen: Counter[BankIdentity] = Counter()
    for row in command.rows:
        validate_currency(row.currency)
        if (
            row.date.isoformat()[:7] != book.month
            or row.date > today
            or not row.description.strip()
        ):
            raise ValidationFailedError("Use an actual movement in the selected month.")
        entry = BookEntry(
            **row.model_dump(exclude={"reference"}),
            source=(
                BookOrigin.STATEMENT
                if statement
                else BookOrigin.DOCUMENT
                if row.document_id
                else BookOrigin.MANUAL
            ),
        )
        identity = _identity(row)
        if statement:
            if row.document_id or (row.reference and not row.reference.strip()):
                raise ValidationFailedError("Invalid statement reference.")
            if not row.reference:
                seen[identity] += 1
            key = _key(identity, seen[identity], row.reference)
            previous = imported.get(key)
            if previous:
                if _identity(existing[previous]) != identity:
                    raise ConflictError(
                        "A bank reference has different transaction details."
                    )
                continue
            if (identity, not bool(row.reference)) in modes:
                raise ConflictError("Use the same bank reference column as before.")
            if any(_overlap(identity, other) for other in manual):
                raise ConflictError("Statement overlaps a manual movement.")
            imported[key] = entry.id
            new_keys.append(StatementImportKey(fingerprint=key, entry_id=entry.id))
            existing[entry.id] = entry
        else:
            if row.reference:
                raise ValidationFailedError("Only statements take bank references.")
            if any(
                not old.voided
                and old.source is BookOrigin.STATEMENT
                and _overlap(_identity(old), identity)
                for old in book.entries
            ):
                raise ConflictError(
                    "Match the statement movement instead of recording it twice."
                )
            if row.document_id:
                item = next(
                    (v for v in items if v.document_id == row.document_id), None
                )
                if not item:
                    raise ConflictError("This document is no longer available.")
                entry = link(entry, item)
        added.append(entry)
    if len(book.entries) + len(added) > 2000:
        raise ConflictError("This month exceeds the movement limit.")
    if statement:
        added = _match(added, items, book.entries)
    return book.model_copy(
        update={
            "entries": [*book.entries, *added],
            "imported": [*book.imported, *new_keys],
            "skipped_duplicates": AccountingDocumentCount(
                len(command.rows) - len(added)
            ),
        }
    )
