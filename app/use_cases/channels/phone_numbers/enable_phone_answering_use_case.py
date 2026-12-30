"""Enable the already rented line using the current published voice instructions."""

from typed_time_provider import Microseconds, WallClock

from app.contracts.phone_numbers import (
    PhoneLineLockRegistryContract,
    PhoneNumberProvisionerAdapterContract,
    PhoneNumberRepoContract,
)
from app.contracts.registries import PlanRegistryContract
from app.contracts.repositories.assistant_repositories import (
    AssistantVersionRepoContract,
)
from app.contracts.repositories.business_closure_repositories import (
    BusinessClosureRepoContract,
)
from app.contracts.repositories.business_repositories import (
    BusinessRepoContract,
    ChannelRepoContract,
)
from app.contracts.use_case_contract import UseCaseContract
from app.contracts.voice_platform import VoiceAgentLockRegistryContract
from app.schemas.constants.channels import ChannelKind
from app.schemas.constants.phone_numbers import PhoneAnswerAction, PhoneNumberStatus
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.assistants import AssistantVersionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.access import BusinessAccessRequest
from app.schemas.dto.phone_numbers.phone_line import PhoneLineQuery, PhoneLineView
from app.schemas.exceptions.application_errors import (
    ConflictError,
    ExternalServiceError,
)
from app.schemas.typings.assistants.strings import VoiceAgentId
from app.schemas.typings.storage.constrained_integers import LockWaitSeconds
from app.use_cases.channels.phone_numbers.answer_readiness import next_phone_action
from app.use_cases.channels.phone_numbers.phone_line_lookups import (
    published_voice_version,
)
from app.use_cases.channels.phone_numbers.rental_checks import label_of
from app.use_cases.channels.phone_numbers.voice_attachment import (
    attach_to_agent,
    route_to_fallback,
)
from app.use_cases.shared.business_access import require_business
from app.use_cases.shared.closure_guard import refuse_while_closing
from app.use_cases.shared.voice_agent_setup import VoiceAgentSetup
from app.utilities.assembly.voice_agents import (
    VOICE_AGENT_REVISION,
    find_existing_voice_agent_id,
)
from app.utilities.channels.delivery_targets import find_business_channel


class EnablePhoneAnsweringUseCase(UseCaseContract[PhoneLineQuery, PhoneLineView]):
    """Owner-only repair. A retry reuses the agent after an attachment failure."""

    def __init__(
        self,
        authorize: UseCaseContract[BusinessAccessRequest, BusinessDocument],
        read_line: UseCaseContract[PhoneLineQuery, PhoneLineView],
        business_repo: BusinessRepoContract,
        channel_repo: ChannelRepoContract,
        version_repo: AssistantVersionRepoContract,
        line_repo: PhoneNumberRepoContract,
        plan_registry: PlanRegistryContract,
        agent_setup: VoiceAgentSetup,
        provisioner: PhoneNumberProvisionerAdapterContract,
        agent_lock: VoiceAgentLockRegistryContract,
        line_lock: PhoneLineLockRegistryContract,
        closure_repo: BusinessClosureRepoContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._authorize = authorize
        self._read_line = read_line
        self._business_repo = business_repo
        self._channel_repo = channel_repo
        self._version_repo = version_repo
        self._line_repo = line_repo
        self._plan_registry = plan_registry
        self._setup = agent_setup
        self._provisioner = provisioner
        self._agent_lock = agent_lock
        self._line_lock = line_lock
        self._closure_repo = closure_repo
        self._clock = wall_clock

    def run(self, input_data: PhoneLineQuery) -> PhoneLineView:
        business = self._authorize.run(
            BusinessAccessRequest(
                user_id=input_data.user_id,
                business_id=input_data.business_id,
                required_role=BusinessMemberRole.OWNER,
            )
        )
        with (
            self._agent_lock.lock_agent(business.id, LockWaitSeconds(60)),
            self._line_lock.lock_for(business.id),
        ):
            business = require_business(self._business_repo, business.id)
            refuse_while_closing(
                self._closure_repo, business.id, "enable phone answering"
            )
            line = self._line_repo.find_held(business.id)
            if line is None or line.status is not PhoneNumberStatus.ACTIVE:
                raise ConflictError("There is no active rented line.")
            version = published_voice_version(self._version_repo, business)
            action = next_phone_action(
                business,
                version,
                self._plan_registry.get(business.plan_key),
                find_business_channel(
                    self._channel_repo, business.id, ChannelKind.PHONE
                ),
                line,
            )
            if action is PhoneAnswerAction.ENABLE and version is not None:
                agent = version.voice_agent_id or self._provide_agent(business, version)
                now = self._clock.now_unix()
                attached = attach_to_agent(
                    self._provisioner,
                    self._line_repo,
                    line,
                    agent,
                    label_of(business),
                    now,
                )
                if (
                    attached.attached_agent_id != agent
                    or attached.voice_platform_number_id is None
                ):
                    raise ExternalServiceError(
                        "The phone provider could not attach the existing number."
                    )
                route_to_fallback(self._provisioner, self._line_repo, attached, now)
            elif action is not None:
                raise ConflictError(
                    "The line is not ready to enable. Refresh its status."
                )
        return self._read_line.run(input_data)

    def _provide_agent(
        self, business: BusinessDocument, version: AssistantVersionDocument
    ) -> VoiceAgentId:
        if not self._setup.is_configured():
            raise ExternalServiceError("The voice service is not configured.")
        previous = find_existing_voice_agent_id(
            self._version_repo.list_by_business(business.id), version
        )
        agent = self._setup.set_up(business, version, previous)
        version.voice_agent_id = agent
        version.voice_agent_revision = VOICE_AGENT_REVISION
        version.updated_at = self._clock.now_unix()
        self._version_repo.save(version)
        return agent
