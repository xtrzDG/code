from functools import cached_property

from app.containers.accounting.operation import Operation
from app.containers.role_chain_factories import (
    business_scoped_operator,
    platform_wide_operator,
)
from app.contracts.jobs import PeriodicJobOperator
from app.contracts.operator_contract import OperatorContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.storage import StorageScopeContract
from app.schemas.dto.accounting import (
    AccountingAvailability,
    AccountingDocumentView,
    AccountingExportRequest,
    AccountingItemRequest,
    AccountingListRequest,
    AccountingMonthRequest,
    AccountingMonthView,
    AccountingPage,
    AccountingRequest,
    AccountingReviewRequest,
    AccountingUploadRequest,
)
from app.schemas.dto.accounting_download import DocumentDownload
from app.use_cases.accounting.accounting_availability_use_case import (
    AccountingAvailabilityUseCase,
)
from app.use_cases.accounting.accounting_exports import AccountingExports
from app.use_cases.accounting.delete_accounting_document_use_case import (
    DeleteAccountingDocumentUseCase,
)
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.accounting.document_reminders import DocumentReminders
from app.use_cases.accounting.list_accounting_documents_use_case import (
    ListAccountingDocumentsUseCase,
)
from app.use_cases.accounting.maintain_accounting_documents_use_case import (
    MaintainAccountingDocumentsUseCase,
)
from app.use_cases.accounting.monthly_books import MonthlyBooks
from app.use_cases.accounting.monthly_spend_use_case import MonthlySpendUseCase
from app.use_cases.accounting.review_accounting_document_use_case import (
    ReviewAccountingDocumentUseCase,
)
from app.use_cases.accounting.upload_accounting_document_use_case import (
    UploadAccountingDocumentUseCase,
)


class AccountingRoot:
    def __init__(
        self,
        access: DocumentAccess,
        storage_scope: StorageScopeContract,
        businesses: BusinessRepoContract,
        reminders: DocumentReminders,
    ) -> None:
        books = MonthlyBooks(access)
        self.read_book = business_scoped_operator(Operation(books.get), storage_scope)
        self.change_book = business_scoped_operator(
            Operation(books.change), storage_scope
        )
        self.export_book = business_scoped_operator(
            Operation(books.export), storage_scope
        )
        self.access = access
        self._scope = storage_scope
        self._businesses = businesses
        self._reminders = reminders

    @cached_property
    def availability(
        self,
    ) -> OperatorContract[AccountingRequest, AccountingAvailability]:
        return business_scoped_operator(
            AccountingAvailabilityUseCase(self.access), self._scope
        )

    @cached_property
    def upload(
        self,
    ) -> OperatorContract[AccountingUploadRequest, AccountingDocumentView]:
        return business_scoped_operator(
            UploadAccountingDocumentUseCase(self.access), self._scope
        )

    @cached_property
    def review(
        self,
    ) -> OperatorContract[AccountingReviewRequest, AccountingDocumentView]:
        return business_scoped_operator(
            ReviewAccountingDocumentUseCase(self.access), self._scope
        )

    @cached_property
    def delete(self) -> OperatorContract[AccountingItemRequest, None]:
        return business_scoped_operator(
            DeleteAccountingDocumentUseCase(self.access), self._scope
        )

    @cached_property
    def documents(self) -> OperatorContract[AccountingListRequest, AccountingPage]:
        return business_scoped_operator(
            ListAccountingDocumentsUseCase(self.access), self._scope
        )

    @cached_property
    def month(self) -> OperatorContract[AccountingMonthRequest, AccountingMonthView]:
        return business_scoped_operator(MonthlySpendUseCase(self.access), self._scope)

    @cached_property
    def original(self) -> OperatorContract[AccountingItemRequest, DocumentDownload]:
        return business_scoped_operator(
            Operation(AccountingExports(self.access).original), self._scope
        )

    @cached_property
    def csv(self) -> OperatorContract[AccountingExportRequest, DocumentDownload]:
        return business_scoped_operator(
            Operation(AccountingExports(self.access).csv), self._scope
        )

    @cached_property
    def zip(self) -> OperatorContract[AccountingExportRequest, DocumentDownload]:
        return business_scoped_operator(
            Operation(AccountingExports(self.access).zip), self._scope
        )

    @cached_property
    def maintenance(self) -> PeriodicJobOperator:
        return platform_wide_operator(
            MaintainAccountingDocumentsUseCase(
                self.access, self._businesses, self._reminders
            ),
            self._scope,
        )
