"""The real in-memory composition sees changes made through the application's repos."""

from typed_time_provider import Microseconds

from app.schemas.domain.business_limits import BusinessLimitsDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.spend.constrained_integers import DailySpendLimitMicroUsd
from app.utilities.spend.spend_keys import business_limits_id_of
from tests.e2e.harness import start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.spend_guard.test_custom_spend_limits import large_subscription


def test_memory_reader_sees_current_subscription_manual_limits_and_other_tenants() -> (
    None
):
    container = start_workshop(E2E_ENVIRONMENT).container
    reader = container.repositories.spend_terms_reads()
    business, other = BusinessId(), BusinessId()
    override = BusinessLimitsDocument(
        id=business_limits_id_of(business),
        business_id=business,
        daily_hard_limit_micro_usd=DailySpendLimitMicroUsd(7700),
    )
    package = large_subscription(business)
    scope = container.utilities.storage_scope()
    with scope.scoped_to_business(business):
        container.repositories.business_limits_repo().save(override)
        container.repositories.subscription_repo().save(package)
        assert reader.read_terms(business) == (override, package)
        fixed = large_subscription(business)
        fixed.created_at = Microseconds(int(package.created_at) + 1)
        fixed.custom_volume = None
        container.repositories.subscription_repo().save(fixed)
        assert reader.read_terms(business)[1] == fixed
    with scope.scoped_to_business(other):
        limits, absent = reader.read_terms(other)
        assert limits.business_id == other and limits.daily_hard_limit_micro_usd is None
        assert absent is None
        foreign, hidden = reader.read_terms(business)
        assert foreign.daily_hard_limit_micro_usd is None and hidden is None
