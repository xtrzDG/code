"""Tenant-scoped terms used for the spend guard's variable-volume plan."""

from typing import Protocol

from app.contracts.adapter_contract import AdapterContract
from app.schemas.domain.billing import SubscriptionDocument
from app.schemas.domain.business_limits import BusinessLimitsDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId


class SpendTermsReadAdapterContract(AdapterContract, Protocol):
    def read_terms(
        self, business_id: BusinessId
    ) -> tuple[BusinessLimitsDocument, SubscriptionDocument | None]:
        """Configured ceilings and the latest subscription, in one round trip."""
        raise NotImplementedError
