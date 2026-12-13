"""An accountant's own CSV and ZIP; only safe generated names appear in ZIP entries."""

import io
import zipfile
from collections.abc import Buffer, Iterator
from datetime import UTC, datetime
from decimal import Decimal

from babel.numbers import get_currency_precision

from app.schemas.constants.accounting import AccountingMediaType, DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.dto.accounting import AccountingExportRequest, AccountingItemRequest
from app.schemas.dto.accounting_download import DocumentDownload, download
from app.schemas.dto.paging import KeysetPosition, KeysetSlice
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.platform.constrained_integers import KeysetReadLimit
from app.schemas.typings.platform.strings import ListItemKey
from app.use_cases.accounting.document_access import DocumentAccess
from app.utilities.privacy.csv_writing import UTF8_BOM, csv_line

EXTENSIONS = {
    AccountingMediaType.PDF: "pdf",
    AccountingMediaType.PNG: "png",
    AccountingMediaType.JPEG: "jpg",
    AccountingMediaType.WEBP: "webp",
}
COLUMNS = (
    "document_id",
    "original",
    "kind",
    "status",
    "document_date",
    "amount",
    "subtotal",
    "tax",
    "tax_id",
    "currency",
    "vendor",
    "category",
    "due_date",
    "expiry_date",
    "included_in_spend",
    "reviewed_at_utc",
)


def original_name(row: AccountingDocument) -> str:
    return f"{row.id}.{EXTENSIONS[row.media_type]}"


def selected_rows(
    access: DocumentAccess, request: AccountingExportRequest
) -> Iterator[AccountingDocument]:
    after: KeysetPosition | None = None
    size = KeysetReadLimit(100)
    while True:
        rows = access.repo.page(
            request.business_id, KeysetSlice(limit=size, after=after), request.month
        )
        for row in rows:
            if row.state not in (
                DocumentReviewState.DELETING,
                DocumentReviewState.UPLOADING,
            ):
                yield row
        if len(rows) < size:
            return
        after = KeysetPosition(sort_values=(), item_key=ListItemKey(str(rows[-1].id)))


def csv_row(row: AccountingDocument) -> bytes:
    fields = row.fields

    def money(value: int | None) -> str:
        return (
            format(Decimal(value).scaleb(-get_currency_precision(fields.currency)), "f")
            if value is not None and fields.currency
            else ""
        )

    values = (
        row.id,
        original_name(row),
        row.kind,
        row.state,
        fields.document_date,
        money(fields.amount_minor),
        money(fields.subtotal_minor),
        money(fields.tax_minor),
        fields.tax_id,
        fields.currency,
        fields.vendor,
        row.spend_category if row.spend_currency is not None else fields.category,
        fields.due_date,
        fields.expiry_date,
        "yes" if row.spend_amount is not None else "no",
        datetime.fromtimestamp(int(row.reviewed_at) / 1_000_000, UTC).isoformat()
        if row.reviewed_at is not None
        else "",
    )
    return csv_line([str(v) if v is not None else "" for v in values]).encode()


class ZipOutput(io.RawIOBase):
    """A non-seekable ZIP sink that sends completed blocks to the client."""

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[bytes] = []
        self.offset = 0

    def write(self, data: Buffer) -> int:
        block = bytes(data)
        self.blocks.append(block)
        self.offset += len(block)
        return len(block)

    def tell(self) -> int:
        return self.offset

    def drain(self) -> Iterator[bytes]:
        blocks, self.blocks = self.blocks, []
        yield from blocks


def csv_chunks(rows: list[AccountingDocument]) -> Iterator[bytes]:
    yield (UTF8_BOM + csv_line(COLUMNS)).encode()
    for row in rows:
        yield csv_row(row)


def zip_chunks(
    access: DocumentAccess, rows: list[AccountingDocument]
) -> Iterator[bytes]:
    # The immutable snapshot is the manifest of this download; originals stream
    # in bounded blocks. No plaintext temporary file or archive is persisted.
    sink = ZipOutput()
    with zipfile.ZipFile(sink, "w", allowZip64=True) as archive:
        with archive.open("documents.csv", "w", force_zip64=True) as manifest:
            for piece in csv_chunks(rows):
                manifest.write(piece)
                yield from sink.drain()
        for row in rows:
            pieces = access.vault.read(row.business_id, row.id)
            if pieces is None:
                raise ConflictError("An original is unavailable. Try the export again.")
            with archive.open(original_name(row), "w", force_zip64=True) as item:
                for piece in pieces:
                    item.write(piece)
                    yield from sink.drain()
            yield from sink.drain()
    yield from sink.drain()


class AccountingExports:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def original(self, request: AccountingItemRequest) -> DocumentDownload:
        self._access.owner(request, exporting=True)
        row = self._access.get(request.business_id, request.document_id)
        pieces = self._access.vault.read(row.business_id, row.id)
        if pieces is None or row.state is DocumentReviewState.DELETING:
            raise ConflictError("The original is unavailable.")
        self._access.record(
            row.business_id, AuditAction.EXPORT, request.user_id, row.id
        )
        return download(original_name(row), row.media_type.value, pieces)

    def csv(self, request: AccountingExportRequest) -> DocumentDownload:
        rows = self._snapshot(request)
        return download("documents.csv", "text/csv", csv_chunks(rows))

    def zip(self, request: AccountingExportRequest) -> DocumentDownload:
        rows = self._snapshot(request)
        return download(
            "documents.zip", "application/zip", zip_chunks(self._access, rows)
        )

    def _snapshot(self, request: AccountingExportRequest) -> list[AccountingDocument]:
        self._access.owner(request, exporting=True)
        rows = list(selected_rows(self._access, request))
        self._access.record(request.business_id, AuditAction.EXPORT, request.user_id)
        return rows
