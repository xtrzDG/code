from typed_time_provider import Microseconds

from app.repositories.accounting_book_repository import AccountingBookRepository
from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.utilities.accounting.book_key import book_key
from app.utilities.storage.storage_scope_context import StorageScopeContext
from tests.storage.conftest import PostgresCollectionFactory


def test_book_keys_and_retention_are_isolated_by_database_rls(
    postgres_collections: PostgresCollectionFactory, storage_scope: StorageScopeContext
) -> None:
    collection = postgres_collections(AccountingBookDocument, "accounting_books")
    repo = AccountingBookRepository(collection)
    early = Microseconds(10)
    cutoff = Microseconds(20)
    a, b = BusinessId(), BusinessId()
    month, following = AccountingMonth("2026-09"), AccountingMonth("2026-10")
    for tenant, selected, instant in (
        (a, month, early),
        (a, following, cutoff),
        (b, month, early),
    ):
        with storage_scope.scoped_to_business(tenant):
            repo.save(
                AccountingBookDocument(
                    business_id=tenant,
                    month=selected,
                    created_at=instant,
                    updated_at=instant,
                )
            )
    with storage_scope.scoped_to_business(a):
        assert collection.get(book_key(b, month)) is None
        assert repo.purge_before(b, cutoff) == 0
        assert repo.purge_before(a, cutoff) == 1
        assert repo.get(a, month) is None
        assert repo.get(a, following) is not None
    with storage_scope.scoped_to_business(b):
        assert repo.get(b, month) is not None
