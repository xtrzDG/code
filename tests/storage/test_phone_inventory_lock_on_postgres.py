"""The E.164 lock outlives the manual binding until its outer transaction commits."""

from contextlib import ExitStack

from app.adapters.storage.postgres.postgres_unit_of_work_adapter import (
    PostgresUnitOfWorkAdapter,
)
from app.clients.postgres.postgres_connection_pool_client import (
    PostgresConnectionPoolClient,
)
from app.clients.postgres.postgres_connection_pools import PostgresConnectionPools
from app.registries.locks.phone_line_lock_registry import (
    PhoneLineLockRegistry,
    phone_inventory_lock_key,
)
from app.repositories.business_repositories import ChannelRepository
from app.schemas.constants.channels import ChannelKind, ChannelStatus
from app.schemas.domain.channels import ChannelDocument
from app.schemas.dto.channels.channel_settings import ConnectChannelRequest
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.channels.connection.phone_connection import connect_phone
from app.utilities.localization.phone_number_parser import PhoneNumberParser
from app.utilities.storage.storage_scope_context import StorageScopeContext
from tests.phone_numbers.phone_world import AUSTIN_NUMBER
from tests.storage.builders import build_business
from tests.storage.conftest import PostgresCollectionFactory
from tests.storage.postgres_roles import advisory_locks_on
from tests.storage.rls_contacts import GEORGIA
from tests.storage.storage_testing import build_fixed_wall_clock


def test_manual_phone_claim_survives_the_session_guard_until_outer_commit(
    connection_pool: PostgresConnectionPoolClient,
    connection_pools: PostgresConnectionPools,
    storage_scope: StorageScopeContext,
    postgres_collections: PostgresCollectionFactory,
) -> None:
    lock = PhoneLineLockRegistry(advisory_locks_on(connection_pools, storage_scope))
    business = build_business(GEORGIA, UserId())
    channels = ChannelRepository(postgres_collections(ChannelDocument, "channels"))
    unit = PostgresUnitOfWorkAdapter(connection_pools, storage_scope)
    stamp = build_fixed_wall_clock().now_unix()
    key = str(phone_inventory_lock_key(AUSTIN_NUMBER))

    def independently_available() -> bool:
        with connection_pool.connection() as independent:
            row = independent.execute(
                "select pg_try_advisory_xact_lock(hashtextextended(%s, 0))", (key,)
            ).fetchone()
        assert row is not None
        return bool(row[0])

    with storage_scope.scoped_to_business(business.id), unit.unit_of_work():
        with ExitStack() as guard:
            line = connect_phone(
                PhoneNumberParser(),
                lambda _kind, _external_id: None,
                business,
                ConnectChannelRequest.model_validate(
                    {"phone_number": str(AUSTIN_NUMBER)}
                ),
                guard,
                lock,
            )
            channels.save(
                ChannelDocument(
                    business_id=business.id,
                    kind=ChannelKind.PHONE,
                    status=ChannelStatus.CONNECTED,
                    external_id=line.external_id,
                    created_at=stamp,
                    updated_at=stamp,
                )
            )
        assert not independently_available()
    assert independently_available()
