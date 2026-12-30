"""The price lock outlives its block when publication runs in an outer transaction."""

from app.adapters.storage.postgres.postgres_unit_of_work_adapter import (
    PostgresUnitOfWorkAdapter,
)
from app.clients.postgres.postgres_connection_pool_client import (
    PostgresConnectionPoolClient,
)
from app.clients.postgres.postgres_connection_pools import PostgresConnectionPools
from app.registries.locks.business_lock_registry import (
    BOOKING_LOCK_PURPOSE,
    OFFER_PRICE_LOCK_PURPOSE,
    BusinessLockRegistry,
)
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.utilities.storage.storage_scope_context import StorageScopeContext
from tests.storage.postgres_roles import advisory_locks_on


def test_offer_lock_survives_outer_commit_without_holding_booking_lock(
    connection_pool: PostgresConnectionPoolClient,
    connection_pools: PostgresConnectionPools,
    storage_scope: StorageScopeContext,
) -> None:
    business_id = BusinessId()
    lock = BusinessLockRegistry(
        advisory_locks_on(connection_pools, storage_scope),
        purpose=OFFER_PRICE_LOCK_PURPOSE,
    )
    unit = PostgresUnitOfWorkAdapter(connection_pools, storage_scope)
    with connection_pool.connection() as observer:

        def is_free(purpose: str) -> bool:
            with observer.transaction():
                row = observer.execute(
                    "select pg_try_advisory_xact_lock(hashtextextended(%s, 0))",
                    (f"{purpose}|{business_id}",),
                ).fetchone()
            assert row is not None
            return bool(row[0])

        with storage_scope.scoped_to_business(business_id), unit.unit_of_work():
            with lock.lock_for(business_id):
                assert not is_free(OFFER_PRICE_LOCK_PURPOSE)
            assert not is_free(OFFER_PRICE_LOCK_PURPOSE)
            assert is_free(BOOKING_LOCK_PURPOSE)
        assert is_free(OFFER_PRICE_LOCK_PURPOSE)
