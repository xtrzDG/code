from collections import deque
from collections.abc import Iterator

from app.contracts.accounting import AccountingRepoContract
from app.schemas.constants.accounting import DocumentReviewState
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.dto.paging import KeysetPosition, KeysetSlice
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.platform.constrained_integers import KeysetReadLimit
from app.schemas.typings.platform.strings import ListItemKey
from app.utilities.accounting.normalization import vendor_key


def related(
    repo: AccountingRepoContract, tenant: BusinessId, field: str, value: str
) -> Iterator[AccountingDocument]:
    window = KeysetSlice(limit=KeysetReadLimit(100))
    while True:
        rows = repo.related(tenant, field, value, window)
        yield from rows
        if len(rows) < int(window.limit):
            break
        window = KeysetSlice(
            limit=window.limit,
            after=KeysetPosition(
                sort_values=(), item_key=ListItemKey(str(rows[-1].id))
            ),
        )


def duplicate_or_memory(
    repo: AccountingRepoContract,
    row: AccountingDocument,
    fields: AccountingFields,
    *,
    strict: bool,
) -> tuple[AccountingDocument | None, AccountingFields | None]:
    ignored = {row.id, row.replaces_document_id}
    excluded = (
        DocumentReviewState.UPLOADING,
        DocumentReviewState.DELETING,
        DocumentReviewState.SUPERSEDED,
        DocumentReviewState.DUPLICATE,
    )
    duplicate = None
    if row.original_hash:
        duplicate = next(
            (
                doc
                for doc in related(
                    repo, row.business_id, "original_hash", str(row.original_hash)
                )
                if doc.id not in ignored and doc.state not in excluded
            ),
            None,
        )
    key = vendor_key(fields.vendor)
    if not key:
        return duplicate, None
    count = 3 if strict else 2
    confirmed: deque[AccountingDocument] = deque(maxlen=count)
    for other in related(repo, row.business_id, "vendor_key", str(key)):
        if other.id in ignored or other.state in excluded:
            continue
        old = other.fields
        if (
            not duplicate
            and fields.document_date
            and old.document_date
            and fields.currency
            and fields.currency == old.currency
            and fields.amount_minor is not None
            and old.amount_minor is not None
            and abs(int(fields.amount_minor) - int(old.amount_minor)) <= 1
            and abs((fields.document_date - old.document_date).days) <= 1
        ):
            duplicate = other
        if other.owner_confirmed:
            recent_docs = sorted(
                (*confirmed, other),
                key=lambda doc: (doc.reviewed_at or doc.updated_at, str(doc.id)),
            )
            confirmed = deque(recent_docs[-count:], maxlen=count)
    if len(confirmed) < count:
        return duplicate, None
    # The most recent confirmed values must agree. Never learn money or dates.
    recent = [doc.fields for doc in confirmed]
    stable_category = {f.category for f in recent}
    stable_tax = {f.tax_id for f in recent}
    return duplicate, AccountingFields(
        category=recent[-1].category if len(stable_category) == 1 else None,
        tax_id=recent[-1].tax_id if len(stable_tax) == 1 else None,
    )
