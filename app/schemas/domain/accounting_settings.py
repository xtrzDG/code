from base_pydantic_schemas import BaseDocument
from typed_time_provider import Microseconds

from app.schemas.typings.accounting.booleans import StrictReading
from app.schemas.typings.businesses.prefixed_id import BusinessId


class AccountingSettingsDocument(BaseDocument):
    business_id: BusinessId
    strict: StrictReading | None = None
    started_at: Microseconds
    weekly_sent_at: Microseconds | None = None
