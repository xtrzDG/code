"""Serialize changes to a subscription's active package and recurring price."""

from contextlib import AbstractContextManager
from typing import Protocol

from app.contracts.registry_contract import RegistryContract
from app.schemas.typings.businesses.prefixed_id import BusinessId


class PlanChangeLockRegistryContract(RegistryContract, Protocol):
    def lock_for(self, business_id: BusinessId) -> AbstractContextManager[object]:
        """Both the owner and the platform team hold this through the switch."""
        raise NotImplementedError
