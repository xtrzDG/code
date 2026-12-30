"""The spend terms reader over the configured storage and shared repositories."""

from dataclasses import dataclass

from app.adapters.storage.postgres.postgres_spend_terms_read_adapter import (
    PostgresSpendTermsReadAdapter,
)
from app.clients.postgres.postgres_connection_pools import PostgresConnectionPools
from app.contracts.repositories.billing_repositories import SubscriptionRepoContract
from app.contracts.repositories.spend_guard_repositories import (
    BusinessLimitsRepoContract,
)
from app.contracts.spend_terms_reads import SpendTermsReadAdapterContract
from app.contracts.storage import StorageScopeContract
from app.use_cases.spend_guard.business_spend_terms import RepositorySpendTermsReader


@dataclass(frozen=True)
class SpendTermsReaderFactory:
    connection_pools: PostgresConnectionPools | None
    storage_scope: StorageScopeContract

    def build(
        self,
        limits: BusinessLimitsRepoContract,
        subscriptions: SubscriptionRepoContract,
    ) -> SpendTermsReadAdapterContract:
        if self.connection_pools is None:
            return RepositorySpendTermsReader(limits, subscriptions, self.storage_scope)
        return PostgresSpendTermsReadAdapter(self.connection_pools, self.storage_scope)
