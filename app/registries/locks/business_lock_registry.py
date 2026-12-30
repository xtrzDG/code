from contextlib import AbstractContextManager

from app.contracts.locks import AdvisoryLockAdapterContract
from app.contracts.operations import BusinessLockRegistryContract
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_integers import LockWaitSeconds
from app.schemas.typings.storage.constrained_strings import AdvisoryLockKey

BOOKING_LOCK_PURPOSE: str = "bookings"
OFFER_PRICE_LOCK_PURPOSE: str = "offer-prices"
# Bound the time a booking or an offer edit can wait for another writer.
BUSINESS_WRITE_LOCK_WAIT: LockWaitSeconds = LockWaitSeconds(10)


class BusinessLockRegistry(BusinessLockRegistryContract):
    """
    A transaction-held lock per purpose and business across APIs and workers.
    Booking writes and offer publication use independent keys.

    The lock is transaction-held (`hold_with_transaction`): the booking
    written in the block is committed when the next holder starts its own
    re-check.
    """

    def __init__(
        self,
        advisory_locks: AdvisoryLockAdapterContract,
        purpose: str = BOOKING_LOCK_PURPOSE,
    ) -> None:
        self._purpose = purpose
        self._advisory_locks: AdvisoryLockAdapterContract = advisory_locks

    def lock_for(self, business_id: BusinessId) -> AbstractContextManager[object]:
        return self._advisory_locks.hold_with_transaction(
            AdvisoryLockKey(f"{self._purpose}|{business_id}"),
            BUSINESS_WRITE_LOCK_WAIT,
        )
