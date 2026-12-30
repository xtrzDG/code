from typing import Protocol

from typed_time_provider import Microseconds

from app.contracts.repo_contract import RepoContract
from app.contracts.repositories.business_document_pages import (
    BusinessDocumentPagesContract,
)
from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_integers import DocumentCount


class AccountingBookRepoContract(
    RepoContract, BusinessDocumentPagesContract[AccountingBookDocument], Protocol
):
    def get(
        self, business_id: BusinessId, month: AccountingMonth
    ) -> AccountingBookDocument | None: ...
    def save(self, book: AccountingBookDocument) -> None: ...
    def purge_before(
        self, business_id: BusinessId, before: Microseconds
    ) -> DocumentCount: ...
