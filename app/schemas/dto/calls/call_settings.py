"""Settings → Calls: what happens after the calls, and the latest text-backs."""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.calls import (
    MissedCallReason,
    MissedCallSource,
    TextBackChannel,
    TextBackSkipReason,
    TextBackStatus,
)
from app.schemas.constants.messaging import SmsUnavailableReason
from app.schemas.dto.paging import PageRequest
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.calls.booleans import (
    IsCallRecordingEnabled,
    IsCallSummaryEnabled,
    IsSmsFallbackEnabled,
    IsStaffTransferConfirmed,
    IsTextBackEnabled,
)
from app.schemas.typings.calls.prefixed_id import MissedCallId
from app.schemas.typings.channels.booleans import IsChannelConnected
from app.schemas.typings.channels.constrained_strings import WhatsAppTemplateName
from app.schemas.typings.compliance.strings import ClientIpAddress
from app.schemas.typings.conversations.prefixed_id import ConversationId
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.deliveries.strings import DeliveryErrorText
from app.schemas.typings.localization.constrained_strings import (
    E164PhoneNumber,
    LanguageTag,
)
from app.schemas.typings.notifications.booleans import IsProviderReady
from app.schemas.typings.platform.constrained_strings import PageCursor
from app.schemas.typings.users.prefixed_id import UserId


class CallSettingsRequest(ImmutableDTO):
    """
    The owner's choices: summaries to staff after every call, a message
    to a caller who did not get through (on WhatsApp, in the approved
    template `text_back_template_name`, else by SMS when allowed), the
    recording of the calls (`is_recording_enabled`) and the transfers to
    staff in rare cases (`is_staff_transfer_confirmed`: off by default;
    turning them on confirms that the staff taking transferred calls were
    told the voice platform may process them); these two stay as they are
    when the request leaves them out (null).
    """

    is_summary_enabled: IsCallSummaryEnabled = True
    is_text_back_enabled: IsTextBackEnabled = False
    text_back_template_name: WhatsAppTemplateName | None = None
    is_sms_fallback_enabled: IsSmsFallbackEnabled = True
    is_recording_enabled: IsCallRecordingEnabled | None = None
    is_staff_transfer_confirmed: IsStaffTransferConfirmed | None = None


class CallSettingsQuery(ImmutableDTO):
    user_id: UserId
    business_id: BusinessId


class UpdateCallSettingsCommand(ImmutableDTO):
    user_id: UserId
    business_id: BusinessId
    request: CallSettingsRequest


class TextBackTemplatePreview(ImmutableDTO):
    """
    The text-back in one language: the body to register as the WhatsApp
    template (its one parameter {{1}} is the business name).

    `example` (how a caller reads it) is deprecated: the cabinet no longer
    shows it; it is still filled for clients of `/v1`.
    """

    language: LanguageTag
    template_body: MessageText
    example: MessageText = Field(deprecated=True)


class CallSettingsView(ImmutableDTO):
    """
    The settings with what they rely on: whether the business's WhatsApp
    number is connected, whether its text-backs can go by SMS
    (`is_sms_available`, and else why not: `sms_unavailable_reason`), and
    the text-back in each language of the business; whether calls are
    recorded, and the staff number transfers go to (None: no allowed staff
    number) with the owner's switch of transfers, which is also the
    confirmation of the staff notice (who turned it on, when).
    `handoff_phone_number` is the profile's own staff number for transfers
    (the cabinet edits it next to the switch; without it a manager's mobile
    is used). `is_sms_fallback_enabled` is the owner's stored choice, kept
    as it is while SMS is unavailable.

    `sms_unavailable_reason`: `business_registration_required` where
    carriers accept the business's texts only from a sender registered for
    it (the US), which the platform does not offer yet, whatever SMS the
    platform sends; else `no_sender` while the platform's SMS number waits
    for the phone carriers' approval, `not_configured` without an SMS
    provider.
    """

    is_summary_enabled: IsCallSummaryEnabled
    is_text_back_enabled: IsTextBackEnabled
    text_back_template_name: WhatsAppTemplateName | None = None
    is_sms_fallback_enabled: IsSmsFallbackEnabled
    is_whatsapp_connected: IsChannelConnected
    is_sms_available: IsProviderReady
    sms_unavailable_reason: SmsUnavailableReason | None = None
    template_previews: list[TextBackTemplatePreview] = Field(
        default_factory=list[TextBackTemplatePreview]
    )
    is_recording_enabled: IsCallRecordingEnabled = False
    is_staff_transfer_confirmed: IsStaffTransferConfirmed = False
    staff_transfer_confirmed_by: UserId | None = None
    staff_transfer_confirmed_at: Microseconds | None = None
    transfer_phone_number: E164PhoneNumber | None = None
    handoff_phone_number: E164PhoneNumber | None = None


class TextBackPageQuery(ImmutableDTO):
    """The business's missed calls, newest first (owners, audited as a view)."""

    user_id: UserId
    business_id: BusinessId
    page: PageRequest = PageRequest()
    client_ip_address: ClientIpAddress | None = None


class TextBackView(ImmutableDTO):
    """One caller who did not get through, and what became of their message."""

    id: MissedCallId
    reason: MissedCallReason
    source: MissedCallSource
    caller_phone_number: E164PhoneNumber | None = None
    called_at: Microseconds
    language: LanguageTag
    status: TextBackStatus
    skip_reason: TextBackSkipReason | None = None
    channel: TextBackChannel | None = None
    conversation_id: ConversationId | None = None
    sent_at: Microseconds | None = None
    last_error: DeliveryErrorText | None = None


class TextBackPage(ImmutableDTO):
    items: list[TextBackView]
    next_cursor: PageCursor | None = None
