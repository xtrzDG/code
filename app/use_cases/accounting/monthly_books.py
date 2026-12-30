from typed_time_provider import Microseconds

from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.accounting import AccountingMonthRequest
from app.schemas.dto.accounting_book_requests import AccountingBookChangeRequest
from app.schemas.dto.accounting_books import BookView
from app.schemas.dto.accounting_download import DocumentDownload, download
from app.schemas.dto.paging import KeysetPosition, KeysetSlice
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.platform.constrained_integers import KeysetReadLimit
from app.schemas.typings.platform.strings import ListItemKey
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.shared.storage_transaction import in_unit_of_work
from app.utilities.accounting.book_exports import book_zip
from app.utilities.accounting.books import apply_command, book_view
from app.utilities.knowledge.schedule_exception_rules import business_today


def _purge_after(
    book: AccountingBookDocument, business: BusinessDocument
) -> Microseconds:
    return Microseconds(
        int(book.created_at) + int(business.recording_retention_days) * 86_400_000_000
    )


class MonthlyBooks:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def _load(
        self, request: AccountingMonthRequest, now: Microseconds
    ) -> tuple[AccountingBookDocument, list[AccountingDocument]]:
        repo = self._access.repo
        tenant, month = request.business_id, request.month
        book = self._access.books.get(tenant, month) or AccountingBookDocument(
            business_id=tenant, month=month, created_at=now, updated_at=now
        )
        limit = KeysetReadLimit(1000)
        sources = repo.page(tenant, KeysetSlice(limit=limit), month)
        if len(sources) == limit:
            after = KeysetPosition(
                sort_values=(), item_key=ListItemKey(str(sources[-1].id))
            )
            if repo.page(
                tenant, KeysetSlice(limit=KeysetReadLimit(1), after=after), month
            ):
                raise ConflictError(
                    "The monthly book supports at most 1,000 source documents."
                )
        return book, sources

    def _read(self, request: AccountingMonthRequest, *, exporting: bool) -> BookView:
        access = self._access
        # The month view contains a complete copy of its financial ledger.
        business = access.owner(request, exporting=True)
        with access.lock(business.id):
            now = access.clock.now_unix()
            book, sources = self._load(request, now)
            view = book_view(book, sources, business_today(business, now))
            access.record_book(
                business.id,
                AuditAction.EXPORT if exporting else AuditAction.VIEW,
                request.user_id,
                request.month,
            )
            return view.model_copy(
                update={
                    "skipped_duplicates": AccountingDocumentCount(0),
                    "purge_after": _purge_after(book, business),
                }
            )

    def get(self, request: AccountingMonthRequest) -> BookView:
        return self._read(request, exporting=False)

    def change(self, request: AccountingBookChangeRequest) -> BookView:
        access = self._access
        business = access.owner(request, exporting=True)
        with access.write(business.id), in_unit_of_work(access.unit):
            now = access.clock.now_unix()
            today = business_today(business, now)
            book, sources = self._load(request, now)
            deadline = _purge_after(book, business)
            if now > deadline:
                raise ConflictError(
                    "The book has reached its retention limit and cannot be changed."
                )
            updated = apply_command(
                book, sources, request.command, today, now, request.user_id
            )
            view = book_view(updated, sources, today)
            access.books.save(updated)
            access.record_book(
                business.id, AuditAction.UPDATE, request.user_id, request.month
            )
            return view.model_copy(update={"purge_after": deadline})

    def export(self, request: AccountingMonthRequest) -> DocumentDownload:
        view = self._read(request, exporting=True)
        return download(
            f"books-{request.month}.zip", "application/zip", (book_zip(view),)
        )
