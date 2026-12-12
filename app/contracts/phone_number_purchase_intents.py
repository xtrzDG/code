"""The durable receipts of purchases in the platform's carrier account."""

from typing import Protocol

from app.contracts.repo_contract import RepoContract
from app.schemas.domain.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentDocument,
)
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.schemas.typings.telephony.prefixed_id import PhoneNumberId


class PhoneNumberPurchaseIntentRepoContract(RepoContract, Protocol):
    def save(self, intent: PhoneNumberPurchaseIntentDocument) -> None:
        raise NotImplementedError

    def get(self, number_id: PhoneNumberId) -> PhoneNumberPurchaseIntentDocument | None:
        raise NotImplementedError

    def discard(self, number_id: PhoneNumberId) -> None:
        raise NotImplementedError

    def page(
        self, after: PhoneNumberId | None, limit: DocumentQueryLimit
    ) -> list[PhoneNumberPurchaseIntentDocument]:
        raise NotImplementedError
