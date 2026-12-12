"""Platform receipts remain discoverable even if the requesting business closes."""

from app.contracts.document_store import DocumentCollectionAdapterContract
from app.contracts.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentRepoContract,
)
from app.schemas.domain.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentDocument,
)
from app.schemas.dto.storage_pages import DocumentPagePosition, DocumentPageQuery
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.schemas.typings.storage.strings import StoredDocumentKey
from app.schemas.typings.telephony.prefixed_id import PhoneNumberId


class PhoneNumberPurchaseIntentRepository(PhoneNumberPurchaseIntentRepoContract):
    def __init__(
        self,
        collection: DocumentCollectionAdapterContract[
            PhoneNumberPurchaseIntentDocument
        ],
    ) -> None:
        self._collection = collection

    def save(self, intent: PhoneNumberPurchaseIntentDocument) -> None:
        self._collection.upsert(str(intent.id), intent)

    def get(self, number_id: PhoneNumberId) -> PhoneNumberPurchaseIntentDocument | None:
        return self._collection.get(str(number_id))

    def discard(self, number_id: PhoneNumberId) -> None:
        self._collection.delete(str(number_id))

    def page(
        self, after: PhoneNumberId | None, limit: DocumentQueryLimit
    ) -> list[PhoneNumberPurchaseIntentDocument]:
        return self._collection.page_by(
            DocumentPageQuery(
                sort_fields=(),
                is_descending=False,
                after=None
                if after is None
                else DocumentPagePosition(
                    values=(), document_key=StoredDocumentKey(str(after))
                ),
                limit=limit,
            )
        )
