from typed_time_provider import Microseconds

from app.schemas.domain.accounting_settings import AccountingSettingsDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.accounting.document_access import DocumentAccess

STRICT_FIRST_WEEKS = 28 * 86400 * 1_000_000


def started(access: DocumentAccess, tenant: BusinessId) -> AccountingSettingsDocument:
    record = access.repo.settings(tenant)
    if record is None:
        now = access.clock.now_unix()
        record = AccountingSettingsDocument(
            business_id=tenant, started_at=now, created_at=now, updated_at=now
        )
        access.repo.save_settings(record)
    return record


def strict_until(record: AccountingSettingsDocument) -> Microseconds:
    return Microseconds(int(record.started_at) + STRICT_FIRST_WEEKS)


def is_strict(record: AccountingSettingsDocument, now: Microseconds) -> bool:
    return record.strict if record.strict is not None else now < strict_until(record)
