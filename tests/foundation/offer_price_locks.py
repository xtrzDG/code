"""Independent in-memory offer locks shared by a test's writers and publisher."""

from app.adapters.locks.in_memory_advisory_lock_adapter import (
    InMemoryAdvisoryLockAdapter,
)
from app.registries.locks.business_lock_registry import (
    OFFER_PRICE_LOCK_PURPOSE,
    BusinessLockRegistry,
)


def in_memory_offer_price_locks() -> BusinessLockRegistry:
    return BusinessLockRegistry(InMemoryAdvisoryLockAdapter(), OFFER_PRICE_LOCK_PURPOSE)
