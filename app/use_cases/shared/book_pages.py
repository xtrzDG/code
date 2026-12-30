from collections.abc import Iterator

from app.contracts.accounting_books import AccountingBookRepoContract
from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.dto.paging import KeysetPosition, KeysetSlice
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.platform.constrained_integers import KeysetReadLimit
from app.schemas.typings.platform.strings import ListItemKey
from app.utilities.accounting.book_key import book_key


def book_pages(
    books: AccountingBookRepoContract, business_id: BusinessId
) -> Iterator[list[AccountingBookDocument]]:
    """Books contain a whole journal each. Keep even a long export bounded."""
    limit = KeysetReadLimit(4)
    after: KeysetPosition | None = None
    while True:
        page = books.page_in_write_order(
            business_id, KeysetSlice(limit=limit, after=after)
        )
        if page:
            yield page
        if len(page) < limit:
            return
        last = page[-1]
        after = KeysetPosition(
            sort_values=(), item_key=ListItemKey(book_key(business_id, last.month))
        )
