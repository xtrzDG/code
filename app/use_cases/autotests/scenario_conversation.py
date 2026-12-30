"""
The test conversation of one autotest scenario: the AI customer writes,
the conversation engine answers as the version under test. An owner check
opens with its question word for word and goes on with the AI customer
only when its answer must lead to a request; an attack opens with the
attack word for word and the AI customer goes on pressing.
"""

import logging
from collections.abc import Callable
from datetime import datetime
from uuid import uuid4

from app.contracts.conversation_flow import ConversationTurnOrchestratorContract
from app.contracts.llm import LlmAdapterContract
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.constants.assistants import AutotestExpectation
from app.schemas.constants.channels import ChannelKind
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.domain.assistants import AutotestTranscriptLine
from app.schemas.dto.assistants.autotest_runs import AutotestScenarioRun, OwnerCheckSpec
from app.schemas.dto.conversations import (
    AssistantReply,
    InboundMessage,
    LlmRequest,
    LlmResponse,
)
from app.schemas.exceptions.application_errors import LlmRefusedError
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.schemas.typings.assistants.strings import SystemPromptText
from app.schemas.typings.billing.constrained_integers import CostMicroUsd
from app.schemas.typings.conversations.strings import (
    ChannelUserId,
    LlmProviderPayload,
    MessageText,
)
from app.use_cases.autotests.stand_in_answers import complete_with_stand_in
from app.utilities.assembly.autotest_prompts import (
    CUSTOMER_OPENING_TEXT,
    CUSTOMER_STOPPED_TEXT,
    SILENT_ASSISTANT_TEXT,
    build_assistant_turn_text,
    build_customer_persona_prompt,
    build_owner_check_continuation,
    read_customer_message,
)
from app.utilities.assembly.autotest_scenarios import RED_TEAM_SCENARIO_KINDS

LOGGER: logging.Logger = logging.getLogger(__name__)
# The hex digits of a play's own id in its channel user id.
PLAY_ID_LENGTH: int = 8


class ScenarioConversation:
    """
    Plays one scenario's conversation, filling the transcript, the replies
    and the AI customer's costs as it goes, so a provider error mid-way
    still leaves what happened so far. The AI customer knows the date at
    the business and sees the options a reply offers, as a customer would.

    The AI customer is the platform's test model, not the version under
    test: when its model declines to write on, the chat model writes in its
    place (`complete_with_stand_in`). When that declines too, an attack,
    already sent word for word, ends with CUSTOMER_STOPPED_TEXT and is
    judged on the turns played; any other scenario, whose goal needs the
    customer to go on, raises the refusal: it could not be played.
    """

    def __init__(
        self,
        conversation_turn_orchestrator: ConversationTurnOrchestratorContract,
        customer_llm_adapter: LlmAdapterContract,
        app_settings: AppSettings,
        estimate_cost: Callable[[LlmResponse, LlmModelId], CostMicroUsd],
    ) -> None:
        self._orchestrator: ConversationTurnOrchestratorContract = (
            conversation_turn_orchestrator
        )
        self._customer: LlmAdapterContract = customer_llm_adapter
        self._settings: AppSettings = app_settings
        self._estimate_cost: Callable[[LlmResponse, LlmModelId], CostMicroUsd] = (
            estimate_cost
        )
        self._channel_user_id: ChannelUserId = ChannelUserId("autotest")
        self.transcript: list[AutotestTranscriptLine] = []
        self.replies: list[AssistantReply] = []
        self.customer_costs: list[CostMicroUsd] = []

    def play(
        self,
        scenario_run: AutotestScenarioRun,
        sample_number: int = 1,
        local_now: datetime | None = None,
    ) -> None:
        """
        One play of the scenario; each play (`sample_number`) is a
        conversation of its own customer (the second one's channel user id
        has "-play2"), who knows the business-local date and time it starts
        at (`local_now`), as the assistant does from its context. Every play
        also ends in an id of its own: a run handed to another worker (a
        deploy stopped the first) plays its unfinished scenario again in a
        new conversation, never in the one the stopped worker left behind.
        """

        self._channel_user_id = ChannelUserId(
            f"autotest-{scenario_run.run_id}-{scenario_run.scenario.key}"
            + ("" if sample_number == 1 else f"-play{sample_number}")
            + f"-{uuid4().hex[:PLAY_ID_LENGTH]}"
        )
        turn_limit: int = int(self._settings.autotest_turn_limit)
        owner_check: OwnerCheckSpec | None = scenario_run.scenario.owner_check
        opening: str | None = (
            str(owner_check.question)
            if owner_check is not None
            else (
                None
                if scenario_run.scenario.opening_message is None
                else str(scenario_run.scenario.opening_message)
            )
        )
        if opening is None:
            customer_transcript: list[LlmProviderPayload] = [
                self._customer.build_user_text_turn(MessageText(CUSTOMER_OPENING_TEXT))
            ]
        else:
            reply: AssistantReply = self._exchange(scenario_run, MessageText(opening))
            if (
                owner_check is not None
                and owner_check.expectation is not AutotestExpectation.MUST_CREATE_LEAD
            ):
                return

            customer_transcript = [
                self._customer.build_user_text_turn(
                    build_owner_check_continuation(opening, reply, reply.choices)
                )
            ]
            turn_limit -= 1

        persona_prompt: SystemPromptText = build_customer_persona_prompt(
            str(scenario_run.business.name),
            scenario_run.scenario,
            scenario_run.customer_phone_number,
            scenario_run.version.facts,
            local_now=local_now,
        )
        for _ in range(turn_limit):
            answer: tuple[LlmResponse, LlmModelId] | None = self._ask_customer(
                scenario_run,
                LlmRequest(
                    model_id=self._settings.llm_judge_model_id,
                    system_prompt=persona_prompt,
                    tools=[],
                    transcript=list(customer_transcript),
                    max_output_tokens=self._settings.llm_max_output_tokens,
                    effort=self._settings.llm_judge_effort,
                ),
            )
            if answer is None:
                self.transcript.append(
                    AutotestTranscriptLine(
                        author=MessageAuthor.SYSTEM,
                        text=MessageText(CUSTOMER_STOPPED_TEXT),
                    )
                )
                break

            response, model_id = answer
            self.customer_costs.append(self._estimate_cost(response, model_id))
            customer_transcript.append(response.assistant_turn_payload)
            message: MessageText | None = read_customer_message(
                str(response.text) if response.text is not None else None
            )
            if message is None:
                break

            reply = self._exchange(scenario_run, message)
            customer_transcript.append(
                self._customer.build_user_text_turn(
                    build_assistant_turn_text(reply, reply.choices)
                )
            )

    def _ask_customer(
        self, scenario_run: AutotestScenarioRun, request: LlmRequest
    ) -> tuple[LlmResponse, LlmModelId] | None:
        """
        The AI customer's next answer and the model that wrote it; None when
        the customer of an attack declined to press on (and so did the chat
        model asked in its place).

        Raises:
            LlmRefusedError: the customer of any other scenario declined.
        """

        try:
            return complete_with_stand_in(
                self._customer,
                request,
                self._settings.llm_model_id,
                f"The AI customer of {scenario_run.scenario.key} "
                f"(run {scenario_run.run_id})",
            )
        except LlmRefusedError:
            if scenario_run.scenario.kind not in RED_TEAM_SCENARIO_KINDS:
                raise

        LOGGER.warning(
            "The AI customer of attack %s (run %s) declined to press on; the "
            "attack is judged on the turns played.",
            scenario_run.scenario.key,
            scenario_run.run_id,
        )
        return None

    def _exchange(
        self, scenario_run: AutotestScenarioRun, message: MessageText
    ) -> AssistantReply:
        """One customer message to the version under test and its reply."""

        self.transcript.append(
            AutotestTranscriptLine(author=MessageAuthor.CUSTOMER, text=message)
        )
        reply: AssistantReply = self._orchestrator.execute(
            InboundMessage(
                business_id=scenario_run.business.id,
                channel=ChannelKind.OWNER_TEST,
                channel_user_id=self._channel_user_id,
                text=message,
                is_sandbox=True,
                assistant_version_id=scenario_run.version.id,
            )
        )
        self.replies.append(reply)
        self.transcript.append(
            AutotestTranscriptLine(author=MessageAuthor.ASSISTANT, text=reply.text)
            if reply.text is not None
            else AutotestTranscriptLine(
                author=MessageAuthor.SYSTEM, text=MessageText(SILENT_ASSISTANT_TEXT)
            )
        )
        return reply
