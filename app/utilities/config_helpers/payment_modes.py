"""Whether the configured payment credentials are live or test ones."""

from app.schemas.configurations.app_settings import AppSettings
from app.schemas.dto.payment_modes import PaymentLiveModes
from app.schemas.typings.billing.booleans import IsLiveMode
from app.utilities.config_helpers.production.secret_requirements import (
    FLITT_TEST_MERCHANT_ID,
)

STRIPE_LIVE_KEY_PREFIXES: tuple[str, ...] = ("sk_live_", "rk_live_")
STRIPE_TEST_KEY_PREFIXES: tuple[str, ...] = ("sk_test_", "rk_test_")


def payment_live_modes(settings: AppSettings) -> PaymentLiveModes:
    """
    Stripe is live with a live secret or restricted key and in test mode
    with a test one; Flitt is in test mode with its published test merchant
    and live with any other. A provider without credentials is None.
    """

    return PaymentLiveModes(
        stripe=stripe_live_mode(str(settings.payments.stripe_secret_key or "")),
        flitt=flitt_live_mode(str(settings.flitt_merchant_id or "")),
    )


def stripe_live_mode(secret_key: str) -> IsLiveMode | None:
    key: str = secret_key.strip()
    if key.startswith(STRIPE_LIVE_KEY_PREFIXES):
        return True

    if key.startswith(STRIPE_TEST_KEY_PREFIXES):
        return False

    return None


def flitt_live_mode(merchant_id: str) -> IsLiveMode | None:
    merchant: str = merchant_id.strip()
    if not merchant:
        return None

    return merchant != FLITT_TEST_MERCHANT_ID
