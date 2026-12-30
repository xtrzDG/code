from contextlib import AbstractContextManager

from app.contracts.locks import AdvisoryLockAdapterContract
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_integers import LockWaitSeconds
from app.schemas.typings.storage.constrained_strings import AdvisoryLockKey


def accounting_workspace_lock(
    locks: AdvisoryLockAdapterContract, business_id: BusinessId
) -> AbstractContextManager[object]:
    """Serialize original writes, duplicate decisions and erasure for one tenant."""
    return locks.hold_with_session(
        AdvisoryLockKey(f"accounting|{business_id}"), LockWaitSeconds(30)
    )
