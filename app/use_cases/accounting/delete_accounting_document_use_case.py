from app.schemas.constants.accounting import DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.dto.accounting import AccountingItemRequest
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.accounting.erase_book_links import erase_book_links
from app.use_cases.shared.storage_transaction import in_unit_of_work


class DeleteAccountingDocumentUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingItemRequest) -> None:
        business = self._access.owner(input_data)
        with self._access.lock(business.id):
            erase(
                self._access,
                self._access.get(business.id, input_data.document_id),
                input_data.user_id,
            )


def erase(
    access: DocumentAccess, row: AccountingDocument, actor: UserId | None
) -> None:
    # The worker resumes a partial deletion even if the rollout is later disabled.
    access.repo.save(row.model_copy(update={"state": DocumentReviewState.DELETING}))
    access.vault.delete(row.business_id, row.id)
    with in_unit_of_work(access.unit):
        erase_book_links(access, row, actor)
        access.record(
            row.business_id,
            AuditAction.DELETE if actor is not None else AuditAction.RETENTION_PURGE,
            actor,
            row.id,
        )
        access.repo.delete(row.business_id, row.id)
