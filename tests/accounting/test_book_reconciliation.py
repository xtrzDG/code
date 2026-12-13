import pytest
from pydantic import ValidationError

from app.schemas.constants.accounting import DocumentReviewState
from app.schemas.exceptions.application_errors import (
    ConflictError,
    ValidationFailedError,
)
from app.utilities.accounting.book_exports import book_zip
from app.utilities.accounting.books import book_view, forget_document
from tests.accounting.book_cases import TODAY, empty, invoice, post, row


def test_two_strict_matches_and_missed_signals_are_not_invented_payments() -> None:
    book = empty()
    doc = invoice(book)
    before = book_view(book, [doc], TODAY)
    assert (
        before.totals[0].unpaid_minor == 14230 and before.totals[0].expense_minor == 0
    )
    assert before.documents[0].overdue
    for moves in [
        [row(), row()],
        [row(currency="CAD")],
        [row("income")],
        [row(description="Another")],
        [row(date="2026-12-06")],
        [row(amount=14231)],
    ]:
        assert all(
            not e.document_id for e in post(book, "import", doc, rows=moves).entries
        )
    assert (
        post(book, "import", doc, invoice(book), rows=[row()]).entries[0].document_id
        is None
    )
    matched = post(book, "import", doc, rows=[row()])
    entry = matched.entries[0]
    assert entry.document_id == doc.id and entry.category == doc.spend_category
    paid = book_view(matched, [doc], TODAY)
    assert not paid.documents[0].overdue and paid.totals[0].unpaid_minor == 0
    assert paid.totals[0].expense_minor == 14230
    unlinked = post(matched, "unmatch", doc, entry_id=entry.id)
    assert book_view(unlinked, [doc], TODAY).documents[0].overdue
    linked = post(unlinked, "match", doc, entry_id=entry.id, document_id=doc.id)
    assert linked.entries == matched.entries
    with pytest.raises(ConflictError):
        post(linked, "match", doc, entry_id=entry.id, document_id=doc.id)


def test_same_statement_reordered_or_retried_preserves_its_multiplicity() -> None:
    moves = [row(), row(), row("income", 500, reference="private-reference")]
    first = post(empty(), "import", rows=moves)
    assert "private-reference" not in first.model_dump_json()
    second = post(first, "import", rows=list(reversed(moves)))
    assert second.skipped_duplicates == 3 and second.entries == first.entries
    assert book_view(second, [], TODAY).totals[0].net_minor == 500 - 2 * 14230
    with pytest.raises(ConflictError):
        post(
            second,
            "import",
            rows=[
                row("income", 100),
                row("income", 600, reference="private-reference"),
            ],
        )
    assert len(second.entries) == 3
    void = post(second, "void", entry_id=second.entries[0].id)
    again = post(void, "import", rows=moves)
    assert again.entries == void.entries and again.skipped_duplicates == 3
    assert (
        post(again, "restore", entry_id=second.entries[0].id).entries == first.entries
    )


def test_close_prevents_in_place_rewrite_and_detects_corrected_evidence() -> None:
    book = empty()
    doc = invoice(book)
    entry = post(book, "add", doc, rows=[row(document_id=doc.id)])
    with pytest.raises(ConflictError):
        post(entry, "close", doc)
    off = post(
        entry, "balance", doc, currency="USD", opening_minor=20000, closing_minor=5771
    )
    assert book_view(off, [doc], TODAY).totals[0].difference_minor == 1
    with pytest.raises(ConflictError):
        post(off, "close", doc)
    ok = post(
        off, "balance", doc, currency="USD", opening_minor=20000, closing_minor=5770
    )
    with pytest.raises(ConflictError):
        post(
            ok,
            "close",
            doc,
            invoice(book).model_copy(
                update={"state": DocumentReviewState.NEEDS_ONE_ANSWER}
            ),
        )
    locked = post(ok, "close", doc)
    with pytest.raises(ConflictError):
        post(locked, "add", doc, rows=[row("income")])
    assert locked.closed and not book_view(locked, [doc], TODAY).stale
    corrected = invoice(book, 14231).model_copy(update={"id": doc.id})
    changed = book_view(locked, [corrected], TODAY)
    assert changed.stale and changed.totals[0].expense_minor == 14230
    with pytest.raises(ConflictError):
        book_zip(changed)
    reopened = post(locked, "reopen", corrected)
    assert not reopened.closed and book_view(reopened, [corrected], TODAY).stale
    with pytest.raises(ConflictError):
        post(reopened, "close", corrected)
    clear = post(reopened, "unmatch", corrected, entry_id=entry.entries[0].id)
    assert not book_view(clear, [corrected], TODAY).stale
    assert [e.revision for e in clear.history] == list(range(1, 7))
    assert clear.history[-1].entry_ids == [entry.entries[0].id]


def test_erasure_redacts_a_voided_document_payment_without_rewriting_amount() -> None:
    book = empty()
    doc = invoice(book)
    first = post(book, "add", doc, rows=[row(document_id=doc.id)])
    entry = first.entries[0]
    void = post(first, "void", doc, entry_id=entry.id)
    clean = forget_document(void, str(doc.id), void.updated_at)
    assert str(doc.id) not in clean.model_dump_json()
    assert str(entry.description) not in clean.model_dump_json()
    assert clean.entries[0].amount_minor == entry.amount_minor
    assert forget_document(clean, str(doc.id), void.updated_at) is clean
    assert post(clean, "restore", entry_id=entry.id).entries[0].document_id is None


def test_no_cross_tenant_link_currency_or_implicit_overwrite() -> None:
    book = empty()
    doc = invoice(book)
    with pytest.raises(ConflictError):
        book_view(book, [invoice(empty())], TODAY)
    with pytest.raises(ConflictError):
        post(book, "add", rows=[row(document_id=doc.id)])
    with pytest.raises(ConflictError):
        post(book, "add", doc, rows=[row(currency="EUR", document_id=doc.id)])
    first = post(book, "add", doc, rows=[row(document_id=doc.id)])
    for command in ("add", "import"):
        with pytest.raises(ConflictError):
            post(
                first,
                command,
                doc,
                rows=[row(document_id=doc.id) if command == "add" else row()],
            )
    with pytest.raises(ConflictError):
        post(first, "add", doc, expected_revision=0, rows=[row("income")])
    with pytest.raises(ConflictError):
        post(post(book, "import", rows=[row()]), "add", rows=[row()])


@pytest.mark.parametrize(
    "bad",
    [
        row(amount=-1),
        row(amount=0),
        row(amount=10**12),
        row(currency="XXX"),
        row(currency="ZZZ"),
        row(description="   "),
        row(date="2026-11-30"),
        row(date="2026-12-14"),
        row(reference=" "),
    ],
)
def test_bad_statement_is_never_partially_accepted(bad: dict[str, object]) -> None:
    book = empty()
    with pytest.raises((ValidationFailedError, ValidationError)):
        post(book, "import", rows=[row(), bad])
    assert not book.entries and not book.history


def test_batch_and_operation_limits_are_enforced() -> None:
    book = empty()
    with pytest.raises(ValidationError):
        post(book, "import", rows=[row()] * 501)
    for command in (
        "erase_link",
        "balance",
        "add",
        "match",
        "unmatch",
        "restore",
        "import",
    ):
        with pytest.raises(ValidationFailedError):
            post(book, command)
    with pytest.raises(ValidationFailedError):
        post(book, "add", rows=[row(), row()])
    with pytest.raises(ValidationFailedError):
        post(book, "close", rows=[row()])


def test_old_link_blocks_a_second_payment_until_explicitly_unlinked() -> None:
    book = empty()
    doc = invoice(book)
    paid = post(book, "add", doc, rows=[row(document_id=doc.id)])
    corrected = invoice(book, 14900).model_copy(update={"id": doc.id})
    with pytest.raises(ConflictError):
        post(paid, "add", corrected, rows=[row(amount=14900, document_id=doc.id)])
    imported = post(paid, "import", corrected, rows=[row(amount=14900)])
    second = imported.entries[1]
    assert not second.document_id
    with pytest.raises(ConflictError):
        post(imported, "match", corrected, entry_id=second.id, document_id=doc.id)
    unlinked = post(imported, "unmatch", corrected, entry_id=paid.entries[0].id)
    resolved = post(
        unlinked, "match", corrected, entry_id=second.id, document_id=doc.id
    )
    assert not book_view(resolved, [corrected], TODAY).stale
