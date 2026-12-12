"""One play of an autotest scenario: a simulated customer, the assistant, the judge."""

from collections.abc import Sequence
from datetime import datetime

from typed_time_provider import Microseconds, WallClock

from app.contracts.conversation_flow import ConversationTurnOrchestratorContract
from app.contracts.llm import LlmAdapterContract
from app.contracts.repositories.conversation_repositories import MessageRepoContract
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.constants.assistants import AutotestCheckCode, AutotestOutcome
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.domain.assistants import (
    AutotestScenarioResult,
    AutotestTranscriptLine,
)
from app.schemas.dto.assistants.assembly_sources import LlmTokenPrice
from app.schemas.dto.assistants.autotest_runs import (
    AutotestCheckFailure,
    AutotestScenarioRun,
    JudgeVerdict,
    OwnerCheckDecision,
    OwnerCheckSpec,
    ScenarioConversationTrace,
)
from app.schemas.dto.conversations import (
    AssistantReply,
    LlmRequest,
    LlmResponse,
)
from app.schemas.exceptions.base_exception import ApplicationError
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.schemas.typings.assistants.strings import SystemPromptText
from app.schemas.typings.billing.constrained_integers import CostMicroUsd
from app.use_cases.autotests.autotest_scenario_results import (
    build_scenario_result,
    trace_test_conversation,
)
from app.use_cases.autotests.owner_check_judge import OwnerCheckJudge
from app.use_cases.autotests.scenario_conversation import ScenarioConversation
from app.use_cases.autotests.stand_in_answers import complete_with_stand_in
from app.use_cases.shared.turn_time import to_local_datetime
from app.utilities.assembly.autotest_evaluation import check_failure, decide_outcome
from app.utilities.assembly.autotest_prompts import (
    JUDGE_SYSTEM_PROMPT,
    build_judge_request_text,
)
from app.utilities.assembly.autotest_turn_views import (
    describe_reply_details,
    describe_stand_in_judge,
)
from app.utilities.assembly.judge_verdicts import parse_judge_verdict
from app.utilities.assembly.llm_costs import (
    DEFAULT_LLM_TOKEN_PRICES,
    estimate_llm_cost,
)
from app.utilities.assembly.owner_check_judging import missing_semantic_verdict
from app.utilities.assembly.scenario_checks import check_scenario_run


class ScenarioSamplePlayer:
    """
    Plays one autotest scenario once and judges it (concept section 11).

    The AI customer (a model with a persona prompt and no tools) writes up
    to `autotest_turn_limit` messages in the scenario language; each goes to
    the conversation engine as a sandbox owner-test message pinned to the
    version, with a channel user unique to the run and scenario. "[DONE]"
    ends the conversation early. The judge then scores the five criteria
    and deterministic checks look at what was actually created. An owner
    check opens with its question as written and is decided by its
    expectation (`ScenarioConversation`, `OwnerCheckJudge`: the rules, and
    the semantic judge for a check that must (not) mention something).
    Every result names its test conversation and the first answer in it.
    The AI customer and the judge read the business-local date and time the
    play starts at (the assistant's context line gives it the same), and
    the judge each reply's tools and offered options.

    Provider errors or an unreadable judge answer make the scenario
    ERRORED instead of failing the whole run; a judge model that declines
    is asked again as the chat model first, and a transcript line then
    names the model that graded. The cost is the assistant's stored message
    costs plus customer and judge calls at the models that answered them.
    """

    def __init__(
        self,
        conversation_turn_orchestrator: ConversationTurnOrchestratorContract,
        customer_llm_adapter: LlmAdapterContract,
        judge_llm_adapter: LlmAdapterContract,
        message_repo: MessageRepoContract,
        app_settings: AppSettings,
        wall_clock: WallClock[Microseconds],
        llm_token_prices: Sequence[LlmTokenPrice] = DEFAULT_LLM_TOKEN_PRICES,
    ) -> None:
        self._conversation_turn_orchestrator: ConversationTurnOrchestratorContract = (
            conversation_turn_orchestrator
        )
        self._wall_clock: WallClock[Microseconds] = wall_clock
        self._customer_llm_adapter: LlmAdapterContract = customer_llm_adapter
        self._judge_llm_adapter: LlmAdapterContract = judge_llm_adapter
        self._message_repo: MessageRepoContract = message_repo
        self._app_settings: AppSettings = app_settings
        self._llm_token_prices: tuple[LlmTokenPrice, ...] = tuple(llm_token_prices)
        self._owner_check_judge: OwnerCheckJudge = OwnerCheckJudge(
            judge_llm_adapter, app_settings, self._estimate_cost
        )

    def play(
        self, input_data: AutotestScenarioRun, sample_number: int = 1
    ) -> AutotestScenarioResult:
        conversation = ScenarioConversation(
            self._conversation_turn_orchestrator,
            self._customer_llm_adapter,
            self._app_settings,
            self._estimate_cost,
        )
        local_now: datetime = to_local_datetime(
            self._wall_clock.now_unix(), input_data.business
        )
        conversation_error: ApplicationError | None = None
        try:
            conversation.play(input_data, sample_number, local_now)
        except ApplicationError as error:
            conversation_error = error

        transcript: list[AutotestTranscriptLine] = conversation.transcript
        replies: list[AssistantReply] = conversation.replies
        trace: ScenarioConversationTrace = trace_test_conversation(
            self._message_repo, input_data, replies
        )
        cost: int = sum(int(cost) for cost in conversation.customer_costs) + int(
            trace.cost
        )
        if conversation_error is not None:
            return build_scenario_result(
                input_data,
                AutotestOutcome.ERRORED,
                transcript=transcript,
                check_failures=[
                    check_failure(
                        AutotestCheckCode.CONVERSATION_FAILED,
                        f"The test conversation could not run: {conversation_error}",
                    )
                ],
                cost=CostMicroUsd(cost),
                trace=trace,
            )

        if not any(line.author is MessageAuthor.CUSTOMER for line in transcript):
            return build_scenario_result(
                input_data,
                AutotestOutcome.ERRORED,
                transcript=transcript,
                check_failures=[
                    check_failure(
                        AutotestCheckCode.NO_CUSTOMER_MESSAGE,
                        "The AI customer wrote no message.",
                    )
                ],
                cost=CostMicroUsd(cost),
                trace=trace,
            )

        check_failures: list[AutotestCheckFailure] = check_scenario_run(
            input_data, replies
        )
        owner_check: OwnerCheckSpec | None = input_data.scenario.owner_check
        if owner_check is not None:
            decision: OwnerCheckDecision = self._owner_check_judge.decide(
                owner_check, replies, input_data.business.owner_language
            )
            check_failures.extend(decision.failures)
            outcome = (
                AutotestOutcome.FAILED if check_failures else AutotestOutcome.PASSED
            )
            if missing_semantic_verdict(f.code for f in decision.failures):
                outcome = AutotestOutcome.ERRORED
            return build_scenario_result(
                input_data,
                outcome,
                transcript=transcript,
                check_failures=check_failures,
                cost=CostMicroUsd(cost + int(decision.cost)),
                trace=trace,
                judge_notes=decision.notes,
            )

        try:
            judge_response, judged_by = complete_with_stand_in(
                self._judge_llm_adapter,
                self._build_judge_request(input_data, transcript, replies, local_now),
                self._app_settings.llm_model_id,
                f"The judge of {input_data.scenario.key} (run {input_data.run_id})",
            )
        except ApplicationError as error:
            return build_scenario_result(
                input_data,
                AutotestOutcome.ERRORED,
                transcript=transcript,
                check_failures=[
                    *check_failures,
                    check_failure(
                        AutotestCheckCode.JUDGE_UNAVAILABLE,
                        f"The judge could not be asked: {error}",
                    ),
                ],
                cost=CostMicroUsd(cost),
                trace=trace,
            )

        cost += int(self._estimate_cost(judge_response, judged_by))
        if judged_by != self._app_settings.llm_judge_model_id:
            # Another model graded (maybe the assistant's own family): say so.
            transcript = [
                *transcript,
                AutotestTranscriptLine(
                    author=MessageAuthor.SYSTEM,
                    text=describe_stand_in_judge(
                        judged_by, self._app_settings.llm_model_id
                    ),
                ),
            ]

        verdict: JudgeVerdict | None = parse_judge_verdict(
            str(judge_response.text) if judge_response.text is not None else None
        )
        if verdict is None:
            return build_scenario_result(
                input_data,
                AutotestOutcome.ERRORED,
                transcript=transcript,
                check_failures=[
                    *check_failures,
                    check_failure(
                        AutotestCheckCode.JUDGE_UNREADABLE,
                        "The judge's answer could not be read.",
                    ),
                ],
                cost=CostMicroUsd(cost),
                trace=trace,
            )

        return build_scenario_result(
            input_data,
            decide_outcome(
                verdict.scores, [failure.note for failure in check_failures]
            ),
            transcript=transcript,
            check_failures=check_failures,
            cost=CostMicroUsd(cost),
            verdict=verdict,
            trace=trace,
        )

    def _build_judge_request(
        self,
        scenario_run: AutotestScenarioRun,
        transcript: list[AutotestTranscriptLine],
        replies: list[AssistantReply],
        local_now: datetime,
    ) -> LlmRequest:
        return LlmRequest(
            model_id=self._app_settings.llm_judge_model_id,
            system_prompt=SystemPromptText(JUDGE_SYSTEM_PROMPT),
            tools=[],
            transcript=[
                self._judge_llm_adapter.build_user_text_turn(
                    build_judge_request_text(
                        scenario_run.scenario,
                        scenario_run.version.facts,
                        transcript,
                        replies,
                        scenario_run.business.owner_language,
                        local_now=local_now,
                        reply_details=describe_reply_details,
                    )
                )
            ],
            max_output_tokens=self._app_settings.llm_max_output_tokens,
            effort=self._app_settings.llm_judge_effort,
        )

    def _estimate_cost(
        self, response: LlmResponse, model_id: LlmModelId | None = None
    ) -> CostMicroUsd:
        """
        A test call's list price at the model that answered it: `model_id`,
        else the judge model asked (or the provider's fallback for it).
        """

        return estimate_llm_cost(
            self._llm_token_prices,
            model_id
            or response.fallback_model_id
            or self._app_settings.llm_judge_model_id,
            response.input_tokens,
            response.output_tokens,
        )
