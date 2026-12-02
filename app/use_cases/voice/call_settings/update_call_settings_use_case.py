from typed_time_provider import Microseconds, WallClock

from app.contracts.localization_utilities import LocalizedTextResolverContract
from app.contracts.repositories.assistant_repositories import (
    AssistantVersionRepoContract,
)
from app.contracts.repositories.business_repositories import (
    BusinessProfileRepoContract,
    ChannelRepoContract,
)
from app.contracts.repositories.call_follow_up_repositories import (
    CallSettingsRepoContract,
)
from app.contracts.repositories.compliance_repositories import AuditLogRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.compliance import AuditAction
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.assistants import AssistantVersionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.call_settings import CallSettingsDocument
from app.schemas.domain.compliance import AuditLogEntryDocument
from app.schemas.dto.access import BusinessAccessRequest
from app.schemas.dto.calls.call_settings import (
    CallSettingsRequest,
    CallSettingsView,
    UpdateCallSettingsCommand,
)
from app.schemas.typings.compliance.strings import (
    AuditEntityName,
    AuditEntityReference,
)
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.voice.call_settings.call_settings_views import (
    CallSettingsSources,
    build_call_settings_view,
    stored_or_default,
)
from app.use_cases.voice.call_settings.text_back_sms_availability import (
    TextBackSmsAvailability,
)
from app.use_cases.voice.call_settings.text_back_template_check import (
    TextBackTemplateCheck,
)

CALL_SETTINGS_ENTITY: AuditEntityName = AuditEntityName("call_settings")


class UpdateCallSettingsUseCase(
    UseCaseContract[UpdateCallSettingsCommand, CallSettingsView]
):
    """
    The owner turns call summaries and text-backs on or off, names the
    approved WhatsApp template and allows the SMS fallback. A text-back
    can be on without a template or SMS: it then skips every caller with
    "no channel", which the list of text-backs shows. The SMS switch is
    stored as the owner sets it, also while SMS is unavailable (the view
    says why: `TextBackSmsAvailability`). The owner also turns the
    recording of calls on or off and turns transfers to staff on or off
    (`is_staff_transfer_confirmed`: off by default, and turning it on
    confirms that the staff taking transferred calls were told); the
    confirmation keeps who gave it and when, and a request that leaves
    either out changes neither. Audited.
    A newly named template in Meta's MARKETING category is refused
    (`TextBackTemplateCheck`): a text-back is a service message.

    The voice platform records the caller's voice only while recording is
    on (`VoiceAgentSpec.is_recording_enabled`), and the agent has the
    transfer tool only while transfers are on
    (`VoiceAgentSpec.is_staff_transfer_confirmed`), so switching either marks the
    live version's agent as built before the current revision:
    `resync_voice_agents` sets it up again on its next run (until then the
    audio of a call without recording is deleted after the call).
    """

    def __init__(
        self,
        authorize_business_access: UseCaseContract[
            BusinessAccessRequest, BusinessDocument
        ],
        call_settings_repo: CallSettingsRepoContract,
        channel_repo: ChannelRepoContract,
        business_profile_repo: BusinessProfileRepoContract,
        audit_log_repo: AuditLogRepoContract,
        text_resolver: LocalizedTextResolverContract,
        sms_availability: TextBackSmsAvailability,
        wall_clock: WallClock[Microseconds],
        assistant_version_repo: AssistantVersionRepoContract,
        template_check: TextBackTemplateCheck,
    ) -> None:
        self._template_check: TextBackTemplateCheck = template_check
        self._authorize_business_access: UseCaseContract[
            BusinessAccessRequest, BusinessDocument
        ] = authorize_business_access
        self._call_settings_repo: CallSettingsRepoContract = call_settings_repo
        self._audit_log_repo: AuditLogRepoContract = audit_log_repo
        self._sources: CallSettingsSources = CallSettingsSources(
            channel_repo=channel_repo,
            business_profile_repo=business_profile_repo,
            text_resolver=text_resolver,
            sms_availability=sms_availability,
        )
        self._wall_clock: WallClock[Microseconds] = wall_clock
        self._assistant_version_repo: AssistantVersionRepoContract = (
            assistant_version_repo
        )

    def run(self, input_data: UpdateCallSettingsCommand) -> CallSettingsView:
        business: BusinessDocument = self._authorize_business_access.run(
            BusinessAccessRequest(
                user_id=input_data.user_id,
                business_id=input_data.business_id,
                required_role=BusinessMemberRole.OWNER,
            )
        )
        now: Microseconds = self._wall_clock.now_unix()
        settings: CallSettingsDocument = stored_or_default(
            business, self._call_settings_repo.get_by_business(business.id)
        )
        request = input_data.request
        if (
            request.text_back_template_name is not None
            and request.text_back_template_name != settings.text_back_template_name
        ):
            self._template_check.refuse_marketing(
                business.id, request.text_back_template_name
            )

        was_recording: bool = settings.is_recording_enabled
        was_transferring: bool = settings.is_staff_transfer_confirmed
        settings.is_summary_enabled = request.is_summary_enabled
        settings.is_text_back_enabled = request.is_text_back_enabled
        settings.text_back_template_name = request.text_back_template_name
        settings.is_sms_fallback_enabled = request.is_sms_fallback_enabled
        apply_privacy_choices(settings, request, input_data.user_id, now)
        settings.updated_at = now
        self._call_settings_repo.save(settings)
        if (
            settings.is_recording_enabled != was_recording
            or settings.is_staff_transfer_confirmed != was_transferring
        ):
            self._rebuild_live_voice_agent(business, now)

        self._audit_log_repo.append(
            AuditLogEntryDocument(
                business_id=business.id,
                actor_id=input_data.user_id,
                action=AuditAction.UPDATE,
                entity=CALL_SETTINGS_ENTITY,
                entity_id=AuditEntityReference(str(settings.id)),
                created_at=now,
                updated_at=now,
            )
        )
        return build_call_settings_view(business, settings, self._sources)

    def _rebuild_live_voice_agent(
        self, business: BusinessDocument, now: Microseconds
    ) -> None:
        """The live version's agent, if any, is set up again by the re-sync."""

        if business.published_assistant_version_id is None:
            return

        def outdate(
            stored: AssistantVersionDocument,
        ) -> AssistantVersionDocument | None:
            if stored.voice_agent_id is None:
                return None

            stored.voice_agent_revision = None
            stored.updated_at = now
            return stored

        self._assistant_version_repo.modify(
            business.id, business.published_assistant_version_id, outdate
        )


def apply_privacy_choices(
    settings: CallSettingsDocument,
    request: CallSettingsRequest,
    user_id: UserId,
    now: Microseconds,
) -> None:
    """
    The recording switch and the staff notice of transfers, when the
    request names them: a new confirmation records who gave it and when,
    a withdrawn one forgets both.
    """

    if request.is_recording_enabled is not None:
        settings.is_recording_enabled = request.is_recording_enabled

    confirmed: bool | None = request.is_staff_transfer_confirmed
    if confirmed is None or confirmed == settings.is_staff_transfer_confirmed:
        return

    settings.is_staff_transfer_confirmed = confirmed
    settings.staff_transfer_confirmed_by = user_id if confirmed else None
    settings.staff_transfer_confirmed_at = now if confirmed else None
