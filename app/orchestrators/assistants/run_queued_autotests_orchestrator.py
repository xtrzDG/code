from contextlib import suppress

from app.contracts.orchestrator_contract import OrchestratorContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.domain.assistants import AutotestScenarioResult
from app.schemas.dto.assistants.assistant_views import AutotestRunView
from app.schemas.dto.assistants.autotest_runs import (
    AutotestJobPayload,
    AutotestRunCompletion,
    AutotestRunFailure,
    AutotestRunPlan,
    AutotestRunProgress,
    AutotestScenarioRun,
)
from app.schemas.dto.jobs import JobReport, QueuedJobInput
from app.schemas.dto.setup.apply_changes import AppliedVersion
from app.schemas.dto.voice_checks import VoiceCheckRun
from app.schemas.exceptions.base_exception import ApplicationError
from app.schemas.typings.platform.constrained_integers import ProcessedItemCount
from app.utilities.assembly.fact_formatting import scenario_customer_number
from app.utilities.assembly.voice_check_runs import split_voice_checks, voice_check_run


class RunQueuedAutotestsOrchestrator(OrchestratorContract[QueuedJobInput, JobReport]):
    """
    Queued job "run_autotests": play every scenario of a started run (its
    results so far are stored after each one, for live progress; the voice
    checks, simulated calls, play together at the end), then
    store the results and set the version's status. A failure is retried
    by the worker; when the last attempt fails too, the run is given up so
    the version does not stay TESTING. When the version belongs to the
    owner's "Apply changes", that apply then goes on: published when the
    checks passed, otherwise waiting for the owner with the reasons.
    """

    def __init__(
        self,
        resume_autotest_run: UseCaseContract[QueuedJobInput, AutotestRunPlan],
        run_autotest_scenario: UseCaseContract[
            AutotestScenarioRun,
            AutotestScenarioResult,
        ],
        finish_autotest_run: UseCaseContract[AutotestRunCompletion, AutotestRunView],
        abandon_autotest_run: UseCaseContract[AutotestRunFailure, None],
        record_autotest_progress: UseCaseContract[AutotestRunProgress, None],
        publish_applied_version: UseCaseContract[AppliedVersion, None],
        run_voice_checks: UseCaseContract[VoiceCheckRun, list[AutotestScenarioResult]],
    ) -> None:
        self._resume_autotest_run: UseCaseContract[QueuedJobInput, AutotestRunPlan] = (
            resume_autotest_run
        )
        self._run_autotest_scenario: UseCaseContract[
            AutotestScenarioRun,
            AutotestScenarioResult,
        ] = run_autotest_scenario
        self._finish_autotest_run: UseCaseContract[
            AutotestRunCompletion,
            AutotestRunView,
        ] = finish_autotest_run
        self._abandon_autotest_run: UseCaseContract[AutotestRunFailure, None] = (
            abandon_autotest_run
        )
        self._record_autotest_progress: UseCaseContract[AutotestRunProgress, None] = (
            record_autotest_progress
        )
        self._publish_applied_version: UseCaseContract[AppliedVersion, None] = (
            publish_applied_version
        )
        self._run_voice_checks: UseCaseContract[
            VoiceCheckRun, list[AutotestScenarioResult]
        ] = run_voice_checks

    def execute(self, input_data: QueuedJobInput) -> JobReport:
        try:
            return self._play(input_data)
        except Exception:
            if input_data.is_final_attempt and input_data.business_id is not None:
                self._abandon_autotest_run.run(
                    AutotestRunFailure(
                        business_id=input_data.business_id,
                        run_id=AutotestJobPayload.model_validate_json(
                            str(input_data.payload)
                        ).run_id,
                    )
                )
                # The apply of the version learns that its checks stopped;
                # the job's own failure is what gets reported.
                with suppress(ApplicationError):
                    self._continue_apply(input_data)

            raise

    def _play(self, input_data: QueuedJobInput) -> JobReport:
        plan: AutotestRunPlan = self._resume_autotest_run.run(input_data)
        if not plan.scenarios:
            # Nothing to play: the run finished already (a repeated job) or
            # was skipped as it started (a platform brake). An apply waiting
            # for these checks learns how they ended; publishing the applied
            # version acts only on an apply still waiting for this version.
            self._publish_applied_version.run(
                AppliedVersion(
                    business_id=plan.business.id,
                    assistant_version_id=plan.version.id,
                )
            )
            return JobReport(processed_count=ProcessedItemCount(0))

        chats, calls = split_voice_checks(plan.scenarios)
        results: list[AutotestScenarioResult] = []
        for scenario in chats:
            results.append(
                self._run_autotest_scenario.run(
                    AutotestScenarioRun(
                        run_id=plan.run_id,
                        business=plan.business,
                        version=plan.version,
                        scenario=scenario,
                        customer_phone_number=scenario_customer_number(
                            plan.customer_phone_number, f"{plan.run_id}:{scenario.key}"
                        ),
                    )
                )
            )
            if len(results) < len(plan.scenarios):
                self._record_progress(plan, results)

        # The simulated calls play together at the voice platform.
        results.extend(self._run_voice_checks.run(voice_check_run(plan, calls)))

        self._finish_autotest_run.run(AutotestRunCompletion(plan=plan, results=results))
        self._publish_applied_version.run(
            AppliedVersion(
                business_id=plan.business.id,
                assistant_version_id=plan.version.id,
            )
        )
        return JobReport(processed_count=ProcessedItemCount(len(results)))

    def _record_progress(
        self, plan: AutotestRunPlan, results: list[AutotestScenarioResult]
    ) -> None:
        self._record_autotest_progress.run(
            AutotestRunProgress(
                business_id=plan.business.id,
                run_id=plan.run_id,
                results=list(results),
            )
        )

    def _continue_apply(self, input_data: QueuedJobInput) -> None:
        """The checks of an apply were given up: the apply needs attention."""

        plan: AutotestRunPlan = self._resume_autotest_run.run(input_data)
        self._publish_applied_version.run(
            AppliedVersion(
                business_id=plan.business.id,
                assistant_version_id=plan.version.id,
            )
        )
