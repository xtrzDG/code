import csv
import io
from decimal import Decimal
from zipfile import ZipFile

import pytest
from typed_time_provider import Microseconds

from app.schemas.exceptions.application_errors import ConflictError
from app.utilities.accounting.book_exports import book_zip
from app.utilities.accounting.books import book_view
from tests.accounting.book_cases import TODAY, empty, invoice, post, row


def _read(archive: ZipFile, name: str) -> list[dict[str, str]]:
    data = archive.read(name + ".csv").decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(data)))


def test_accountant_receives_balanced_postings_per_currency_and_exact_decimals() -> (
    None
):
    book = empty()
    doc = invoice(book)
    moves = [
        row(),
        row("income", 20000),
        row("refund", 2300),
        row("reimbursement", 500),
        row("transfer_in", 2500),
        row("transfer_out", 400),
        row("expense", 428, currency="JPY", description="  =1+2"),
        row("income", 1142, currency="KWD", description="شركة, 東京"),
    ]
    imported = post(book, "import", doc, rows=moves)
    usd = post(
        imported, "balance", doc, currency="USD", opening_minor=1000, closing_minor=7070
    )
    assert book_view(usd, [doc], TODAY).totals[-1].difference_minor == 0
    with pytest.raises(ConflictError):
        post(usd, "close", doc)
    jpy = post(usd, "balance", doc, currency="JPY", opening_minor=0, closing_minor=-428)
    ready = post(
        jpy, "balance", doc, currency="KWD", opening_minor=0, closing_minor=1142
    )
    closed = post(ready, "close", doc)
    view = book_view(closed, [doc], TODAY).model_copy(
        update={"purge_after": Microseconds(1_800_000_000_000_000)}
    )
    yen, dinar, dollar = view.totals
    assert yen.net_minor == -428 and dinar.net_minor == 1142
    assert dollar.income_minor == 17700 and dollar.expense_minor == 13730
    assert dollar.net_minor == 3970 and dollar.movement_minor == 6070
    with ZipFile(io.BytesIO(book_zip(view))) as archive:
        period = _read(archive, "period")[0]
        assert period["retention_until_utc"] == "2027-01-15T08:00:00+00:00"
        assert period["basis"] == "cash" and period["month"] == "2026-12"
        assert period["revision"] == "5"
        assert {r["revision"] for r in _read(archive, "reconciliation")} == {"5"}
        events = _read(archive, "history")
        assert [int(r["revision"]) for r in events] == list(range(1, 6))
        assert [int(r["unix_microseconds"]) for r in events] == [
            e.at for e in view.history
        ]
        assert events[0]["at_utc"] == "1970-01-01T00:00:00.000100+00:00"
        assert [int(r["count"]) for r in events] == [e.count for e in view.history]
        journal = _read(archive, "journal")
        assert len(journal) == 2 * len(moves)
        for item in imported.entries:
            lines = [r for r in journal if r["entry_id"] == str(item.id)]
            assert len(lines) == 2 and lines[0]["debit"] == lines[1]["credit"]
            assert not lines[0]["credit"] and not lines[1]["debit"]
        trial = _read(archive, "trial_balance")
        for code in ("USD", "JPY", "KWD"):
            assert (
                sum(Decimal(r["net_debit"]) for r in trial if r["currency"] == code)
                == 0
            )
        assert any(r["description"] == "'=1+2" and r["debit"] == "428" for r in journal)
        assert any(
            r["description"] == "شركة, 東京" and r["credit"] == "1.142" for r in journal
        )
        totals = _read(archive, "reconciliation")
        assert totals[0]["result"] == "-428" and totals[0]["state"] == "closed"
        assert totals[-1]["movement"] == "60.70" and totals[-1]["result"] == "39.70"
        assert _read(archive, "documents")[0]["status"] == "linked"
        assert _read(archive, "history")[-1]["action"] == "close"
        assert _read(archive, "voided") == []


def test_void_is_traceable_and_cannot_be_restored_over_a_new_bank_payment() -> None:
    first = post(empty(), "add", rows=[row()])
    entry_id = first.entries[0].id
    voided = post(first, "void", entry_id=entry_id)
    with ZipFile(io.BytesIO(book_zip(book_view(voided, [], TODAY)))) as archive:
        assert not _read(archive, "journal")
        assert _read(archive, "voided")[0]["entry_id"] == str(entry_id)
    replacement = post(voided, "import", rows=[row()])
    with pytest.raises(ConflictError):
        post(replacement, "restore", entry_id=entry_id)
    assert post(voided, "restore", entry_id=entry_id).entries == first.entries


def test_reference_and_unreferenced_occurrences_are_independent() -> None:
    anonymous = row()
    named = row(reference="first")
    first = post(empty(), "import", rows=[named, anonymous])
    replay = post(first, "import", rows=[anonymous, named])
    assert replay.skipped_duplicates == 2 and replay.entries == first.entries


def test_changing_bank_columns_or_classification_does_not_duplicate_cash() -> None:
    for a, b in ((row(), row(reference="abc")), (row(reference="abc"), row())):
        first = post(empty(), "import", rows=[a])
        with pytest.raises(ConflictError):
            post(first, "import", rows=[b])
    transfer = post(empty(), "import", rows=[row("transfer_out")])
    replay = post(transfer, "import", rows=[row("expense")])
    assert replay.entries == transfer.entries and replay.skipped_duplicates == 1
    assert book_view(replay, [], TODAY).totals[0].net_minor == 0
    incoming = post(transfer, "import", rows=[row("income")])
    assert len(incoming.entries) == 2


def test_prior_payments_compete_for_receipts_even_with_a_bank_prefix() -> None:
    book = empty()
    doc = invoice(book)
    prior = post(book, "import", rows=[row(reference="A")])
    combined = post(prior, "import", doc, rows=[row(reference="B")])
    assert len(combined.entries) == 2 and all(
        not e.document_id for e in combined.entries
    )
    assert book_view(combined, [doc], TODAY).documents[0].overdue
    manual = post(book, "add", doc, rows=[row(document_id=doc.id)])
    with pytest.raises(ConflictError):
        post(manual, "import", doc, rows=[row(description="POS Supplies Co 117")])
