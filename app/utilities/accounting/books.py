"""Immutable cash-book commands. The caller holds the tenant document lock."""

from collections.abc import Sequence
from datetime import date

from typed_time_provider import Microseconds

from app.schemas.constants.accounting import DocumentReviewState
from app.schemas.constants.accounting_books import BookAction, BookOrigin
from app.schemas.domain.accounting_books import (
    AccountingBookDocument,
    BookBalance,
    BookEntry,
    BookEvent,
)
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.dto.accounting_books import BookCommand, BookView
from app.schemas.exceptions.application_errors import (
    ConflictError,
    ValidationFailedError,
)
from app.schemas.typings.accounting.constrained_strings import DocumentValue
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.bookkeeping.integers import BookRevision
from app.schemas.typings.users.prefixed_id import UserId
from app.utilities.accounting.book_import import (
    add_rows,
    conflicts_on_restore,
    link,
    validate_currency,
)
from app.utilities.accounting.book_reports import book_view as book_view
from app.utilities.accounting.book_reports import fingerprint

_FIELDS = {
    BookAction.ADD: {"rows"},
    BookAction.IMPORT: {"rows"},
    BookAction.MATCH: {"entry_id", "document_id"},
    BookAction.UNMATCH: {"entry_id"},
    BookAction.VOID: {"entry_id"},
    BookAction.RESTORE: {"entry_id"},
    BookAction.BALANCE: {"currency", "opening_minor", "closing_minor"},
    BookAction.CLOSE: set[str](),
    BookAction.REOPEN: set[str](),
}


def _change(entry: BookEntry, cmd: BookCommand, view: BookView) -> BookEntry:
    action = cmd.action
    if entry.voided != (action is BookAction.RESTORE):
        raise ConflictError("This movement has already changed.")
    if action is BookAction.VOID:
        return entry.model_copy(update={"voided": True})
    if action is BookAction.UNMATCH:
        if not entry.document_id:
            raise ConflictError("No document to unlink.")
        return _detach(entry)
    if action is BookAction.RESTORE:
        if conflicts_on_restore(entry, view.entries):
            raise ConflictError("This movement already has a replacement.")
        entry = entry.model_copy(update={"voided": False})
        if not entry.document_id:
            return entry
    elif entry.document_id:
        raise ConflictError("Unlink the previous document first.")
    target = entry.document_id or cmd.document_id
    item = next((row for row in view.documents if row.document_id == target), None)
    if not item or any(
        not row.voided and row.document_id == target for row in view.entries
    ):
        raise ConflictError("Document unavailable or already linked.")
    return link(entry, item)


def _close(
    book: AccountingBookDocument,
    documents: Sequence[AccountingDocument],
    view: BookView,
) -> AccountingBookDocument:
    movement = {e.currency for e in book.entries if not e.voided}
    if (
        not view.totals
        or view.stale
        or any(
            t.difference_minor
            or (t.currency in movement and t.difference_minor is None)
            for t in view.totals
        )
    ):
        raise ConflictError(
            "Reconcile each currency and check the linked documents before closing."
        )
    if any(
        d.state
        in {
            DocumentReviewState.NEEDS_ONE_ANSWER,
            DocumentReviewState.UNREADABLE,
            DocumentReviewState.UPLOADING,
            DocumentReviewState.EXTRACTION_UNAVAILABLE,
        }
        for d in documents
    ):
        raise ConflictError("Resolve outstanding document questions before closing.")
    return book.model_copy(update={"closed": True, "snapshot": fingerprint(documents)})


def _record(
    book: AccountingBookDocument,
    changed: AccountingBookDocument,
    action: BookAction,
    now: Microseconds,
    actor: UserId | None,
) -> AccountingBookDocument:
    version = BookRevision(book.version + 1)
    previous = {e.id: e for e in book.entries}
    affected = [e.id for e in changed.entries if e != previous.get(e.id)]
    balance = changed.balances[-1] if action is BookAction.BALANCE else None
    event = BookEvent(
        revision=version,
        action=action,
        at=now,
        actor_id=actor,
        count=AccountingDocumentCount(len(affected)),
        entry_ids=affected,
        balance=balance,
    )
    return changed.model_copy(
        update={
            "version": version,
            "updated_at": now,
            "history": [*book.history, event],
            "skipped_duplicates": changed.skipped_duplicates
            if action is BookAction.IMPORT
            else AccountingDocumentCount(0),
        }
    )


def apply_command(
    book: AccountingBookDocument,
    documents: Sequence[AccountingDocument],
    command: BookCommand,
    today: date,
    now: Microseconds,
    user_id: UserId,
) -> AccountingBookDocument:
    action = command.action
    supplied = command.model_fields_set - {"action", "expected_revision"}
    if supplied != _FIELDS.get(action):
        raise ValidationFailedError(
            "Supply only the fields required by this operation."
        )
    if command.expected_revision != book.version or book.closed != (
        action is BookAction.REOPEN
    ):
        raise ConflictError("Refresh the book or explicitly reopen the closed period.")
    view = book_view(book, documents, today)
    if action in (BookAction.ADD, BookAction.IMPORT):
        # A corrected total can invalidate the old match. Its source is still
        # reserved until the owner unlinks or voids the original movement.
        linked = {e.document_id for e in book.entries if not e.voided}
        available = [doc for doc in view.documents if doc.document_id not in linked]
        changed = add_rows(book, command, available, today)
    elif action is BookAction.BALANCE:
        code = command.currency
        if not code or command.opening_minor is None or command.closing_minor is None:
            raise ValidationFailedError(
                "Both balances and their currency are required."
            )
        validate_currency(code)
        balance = BookBalance(
            currency=code,
            opening_minor=command.opening_minor,
            closing_minor=command.closing_minor,
        )
        balances = [b for b in book.balances if b.currency != code]
        changed = book.model_copy(update={"balances": [*balances, balance]})
    elif action is BookAction.CLOSE:
        changed = _close(book, documents, view)
    elif action is BookAction.REOPEN:
        changed = book.model_copy(update={"closed": False, "snapshot": None})
    else:
        replacements = list(book.entries)
        for index, entry in enumerate(replacements):
            if entry.id == command.entry_id:
                replacements[index] = _change(entry, command, view)
                break
        else:
            raise ConflictError("Movement unavailable.")
        changed = book.model_copy(update={"entries": replacements})
    return _record(book, changed, action, now, user_id)


def _detach(entry: BookEntry) -> BookEntry:
    return entry.model_copy(
        update={
            "document_id": None,
            "description": DocumentValue(str(entry.id))
            if entry.source is BookOrigin.DOCUMENT
            else entry.description,
        }
    )


def forget_document(
    book: AccountingBookDocument, document_id: str, now: Microseconds
) -> AccountingBookDocument:
    """Purge even voided links. Keep the independent cash facts and the audit trail."""
    entries: list[BookEntry] = []
    for entry in book.entries:
        if entry.document_id and str(entry.document_id) == document_id:
            entry = _detach(entry)
        entries.append(entry)
    if entries == book.entries:
        return book
    changed = book.model_copy(update={"entries": entries, "snapshot": None})
    return _record(book, changed, BookAction.ERASE_LINK, now, None)
