from typed_time_provider import Microseconds

from app.contracts.accounting_books import AccountingBookRepoContract
from app.repositories.business_scoped_repository import BusinessScopedRepository
from app.repositories.document_queries import CREATED_AT_FIELD, of_business, time_range
from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_integers import DocumentCount
from app.utilities.accounting.book_key import book_key


class AccountingBookRepository(
    BusinessScopedRepository[AccountingBookDocument], AccountingBookRepoContract
):
    def get(
        self, business_id: BusinessId, month: AccountingMonth
    ) -> AccountingBookDocument | None:
        return self._load(business_id, book_key(business_id, month))

    def save(self, book: AccountingBookDocument) -> None:
        self._store(book_key(book.business_id, book.month), book)

    def purge_before(
        self, business_id: BusinessId, before: Microseconds
    ) -> DocumentCount:
        return self._collection.delete_by_range(
            time_range(CREATED_AT_FIELD, ending_before=before),
            (of_business(business_id),),
        )
