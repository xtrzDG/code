from collections.abc import Iterable
from typing import Protocol

from typed_time_provider import Microseconds

from app.contracts.repo_contract import RepoContract
from app.contracts.repositories.business_document_pages import (
    BusinessDocumentPagesContract,
)
from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.accounting_settings import AccountingSettingsDocument
from app.schemas.dto.paging import KeysetSlice
from app.schemas.dto.storage_aggregates import DocumentGroupCount
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId


class AccountingRepoContract(
    RepoContract, BusinessDocumentPagesContract[AccountingDocument], Protocol
):
    def state_groups(
        self,
        tenant: BusinessId,
        since: Microseconds | None,
        before: Microseconds | None = None,
    ) -> list[DocumentGroupCount]: ...
    def precision_groups(self) -> list[DocumentGroupCount]: ...
    def settings(self, tenant: BusinessId) -> AccountingSettingsDocument | None: ...
    def save_settings(self, settings: AccountingSettingsDocument) -> None: ...
    def queue(
        self, tenant: BusinessId, window: KeysetSlice
    ) -> list[AccountingDocument]: ...
    def related(
        self, tenant: BusinessId, field: str, value: str, window: KeysetSlice
    ) -> list[AccountingDocument]: ...
    def save(self, document: AccountingDocument) -> None: ...
    def get(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> AccountingDocument | None: ...
    def delete(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> None: ...
    def spend(
        self, business_id: BusinessId, month: AccountingMonth
    ) -> list[DocumentGroupCount]: ...
    def page(
        self,
        business_id: BusinessId,
        window: KeysetSlice,
        month: AccountingMonth | None = None,
    ) -> list[AccountingDocument]: ...


class AccountingVaultContract(Protocol):
    def put(
        self, business_id: BusinessId, document_id: AccountingDocumentId, content: bytes
    ) -> None: ...
    def read(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> Iterable[bytes] | None: ...
    def delete(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> None: ...


class AccountingExtractionContract(Protocol):
    def extract(
        self, media_type: AccountingMediaType, content: bytes, *, verifying: bool
    ) -> Reading: ...
