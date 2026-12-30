"""
Upcasters of the stored subscriptions (`document_upgrades` registers them).

Version 5 names who runs a subscription's automatic charges
(`payment_provider`). Before it Flitt was the only provider, so a version
4 row with charges running (`provider_reference`) is Flitt's; one
without stays without.
"""

from app.schemas.constants.payments import PaymentProvider

# Stored JSON of one document, before validation (the storage boundary).
type StoredJsonObject = dict[str, object]

PROVIDER_REFERENCE_FIELD_NAME: str = "provider_reference"
PAYMENT_PROVIDER_FIELD_NAME: str = "payment_provider"

# The packages sold by version 5; an upcaster must not follow future price books.
V5_VOICE_MINUTES: dict[str, int] = {"chat": 0, "voice_and_chat": 400, "plus": 1000}


def upgrade_subscriptions_from_v4(document: StoredJsonObject) -> StoredJsonObject:
    """A row with automatic charges running gets Flitt as their provider."""

    if (
        document.get(PROVIDER_REFERENCE_FIELD_NAME) is None
        or document.get(PAYMENT_PROVIDER_FIELD_NAME) is not None
    ):
        return document

    upgraded: StoredJsonObject = dict(document)
    upgraded[PAYMENT_PROVIDER_FIELD_NAME] = PaymentProvider.FLITT.value
    return upgraded


def upgrade_subscriptions_from_v5(document: StoredJsonObject) -> StoredJsonObject:
    """Earlier writes replaced the plan in place. Only its last write is known."""
    plan = document.get("plan_key")
    if (
        document.get("voice_package_history")
        or document.get("updated_at") is None
        or not isinstance(plan, str)
        or plan not in V5_VOICE_MINUTES
    ):
        return document
    return {
        **document,
        "voice_package_history": [
            {
                "effective_at": document["updated_at"],
                "plan_key": document["plan_key"],
                "included_voice_minutes": V5_VOICE_MINUTES[plan],
            }
        ],
    }
