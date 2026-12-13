from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.businesses.prefixed_id import BusinessId


def book_key(business_id: BusinessId, month: AccountingMonth) -> str:
    """Technical collection key, shared by point reads and pagination cursors."""
    return f"{business_id}/{month}"
