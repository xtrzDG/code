"""Version, autotest and background worker use cases of the assembly testbed."""

from collections.abc import Sequence

from app.facilitators.jobs.job_queue_facilitator import JobQueueFacilitator
from app.operators.pipeline_operator import PipelineOperator
from app.orchestrators.assistants.queue_autotest_run_orchestrator import (
    QueueAutotestRunOrchestrator,
)
from app.orchestrators.assistants.run_autotests_orchestrator import (
    RunAutotestsOrchestrator,
)
from app.orchestrators.assistants.run_queued_autotests_orchestrator import (
    RunQueuedAutotestsOrchestrator,
)
from app.pipelines.orchestrator_pipeline import OrchestratorPipeline
from app.registries.localization.voice_profile_registry import VoiceProfileRegistry
from app.schemas.dto.assistants.assembly_sources import LlmTokenPrice
from app.schemas.dto.setup.apply_changes import AppliedVersion
from app.schemas.typings.assistants.constrained_integers import (
    PriceQuestionScenarioLimit,
)
from app.transformers.assembly.assistant_instruction_transformer import (
    AssistantInstructionTransformer,
)
from app.transformers.assembly.assistant_version_details_transformer import (
    AssistantVersionDetailsTransformer,
)
from app.transformers.assembly.assistant_version_summary_transformer import (
    AssistantVersionSummaryTransformer,
)
from app.transformers.assembly.autotest_run_view_transformer import (
    AutotestRunViewTransformer,
)
from app.transformers.assembly.business_facts_transformer import (
    BusinessFactsTransformer,
)
from app.transformers.assembly.phone_instruction_transformer import (
    PhoneInstructionTransformer,
)
from app.use_cases.assistants.assemble_assistant_version_use_case import (
    AssembleAssistantVersionUseCase,
)
from app.use_cases.assistants.get_assistant_version_use_case import (
    GetAssistantVersionUseCase,
)
from app.use_cases.assistants.list_assistant_versions_use_case import (
    ListAssistantVersionsUseCase,
)
from app.use_cases.assistants.pending_changes.build_assistant_draft_use_case import (
    BuildAssistantDraftUseCase,
)
from app.use_cases.assistants.pending_changes.collect_pending_changes_use_case import (
    CollectPendingChangesUseCase,
)
from app.use_cases.autotests.abandon_autotest_run_use_case import (
    AbandonAutotestRunUseCase,
)
from app.use_cases.autotests.enqueue_autotest_run_use_case import (
    RUN_AUTOTESTS_JOB,
    EnqueueAutotestRunUseCase,
)
from app.use_cases.autotests.finish_autotest_run_use_case import (
    FinishAutotestRunUseCase,
)
from app.use_cases.autotests.get_autotest_run_use_case import GetAutotestRunUseCase
from app.use_cases.autotests.plan_autotest_scenarios_use_case import (
    PlanAutotestScenariosUseCase,
)
from app.use_cases.autotests.record_autotest_progress_use_case import (
    RecordAutotestProgressUseCase,
)
from app.use_cases.autotests.resume_autotest_run_use_case import (
    ResumeAutotestRunUseCase,
)
from app.use_cases.autotests.run_autotest_scenario_use_case import (
    RunAutotestScenarioUseCase,
)
from app.use_cases.autotests.start_autotest_run_use_case import StartAutotestRunUseCase
from app.use_cases.autotests.voice_checks.run_voice_checks_use_case import (
    RunVoiceChecksUseCase,
)
from app.use_cases.shared.voice_agent_specs import VoiceAgentSources
from app.utilities.assembly.llm_costs import DEFAULT_LLM_TOKEN_PRICES
from app.utilities.localization.localized_text_resolver import LocalizedTextResolver
from app.utilities.security.session_assurance_context import SessionAssuranceContext
from tests.assembly.assembly_scripted_models import AssemblyScriptedModels
from tests.assembly.deferred_use_case import DeferredUseCase
from tests.assembly.fake_voice_checks import FakeVoiceCheckAdapter
from tests.foundation.access_support import ACCESS_SETTINGS
from tests.foundation.brand_repositories import in_memory_brand_knowledge_repo
from tests.foundation.support_access_builders import build_authorize_business_access
from tests.knowledge.website_import.recording_job_queue import RecordingJobQueue
from tests.live_events.recording_event_publisher import RecordingEventPublisher
from tests.spend_guard.platform_brake_fakes import SetPlatformBrakes


class AssemblyAutotestWiring(AssemblyScriptedModels):
    """The scripted slice with its version, autotest and worker use cases."""

    def _build_autotest_use_cases(
        self,
        price_question_limit: PriceQuestionScenarioLimit,
        llm_token_prices: Sequence[LlmTokenPrice],
    ) -> None:
        authorize = self.authorize = build_authorize_business_access(
            self.business_repo,
            self.user_repo,
            self.audit_repo,
            self.wall_clock,
            session_assurance=SessionAssuranceContext(),
            app_settings=ACCESS_SETTINGS,
            grant_repo=self.support_grants,
        )
        details_transformer = self.details_transformer = (
            AssistantVersionDetailsTransformer()
        )
        run_view_transformer = AutotestRunViewTransformer()
        self.brand_knowledge_repo = in_memory_brand_knowledge_repo()
        # What voice agents are built from: publishing and the voice checks.
        self.voice_agent_sources = VoiceAgentSources(
            business_profile_repo=self.profile_repo,
            knowledge_item_repo=self.knowledge_repo,
            brand_knowledge_item_repo=self.brand_knowledge_repo,
            resource_repo=self.resource_repo,
            build_call_greeting=self.call_greeting,
            assistant_tool_catalog=self.tool_catalog,
            voice_profile_registry=VoiceProfileRegistry(),
            call_settings_repo=self.call_settings_repo,
            app_settings=self.settings,
        )
        self.voice_checks = FakeVoiceCheckAdapter()
        self.run_voice_checks_use_case = RunVoiceChecksUseCase(
            self.voice_agent_sources, self.voice_checks, self.wall_clock
        )
        self.build_draft_use_case = BuildAssistantDraftUseCase(
            business_profile_repo=self.profile_repo,
            knowledge_item_repo=self.knowledge_repo,
            resource_repo=self.resource_repo,
            schedule_exception_repo=self.exception_repo,
            brand_knowledge_item_repo=self.brand_knowledge_repo,
            country_registry=self.country_registry,
            language_registry=self.language_registry,
            niche_template_registry=self.niche_registry,
            plan_registry=self.plan_registry,
            business_facts_transformer=BusinessFactsTransformer(),
            assistant_instruction_transformer=AssistantInstructionTransformer(),
            phone_instruction_transformer=PhoneInstructionTransformer(),
            wall_clock=self.wall_clock,
        )
        self.collect_pending_changes_use_case = CollectPendingChangesUseCase(
            self.build_draft_use_case,
            AssistantInstructionTransformer(),
            LocalizedTextResolver(),
            self.autotest_case_repo,
            self.run_repo,
        )
        # Assembly queues the knowledge's indexing (aliases, embeddings).
        self.knowledge_index_jobs = RecordingJobQueue()
        self.assemble_use_case = AssembleAssistantVersionUseCase(
            authorize_business_access=authorize,
            business_repo=self.business_repo,
            assistant_version_repo=self.version_repo,
            build_assistant_draft=self.build_draft_use_case,
            version_details_transformer=details_transformer,
            app_settings=self.settings,
            job_queue=self.knowledge_index_jobs,
            wall_clock=self.wall_clock,
        )
        self.list_versions_use_case = ListAssistantVersionsUseCase(
            authorize,
            self.version_repo,
            AssistantVersionSummaryTransformer(),
        )
        self.get_version_use_case = GetAssistantVersionUseCase(
            authorize,
            self.version_repo,
            details_transformer,
        )
        plan_scenarios = self.plan_scenarios_use_case = PlanAutotestScenariosUseCase(
            business_profile_repo=self.profile_repo,
            knowledge_item_repo=self.knowledge_repo,
            brand_knowledge_item_repo=self.brand_knowledge_repo,
            resource_repo=self.resource_repo,
            autotest_case_repo=self.autotest_case_repo,
            niche_template_registry=self.niche_registry,
            language_registry=self.language_registry,
            price_question_limit=price_question_limit,
            critical_samples=self.settings.quality.autotest_critical_samples,
            voice_check_adapter=self.voice_checks,
            app_settings=self.settings,
        )
        self.autotest_events = RecordingEventPublisher()
        self.start_autotest_run_use_case = StartAutotestRunUseCase(
            authorize_business_access=authorize,
            assistant_version_repo=self.version_repo,
            autotest_run_repo=self.run_repo,
            plan_autotest_scenarios=plan_scenarios,
            live_events=self.autotest_events,
            wall_clock=self.wall_clock,
            assistant_apply_repo=self.apply_repo,
        )
        self.run_scenario_use_case = RunAutotestScenarioUseCase(
            conversation_turn_orchestrator=self.conversation,
            customer_llm_adapter=self.customer_llm,
            judge_llm_adapter=self.judge_llm,
            message_repo=self.message_repo,
            app_settings=self.settings,
            wall_clock=self.wall_clock,
            llm_token_prices=llm_token_prices or DEFAULT_LLM_TOKEN_PRICES,
        )
        self.finish_autotest_run_use_case = FinishAutotestRunUseCase(
            self.version_repo,
            self.run_repo,
            run_view_transformer,
            self.autotest_events,
            self.wall_clock,
        )
        self.get_autotest_run_use_case = GetAutotestRunUseCase(
            authorize,
            self.version_repo,
            self.run_repo,
            run_view_transformer,
        )
        self.run_autotests_orchestrator = RunAutotestsOrchestrator(
            self.start_autotest_run_use_case,
            self.run_scenario_use_case,
            self.finish_autotest_run_use_case,
            self.run_voice_checks_use_case,
        )
        # The production path: the request starts a run, the worker plays it.
        self.enqueue_autotest_run_use_case = EnqueueAutotestRunUseCase(
            self.run_repo,
            JobQueueFacilitator(
                self.job_repo, self.wall_clock, self.job_stores.job_wakeup
            ),
            run_view_transformer,
        )
        self.queue_autotest_run_orchestrator = QueueAutotestRunOrchestrator(
            self.start_autotest_run_use_case,
            self.enqueue_autotest_run_use_case,
        )
        # No brake holds until a test sets one.
        self.platform_brakes = SetPlatformBrakes()
        self.resume_autotest_run_use_case = ResumeAutotestRunUseCase(
            self.business_repo,
            self.version_repo,
            self.run_repo,
            plan_scenarios,
            self.platform_brakes,
            self.autotest_events,
            self.wall_clock,
        )
        self.abandon_autotest_run_use_case = AbandonAutotestRunUseCase(
            self.version_repo,
            self.run_repo,
            self.autotest_events,
            self.wall_clock,
        )
        self.record_autotest_progress_use_case = RecordAutotestProgressUseCase(
            self.run_repo,
            self.autotest_events,
            self.wall_clock,
        )
        # "Apply changes" goes on after the checks; wired with publishing.
        self.publish_applied_later: DeferredUseCase[AppliedVersion, None] = (
            DeferredUseCase()
        )
        self.run_queued_autotests_orchestrator = RunQueuedAutotestsOrchestrator(
            self.resume_autotest_run_use_case,
            self.run_scenario_use_case,
            self.finish_autotest_run_use_case,
            self.abandon_autotest_run_use_case,
            self.record_autotest_progress_use_case,
            self.publish_applied_later,
            self.run_voice_checks_use_case,
        )
        self.worker = self.background_worker(
            {
                RUN_AUTOTESTS_JOB: PipelineOperator(
                    OrchestratorPipeline(self.run_queued_autotests_orchestrator)
                )
            }
        )
