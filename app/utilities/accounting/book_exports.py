"""Portable journal, trial balance, reconciliation and open items. No files on disk."""

import csv
import io
from collections import defaultdict
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from zipfile import ZIP_DEFLATED, ZipFile

from babel.numbers import get_currency_precision

from app.schemas.constants.accounting_books import BookKind
from app.schemas.domain.accounting_books import BookEntry
from app.schemas.dto.accounting_books import BookView
from app.schemas.exceptions.application_errors import ConflictError
from app.utilities.privacy.csv_writing import UTF8_BOM, escape_cell

CASH_IN = {BookKind.INCOME, BookKind.REIMBURSEMENT, BookKind.TRANSFER_IN}
REVENUE = {BookKind.INCOME, BookKind.REFUND}
COST = {BookKind.EXPENSE, BookKind.REIMBURSEMENT}


def _money(value: int | None, code: str) -> Decimal | None:
    return (
        Decimal(value).scaleb(-get_currency_precision(code))
        if value is not None
        else None
    )


def _cell(value: object) -> str:
    # Typed counters include their class name in str(). CSV consumers need digits.
    if isinstance(value, int):
        return str(int(value))
    if isinstance(value, Decimal):
        return format(value, "f")
    return escape_cell(str(value).lstrip("\ufeff\r\n\t ")) if value is not None else ""


def _write(
    archive: ZipFile, name: str, columns: str, rows: Iterable[tuple[object, ...]]
) -> None:
    data = io.StringIO()
    data.write(UTF8_BOM)
    writer = csv.writer(data)
    writer.writerow(columns.split())
    for row in rows:
        writer.writerow([_cell(value) for value in row])
    archive.writestr(name + ".csv", data.getvalue().encode())


def _accounts(entry: BookEntry) -> tuple[str, str]:
    if entry.kind in REVENUE:
        counterpart = "income.sales"
    elif entry.kind in COST:
        counterpart = "expense." + str(entry.category or "other")
    else:
        counterpart = "clearing.transfers"
    return (
        ("asset.cash", counterpart)
        if entry.kind in CASH_IN
        else (counterpart, "asset.cash")
    )


def _journal(archive: ZipFile, view: BookView) -> None:
    ledger: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    rows: list[tuple[object, ...]] = []
    for entry in sorted(view.entries, key=lambda item: item.date):
        if entry.voided:
            continue
        code = entry.currency
        amount = _money(entry.amount_minor, code)
        for side, account in enumerate(_accounts(entry)):
            ledger[code, account][side] += entry.amount_minor
            rows.append(
                (
                    entry.id,
                    entry.date,
                    entry.source,
                    entry.description,
                    entry.kind,
                    entry.document_id,
                    code,
                    account,
                    amount if side == 0 else None,
                    amount if side == 1 else None,
                )
            )
    _write(
        archive,
        "journal",
        "entry_id date source description kind "
        "document_id currency account debit credit",
        rows,
    )
    _write(
        archive,
        "trial_balance",
        "currency account debit credit net_debit",
        (
            (
                code,
                account,
                _money(debit, code),
                _money(credit, code),
                _money(debit - credit, code),
            )
            for (code, account), (debit, credit) in sorted(ledger.items())
        ),
    )


def book_zip(view: BookView) -> bytes:
    if view.stale:
        raise ConflictError(
            "Resolve changes to the supporting documents before export."
        )
    sink = io.BytesIO()
    with ZipFile(sink, "w", compression=ZIP_DEFLATED) as archive:
        deadline = (
            datetime.fromtimestamp(int(view.purge_after) // 1_000_000, UTC).isoformat()
            if view.purge_after is not None
            else None
        )
        _write(
            archive,
            "period",
            "month revision state basis retention_until_utc",
            [
                (
                    view.month,
                    view.revision,
                    "closed" if view.closed else "open",
                    "cash",
                    deadline,
                )
            ],
        )
        _journal(archive, view)
        _write(
            archive,
            "reconciliation",
            "month revision state currency income expenses "
            "result movement opening closing difference unlinked_documents",
            (
                (
                    view.month,
                    view.revision,
                    "closed" if view.closed else "open",
                    t.currency,
                    *(
                        _money(value, t.currency)
                        for value in (
                            t.income_minor,
                            t.expense_minor,
                            t.net_minor,
                            t.movement_minor,
                            t.opening_minor,
                            t.closing_minor,
                            t.difference_minor,
                            t.unpaid_minor,
                        )
                    ),
                )
                for t in view.totals
            ),
        )
        _write(
            archive,
            "documents",
            "document_id kind vendor issued due "
            "category currency total entry_id status",
            (
                (
                    d.document_id,
                    d.kind,
                    d.vendor,
                    d.date,
                    d.due_date,
                    d.category,
                    d.currency,
                    _money(d.amount_minor, d.currency),
                    d.entry_id,
                    "linked"
                    if d.entry_id
                    else "past_due_unlinked"
                    if d.overdue
                    else "unlinked",
                )
                for d in view.documents
            ),
        )
        _write(
            archive,
            "history",
            "revision unix_microseconds at_utc action count "
            "entry_ids currency opening closing",
            (
                (
                    e.revision,
                    e.at,
                    (
                        datetime(1970, 1, 1, tzinfo=UTC)
                        + timedelta(microseconds=int(e.at))
                    ).isoformat(),
                    e.action,
                    e.count,
                    " ".join(map(str, e.entry_ids)),
                    e.balance.currency if e.balance else None,
                    _money(e.balance.opening_minor, e.balance.currency)
                    if e.balance
                    else None,
                    _money(e.balance.closing_minor, e.balance.currency)
                    if e.balance
                    else None,
                )
                for e in view.history
            ),
        )
        _write(
            archive,
            "voided",
            "entry_id date kind currency amount description",
            (
                (
                    e.id,
                    e.date,
                    e.kind,
                    e.currency,
                    _money(e.amount_minor, e.currency),
                    e.description,
                )
                for e in view.entries
                if e.voided
            ),
        )
    return sink.getvalue()
