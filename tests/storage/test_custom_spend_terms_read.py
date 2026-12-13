"""One tenant-scoped round trip for a custom plan's spend guard."""

from typed_time_provider import Microseconds

from app.containers.app import AppContainer
from app.schemas.domain.business_limits import BusinessLimitsDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.spend.constrained_integers import DailySpendLimitMicroUsd
from app.utilities.spend.spend_keys import business_limits_id_of
from tests.e2e.harness import start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.workshop_container import replace_provider
from tests.spend_guard.test_custom_spend_limits import large_subscription
from tests.storage.postgres_roles import RoleDatabase
from tests.storage.statement_trace import traced_pools, traced_together


def test_current_terms_and_overrides_cost_one_round_trip_and_are_tenant_bound(
    role_urls: RoleDatabase,
) -> None:
    pools = traced_pools(role_urls.tenant_url, role_urls.platform_url, max_size=2)

    def prepare(container: AppContainer) -> None:
        replace_provider(container.clients.postgres_pools, pools)

    try:
        workshop = start_workshop(
            {**E2E_ENVIRONMENT, **role_urls.environment()}, prepare=prepare
        )
        container = workshop.container
        scope = container.utilities.storage_scope()
        reads = container.repositories.spend_terms_reads()
        assert reads is not None
        business, other = BusinessId(), BusinessId()
        package = large_subscription(business)
        override = BusinessLimitsDocument(
            id=business_limits_id_of(business),
            business_id=business,
            daily_soft_limit_micro_usd=DailySpendLimitMicroUsd(800),
        )
        with scope.scoped_to_business(business):
            container.repositories.subscription_repo().save(package)
            container.repositories.business_limits_repo().save(override)
            with traced_together(pools) as count:
                stored, current = reads.read_terms(business)
            assert count.round_trips == 1
            assert current == package and stored == override
            # A later standard choice must not revive the old paid volume.
            fixed = large_subscription(business)
            fixed.created_at = Microseconds(int(package.created_at) + 1)
            fixed.custom_volume = None
            container.repositories.subscription_repo().save(fixed)
            assert reads.read_terms(business) == (override, None)
        with scope.scoped_to_business(other):
            foreign, hidden = reads.read_terms(business)
            assert hidden is None and foreign.daily_soft_limit_micro_usd is None
    finally:
        pools.close()
