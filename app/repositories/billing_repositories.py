from typed_time_provider import Microseconds

from app.contracts.repositories.billing_repositories import (
    InvoiceRepoContract,
    SubscriptionRepoContract,
    UsageEventRepoContract,
)
from app.repositories.business_scoped_repository import BusinessScopedRepository
from app.repositories.document_queries import time_range
from app.schemas.domain.billing import (
    InvoiceDocument,
    SubscriptionDocument,
    UsageEventDocument,
)
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.billing.prefixed_id import InvoiceId, SubscriptionId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.schemas.typings.storage.constrained_strings import DocumentFieldPath

OCCURRED_AT_FIELD: DocumentFieldPath = DocumentFieldPath("occurred_at")
PAID_AT_FIELD: DocumentFieldPath = DocumentFieldPath("paid_at")


class SubscriptionRepository(
    BusinessScopedRepository[SubscriptionDocument],
    SubscriptionRepoContract,
):
    def save(self, subscription: SubscriptionDocument) -> None:
        document_id = str(subscription.id)
        if self._collection.insert_if_absent(document_id, subscription):
            return

        def keep_history(stored: SubscriptionDocument) -> SubscriptionDocument:
            # A stale checkout, renewal or parallel change must not erase an
            # entitlement which has already covered calls. Retry with the current row.
            history = stored.voice_package_history
            if subscription.voice_package_history[: len(history)] != history:
                raise ConflictError(
                    "The subscription plan changed. Retry this operation."
                )
            return subscription

        if (
            self._modify_in_business(
                subscription.business_id, document_id, keep_history
            )
            is None
        ):
            raise ConflictError("The subscription changed. Retry this operation.")

    def get(
        self,
        business_id: BusinessId,
        subscription_id: SubscriptionId,
    ) -> SubscriptionDocument | None:
        return self._load(business_id, str(subscription_id))

    def list_by_business(
        self,
        business_id: BusinessId,
    ) -> list[SubscriptionDocument]:
        return sorted(
            self._list_in_business(business_id),
            key=lambda subscription: subscription.period_start,
        )


class InvoiceRepository(
    BusinessScopedRepository[InvoiceDocument],
    InvoiceRepoContract,
):
    def save(self, invoice: InvoiceDocument) -> None:
        self._store(str(invoice.id), invoice)

    def get(
        self,
        business_id: BusinessId,
        invoice_id: InvoiceId,
    ) -> InvoiceDocument | None:
        return self._load(business_id, str(invoice_id))

    def list_by_business(self, business_id: BusinessId) -> list[InvoiceDocument]:
        return sorted(
            self._list_in_business(business_id),
            key=lambda invoice: invoice.period_start,
            reverse=True,
        )

    def list_paid_between(
        self,
        paid_from: Microseconds,
        paid_before: Microseconds,
        limit: DocumentQueryLimit,
    ) -> list[InvoiceDocument]:
        return self._collection.list_by_range(
            time_range(PAID_AT_FIELD, starting_at=paid_from, ending_before=paid_before),
            is_descending=True,
            limit=limit,
        )


class UsageEventRepository(
    BusinessScopedRepository[UsageEventDocument],
    UsageEventRepoContract,
):
    def append(self, event: UsageEventDocument) -> None:
        self._store(str(event.id), event)

    def list_by_business_between(
        self,
        business_id: BusinessId,
        occurred_from: Microseconds,
        occurred_to: Microseconds,
    ) -> list[UsageEventDocument]:
        return self._list_in_range(
            business_id,
            time_range(
                OCCURRED_AT_FIELD,
                starting_at=occurred_from,
                ending_before=occurred_to,
            ),
        )
