from app.schemas.dto.accounting import AccountingAvailability, AccountingRequest
from app.use_cases.accounting.document_access import DocumentAccess


class AccountingAvailabilityUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingRequest) -> AccountingAvailability:
        business = self._access.authorized_business(input_data)
        return AccountingAvailability(enabled=self._access.enabled(business.id))
