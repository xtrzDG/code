from app.schemas.constants.compliance import AuditAction
from app.schemas.dto.accounting import AccountingListRequest, AccountingPage
from app.use_cases.accounting.document_access import DocumentAccess, view
from app.utilities.paging.keyset_paging import finish_page, read_slice


class ListAccountingDocumentsUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingListRequest) -> AccountingPage:
        business = self._access.owner(input_data)
        window = read_slice(input_data.page)
        fetched = self._access.repo.queue(business.id, window)
        rows, cursor = finish_page(
            fetched,
            input_data.page,
            lambda row: int(row.priority),
            lambda row: str(row.id),
        )
        self._access.record(business.id, AuditAction.VIEW, input_data.user_id)
        now = self._access.clock.now_unix()
        return AccountingPage(
            items=[view(row, now) for row in rows], next_cursor=cursor
        )
