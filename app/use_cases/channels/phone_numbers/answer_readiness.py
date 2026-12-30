"""What an owner can do next to let an existing line answer real calls."""

from app.schemas.constants.businesses import BusinessStatus, ServiceMode
from app.schemas.constants.channels import ChannelStatus
from app.schemas.constants.phone_numbers import PhoneAnswerAction, PhoneNumberStatus
from app.schemas.domain.assistants import AssistantVersionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.channels import ChannelDocument
from app.schemas.domain.phone_numbers import PhoneNumberDocument
from app.schemas.dto.billing import PlanDefinition
from app.schemas.typings.channels.strings import ChannelExternalId


def next_phone_action(
    business: BusinessDocument,
    version: AssistantVersionDocument | None,
    plan: PlanDefinition,
    channel: ChannelDocument | None,
    line: PhoneNumberDocument | None,
) -> PhoneAnswerAction | None:
    if line is None or line.status is not PhoneNumberStatus.ACTIVE:
        return None
    if (
        not plan.is_voice_included
        or business.status is BusinessStatus.PAUSED
        or business.service_mode is not ServiceMode.FULL
    ):
        return PhoneAnswerAction.BILLING
    if (
        channel is None
        or channel.status is not ChannelStatus.CONNECTED
        or channel.external_id != ChannelExternalId(str(line.phone_number))
    ):
        return PhoneAnswerAction.RECONNECT
    if (
        business.status is not BusinessStatus.LIVE
        or version is None
        or not version.is_voice_enabled
    ):
        return PhoneAnswerAction.PUBLISH
    if (
        version.voice_agent_id is None
        or line.attached_agent_id != version.voice_agent_id
        or line.voice_platform_number_id is None
    ):
        return PhoneAnswerAction.ENABLE
    return None
