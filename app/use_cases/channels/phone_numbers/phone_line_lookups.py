"""
What the phone line use cases look up: the business's answering voice
agent, its phone channel, and the owner's price of a kind of number.
"""

from app.contracts.catalog_registries import ExchangeRateRegistryContract
from app.contracts.repositories.assistant_repositories import (
    AssistantVersionRepoContract,
)
from app.schemas.configurations.phone_number_settings import PhoneNumberSettings
from app.schemas.constants.assistants import AssistantVersionStatus
from app.schemas.domain.assistants import AssistantVersionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.billing import Money
from app.schemas.dto.catalog.plan_quotes import ExchangeRateQuote
from app.schemas.typings.assistants.strings import VoiceAgentId
from app.schemas.typings.billing.constrained_integers import CostMicroUsd
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.utilities.telephony.rental_prices import CARRIER_CURRENCY, price_rental


def published_voice_version(
    versions: AssistantVersionRepoContract, business: BusinessDocument
) -> AssistantVersionDocument | None:
    """The business selects the version used by incoming calls and phone routing."""
    if business.published_assistant_version_id is None:
        return None
    version = versions.get(business.id, business.published_assistant_version_id)
    if (
        version is None
        or version.status is not AssistantVersionStatus.PUBLISHED
        or not version.is_voice_enabled
    ):
        return None
    return version


def find_answering_agent(
    versions: AssistantVersionRepoContract, business: BusinessDocument
) -> VoiceAgentId | None:
    version = published_voice_version(versions, business)
    return version.voice_agent_id if version else None


def quote_owner_price(
    monthly_cost: CostMicroUsd,
    settings: PhoneNumberSettings,
    currency_code: CurrencyCode,
    exchange_rate_registry: ExchangeRateRegistryContract,
) -> Money:
    """
    The carrier's monthly price with the platform's markup in the business's
    currency (the official rate of the day), rounded up to a whole unit; in
    dollars when no bank publishes a rate for that currency.
    """

    rate: ExchangeRateQuote | None = (
        None
        if currency_code == CARRIER_CURRENCY
        else exchange_rate_registry.find_rate(CARRIER_CURRENCY, currency_code)
    )
    return price_rental(
        monthly_cost,
        settings.price_markup_percent,
        currency_code,
        None if rate is None else rate.rate_value,
    )
