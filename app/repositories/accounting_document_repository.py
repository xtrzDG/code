from typed_time_provider import Microseconds

from app.contracts.accounting import AccountingRepoContract
from app.contracts.document_store import DocumentCollectionAdapterContract
from app.repositories.business_scoped_repository import BusinessScopedRepository
from app.repositories.document_queries import CREATED_AT_FIELD, field_equals, time_range
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.accounting_settings import AccountingSettingsDocument
from app.schemas.dto.paging import KeysetSlice
from app.schemas.dto.storage_aggregates import DocumentAggregation, DocumentGroupCount
from app.schemas.dto.storage_queries import DocumentFilter
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_strings import DocumentFieldPath


class AccountingDocumentRepository(
    BusinessScopedRepository[AccountingDocument], AccountingRepoContract
):
    def __init__(
        self,
        collection: DocumentCollectionAdapterContract[AccountingDocument],
        settings_collection: DocumentCollectionAdapterContract[
            AccountingSettingsDocument
        ],
    ) -> None:
        super().__init__(collection)
        self._settings = settings_collection

    def state_groups(
        self,
        tenant: BusinessId,
        since: Microseconds | None,
        before: Microseconds | None = None,
    ) -> list[DocumentGroupCount]:
        ranges = (
            (time_range(CREATED_AT_FIELD, starting_at=since, ending_before=before),)
            if since is not None or before is not None
            else ()
        )
        return self._aggregate_in_business(
            tenant,
            DocumentAggregation(
                where=DocumentFilter(ranges=ranges),
                group_by=(DocumentFieldPath("state"),),
            ),
        )

    def precision_groups(self) -> list[DocumentGroupCount]:
        return self._collection.count_by(
            DocumentAggregation(
                group_by=(DocumentFieldPath("auto_kind"),),
                totals_of=(
                    DocumentFieldPath("correct_fields"),
                    DocumentFieldPath("audited_fields"),
                ),
            )
        )

    def settings(self, tenant: BusinessId) -> AccountingSettingsDocument | None:
        return self._settings.get(str(tenant))

    def save_settings(self, settings: AccountingSettingsDocument) -> None:
        self._settings.upsert(str(settings.business_id), settings)

    def queue(
        self, tenant: BusinessId, window: KeysetSlice
    ) -> list[AccountingDocument]:
        return self._page_in_business(
            tenant, (DocumentFieldPath("priority"),), window, is_descending=False
        )

    def related(
        self, tenant: BusinessId, field: str, value: str, window: KeysetSlice
    ) -> list[AccountingDocument]:
        return self._page_in_business(
            tenant,
            (),
            window,
            DocumentFilter(matches=(field_equals(DocumentFieldPath(field), value),)),
        )

    def save(self, document: AccountingDocument) -> None:
        self._store(str(document.id), document)

    def get(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> AccountingDocument | None:
        return self._load(business_id, str(document_id))

    def delete(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> None:
        self._remove(business_id, str(document_id))

    def spend(
        self, business_id: BusinessId, month: AccountingMonth
    ) -> list[DocumentGroupCount]:
        return self._aggregate_in_business(
            business_id,
            DocumentAggregation(
                where=DocumentFilter(
                    matches=(field_equals(DocumentFieldPath("month"), month),)
                ),
                group_by=(
                    DocumentFieldPath("spend_currency"),
                    DocumentFieldPath("spend_category"),
                ),
                totals_of=(DocumentFieldPath("spend_amount"),),
            ),
        )

    def page(
        self,
        business_id: BusinessId,
        window: KeysetSlice,
        month: AccountingMonth | None = None,
    ) -> list[AccountingDocument]:
        where = (
            DocumentFilter(matches=(field_equals(DocumentFieldPath("month"), month),))
            if month
            else None
        )
        return self._page_in_business(business_id, (), window, where)
