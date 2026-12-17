from base_pydantic_schemas import ImmutableDTO

from app.schemas.constants.payments import PaymentProvider, PaymentProviderMode
from app.schemas.typings.billing.booleans import IsLiveMode


class PaymentLiveModes(ImmutableDTO):
    """
    Whether each payment provider runs in its live mode (real money) with
    the platform's configured credentials: True live, False test, None not
    configured. A notification verified with a provider's endpoint secret
    is of that same mode, so it is the mode of the payments it reports.
    """

    stripe: IsLiveMode | None = None
    flitt: IsLiveMode | None = None

    def of(self, provider: PaymentProvider) -> IsLiveMode | None:
        return self.stripe if provider is PaymentProvider.STRIPE else self.flitt

    def stripe_mode(self) -> PaymentProviderMode:
        """Stripe's mode now: live, test, or not configured."""

        if self.stripe is None:
            return PaymentProviderMode.NOT_CONFIGURED

        return PaymentProviderMode.LIVE if self.stripe else PaymentProviderMode.TEST
