"""Current paid terms for the spend guard. Trials retain their original limits."""

from typed_time_provider import Microseconds

from app.contracts.repositories.billing_repositories import SubscriptionRepoContract
from app.contracts.repositories.spend_guard_repositories import (
    BusinessLimitsRepoContract,
)
from app.contracts.spend_terms_reads import SpendTermsReadAdapterContract
from app.contracts.storage import StorageScopeContract
from app.schemas.constants.billing import BillingPeriod, PlanKey, SubscriptionStatus
from app.schemas.domain.billing import SubscriptionDocument
from app.schemas.domain.business_limits import BusinessLimitsDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.billing import Money
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.shared.billing_records import find_current_subscription
from app.use_cases.shared.custom_volume import planned_volume_cost
from app.utilities.spend.spend_keys import business_limits_id_of


class RepositorySpendTermsReader(SpendTermsReadAdapterContract):
    """Read the live in-memory repositories shared with billing and admin actions."""

    def __init__(
        self,
        limits: BusinessLimitsRepoContract,
        subscriptions: SubscriptionRepoContract,
        storage_scope: StorageScopeContract,
    ) -> None:
        self._scope = storage_scope
        self._limits = limits
        self._subscriptions = subscriptions

    def read_terms(
        self, business_id: BusinessId
    ) -> tuple[BusinessLimitsDocument, SubscriptionDocument | None]:
        tenant = self._scope.current().business_id
        if tenant is not None and tenant != business_id:
            return BusinessLimitsDocument(
                id=business_limits_id_of(business_id), business_id=business_id
            ), None
        return self._limits.get_or_default(business_id), find_current_subscription(
            self._subscriptions, business_id
        )


def read_business_spend_terms(
    business: BusinessDocument,
    now: Microseconds,
    limits: BusinessLimitsRepoContract,
    reads: SpendTermsReadAdapterContract,
) -> tuple[BusinessLimitsDocument, Money | None]:
    if business.plan_key is not PlanKey.VOICE_AND_CHAT:
        return limits.get_or_default(business.id), None
    configured, subscription = reads.read_terms(business.id)
    if (
        subscription is None
        or subscription.custom_volume is None
        or subscription.plan_key is not business.plan_key
        or subscription.billing_period is not BillingPeriod.MONTHLY
        or not _covers_paid_service(subscription, now)
    ):
        return configured, None
    return configured, planned_volume_cost(
        subscription.custom_volume, subscription.currency_code
    )


def _covers_paid_service(subscription: SubscriptionDocument, now: Microseconds) -> bool:
    """Unpaid choices, trials and a seasonal pause cannot increase the guard."""
    if now < subscription.period_start:
        return False
    if subscription.status in {SubscriptionStatus.ACTIVE, SubscriptionStatus.CANCELLED}:
        return now < subscription.period_end
    return (
        subscription.status is SubscriptionStatus.PAST_DUE
        and subscription.grace_until is not None
        and now < subscription.grace_until
    )
