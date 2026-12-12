from contextlib import AbstractContextManager

from app.contracts.locks import AdvisoryLockAdapterContract
from app.contracts.plan_changes import PlanChangeLockRegistryContract
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_integers import LockWaitSeconds
from app.schemas.typings.storage.constrained_strings import AdvisoryLockKey

PLAN_CHANGE_WAIT = LockWaitSeconds(10)


class PlanChangeLockRegistry(PlanChangeLockRegistryContract):
    """A plan switch may stop a recurring charge, so keep the lock across
    the provider call without keeping a database transaction open.
    """

    def __init__(self, advisory_locks: AdvisoryLockAdapterContract) -> None:
        self._advisory_locks = advisory_locks

    def lock_for(self, business_id: BusinessId) -> AbstractContextManager[object]:
        return self._advisory_locks.hold_with_session(
            AdvisoryLockKey(f"plan-change|{business_id}"), PLAN_CHANGE_WAIT
        )
