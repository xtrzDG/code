"""
The answer of a test model and the model that gave it: the model asked, the
provider's fallback that answered for it, or the chat model asked once more
after the model asked declined.
"""

import logging

import pytest

from app.adapters.llm.scripted_llm_adapter import ScriptedLlmAdapter
from app.contracts.llm import LlmAdapterContract
from app.schemas.constants.assistants import LlmEffort
from app.schemas.dto.conversations import LlmRequest, LlmResponse, LlmToolResult
from app.schemas.dto.llm_scripts import ScriptedLlmTurn
from app.schemas.exceptions.application_errors import LlmRefusedError
from app.schemas.typings.assistants.constrained_integers import LlmMaxOutputTokens
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.schemas.typings.assistants.strings import SystemPromptText
from app.schemas.typings.conversations.strings import LlmProviderPayload, MessageText
from app.use_cases.autotests.stand_in_answers import complete_with_stand_in

# Neutral ids: the scripted adapter answers for any model.
ASKED: LlmModelId = LlmModelId("test-judge-model")
CHAT: LlmModelId = LlmModelId("test-chat-model")
FALLBACK: LlmModelId = LlmModelId("test-fallback-model")


class FallingBackAdapter(LlmAdapterContract):
    """Every answer comes from the provider's fallback model."""

    def __init__(self, inner: LlmAdapterContract) -> None:
        self._inner: LlmAdapterContract = inner

    def build_user_text_turn(self, text: MessageText) -> LlmProviderPayload:
        return self._inner.build_user_text_turn(text)

    def build_tool_results_turn(
        self, results: list[LlmToolResult]
    ) -> LlmProviderPayload:
        return self._inner.build_tool_results_turn(results)

    def complete(self, request: LlmRequest) -> LlmResponse:
        response: LlmResponse = self._inner.complete(request)
        return response.model_copy(update={"fallback_model_id": FALLBACK})


def declining(*refusing: LlmModelId) -> ScriptedLlmAdapter:
    def answer(request: LlmRequest) -> ScriptedLlmTurn:
        if request.model_id in refusing:
            raise LlmRefusedError("The model declined to answer.")

        return ScriptedLlmTurn(text=MessageText(f"Answered by {request.model_id}"))

    return ScriptedLlmAdapter(answer)


def request() -> LlmRequest:
    return LlmRequest(
        model_id=ASKED,
        system_prompt=SystemPromptText("Judge this."),
        tools=[],
        transcript=[],
        max_output_tokens=LlmMaxOutputTokens(100),
        effort=LlmEffort.MEDIUM,
    )


def test_the_model_asked_answers() -> None:
    adapter = declining()

    response, model_id = complete_with_stand_in(adapter, request(), CHAT, "Test")

    assert model_id == ASKED
    assert str(response.text) == "Answered by test-judge-model"
    assert len(adapter.requests) == 1


def test_a_provider_fallback_names_itself() -> None:
    _, model_id = complete_with_stand_in(
        FallingBackAdapter(declining()), request(), CHAT, "Test"
    )

    assert model_id == FALLBACK


def test_a_refusal_is_asked_again_as_the_chat_model(
    caplog: pytest.LogCaptureFixture,
) -> None:
    adapter = declining(ASKED)

    with caplog.at_level(logging.WARNING):
        response, model_id = complete_with_stand_in(
            adapter, request(), CHAT, "The judge of booking__en"
        )

    assert model_id == CHAT
    assert str(response.text) == "Answered by test-chat-model"
    assert [request.model_id for request in adapter.requests] == [ASKED, CHAT]
    assert caplog.messages == [
        "The judge of booking__en: the model test-judge-model declined to "
        "answer; asking the chat model test-chat-model instead."
    ]


def test_a_refusal_without_another_model_is_raised() -> None:
    adapter = declining(ASKED)

    with pytest.raises(LlmRefusedError):
        complete_with_stand_in(adapter, request(), ASKED, "Test")

    assert len(adapter.requests) == 1


def test_a_refusal_of_the_chat_model_too_is_raised() -> None:
    adapter = declining(ASKED, CHAT)

    with pytest.raises(LlmRefusedError):
        complete_with_stand_in(adapter, request(), CHAT, "Test")

    assert [request.model_id for request in adapter.requests] == [ASKED, CHAT]
