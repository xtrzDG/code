"""Stand-in while this server rents no numbers by itself."""

from app.contracts.phone_numbers import PhoneNumberProvisionerAdapterContract
from app.schemas.constants.phone_numbers import PhoneNumberType
from app.schemas.dto.phone_numbers.provisioning import (
    PhoneNumberPurchase,
    PhoneNumberRelease,
    PhoneNumberSearchQuery,
    PhoneNumberSearchResult,
    ProvisionedPhoneNumber,
    VoicePlatformImport,
)
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.assistants.strings import VoiceAgentId
from app.schemas.typings.billing.constrained_integers import CostMicroUsd
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.localization.constrained_strings import CountryCode
from app.schemas.typings.messaging.constrained_strings import TwilioAccountSid
from app.schemas.typings.platform.constrained_strings import EnvironmentVariableName
from app.schemas.typings.telephony.constrained_strings import VoiceFallbackUrl
from app.schemas.typings.telephony.strings import (
    ProviderPhoneNumberId,
    VoicePlatformPhoneNumberId,
)


class UnconfiguredPhoneNumberProvisionerAdapter(PhoneNumberProvisionerAdapterContract):
    """
    Used while PHONE_NUMBER_PROVIDER, or a key the provider needs, is not
    set. The cabinet then offers the platform team's help instead of a
    search (`list_missing_settings` names what is missing); anything that
    would reach a carrier fails with ExternalServiceError, so a number
    rented before the settings were removed waits to be given back. There
    is no call fallback to set up.
    """

    def __init__(self, missing_settings: list[EnvironmentVariableName]) -> None:
        self._missing_settings: list[EnvironmentVariableName] = list(missing_settings)

    def list_missing_settings(self) -> list[EnvironmentVariableName]:
        return list(self._missing_settings)

    def search_numbers(self, query: PhoneNumberSearchQuery) -> PhoneNumberSearchResult:
        del query
        raise self._not_configured()

    def quote_monthly_cost(
        self, country_code: CountryCode, number_type: PhoneNumberType
    ) -> CostMicroUsd | None:
        del country_code, number_type
        raise self._not_configured()

    def carrier_account(self) -> TwilioAccountSid:
        raise self._not_configured()

    def find_purchase(
        self, purchase: PhoneNumberPurchase
    ) -> ProviderPhoneNumberId | None:
        del purchase
        raise self._not_configured()

    def buy_number(self, purchase: PhoneNumberPurchase) -> ProvisionedPhoneNumber:
        del purchase
        raise self._not_configured()

    def import_number(self, request: VoicePlatformImport) -> VoicePlatformPhoneNumberId:
        del request
        raise self._not_configured()

    def assign_agent(
        self,
        voice_platform_number_id: VoicePlatformPhoneNumberId,
        agent_id: VoiceAgentId | None,
    ) -> None:
        del voice_platform_number_id, agent_id
        raise self._not_configured()

    def voice_fallback_url_of(self, business_id: BusinessId) -> VoiceFallbackUrl | None:
        del business_id
        return None

    def route_voice_fallback(
        self, provider_number_id: ProviderPhoneNumberId, url: VoiceFallbackUrl
    ) -> None:
        del provider_number_id, url
        raise self._not_configured()

    def release_number(self, release: PhoneNumberRelease) -> None:
        del release
        raise self._not_configured()

    def _not_configured(self) -> ExternalServiceError:
        return ExternalServiceError(
            "Phone numbers are not rented on this server: set "
            + ", ".join(str(name) for name in self._missing_settings)
            + "."
        )
