"""A private voice preview for the owner who verified the destination by OTP."""

from base_pydantic_schemas import ImmutableDTO

from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId
from app.schemas.typings.knowledge.strings import KnowledgeTitle
from app.schemas.typings.localization.constrained_strings import (
    E164PhoneNumber,
    LanguageTag,
)
from app.schemas.typings.localization.strings import FormattedMoneyText
from app.schemas.typings.users.prefixed_id import UserId
from app.schemas.typings.voice.booleans import (
    IsPreviewCallAvailable,
    IsPreviewCallRequested,
)


class FirstAnswerCallInput(ImmutableDTO):
    """No user-supplied number, provider, agent, price or call instructions."""


class FirstAnswerCallCommand(ImmutableDTO):
    business_id: BusinessId
    user_id: UserId
    item_id: KnowledgeItemId
    is_requested: IsPreviewCallRequested = False


class FirstAnswerCallView(ImmutableDTO):
    is_available: IsPreviewCallAvailable
    is_requested: IsPreviewCallRequested = False


class OwnerVoicePreview(ImmutableDTO):
    """All four values come from the verified account or the business's item."""

    destination: E164PhoneNumber
    service: KnowledgeTitle
    price: FormattedMoneyText
    language: LanguageTag
