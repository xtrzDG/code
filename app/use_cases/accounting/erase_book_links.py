from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.shared.book_pages import book_pages
from app.utilities.accounting.books import forget_document


def erase_book_links(
    access: DocumentAccess, original: AccountingDocument, actor: UserId | None
) -> None:
    # A correction may have moved the source out of its original month.
    # Check every retained book of this business, in bounded keyset pages.
    for page in book_pages(access.books, original.business_id):
        for book in page:
            cleaned = forget_document(book, str(original.id), access.clock.now_unix())
            if cleaned.version != book.version:
                access.books.save(cleaned)
                access.record_book(
                    book.business_id, AuditAction.UPDATE, actor, book.month
                )
