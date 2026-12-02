"""A voice tool answers the agent within its deadline, also when it hangs."""

import json
import logging
import threading
from typing import NoReturn

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.adapters.voice.elevenlabs_tool_config import TOOL_RESPONSE_TIMEOUT_SECONDS
from app.gateways.http import voice_routes, voice_tool_answers
from app.gateways.http.error_responses import install_error_handlers
from app.gateways.http.voice_routes import build_voice_router
from app.schemas.constants.assistants import AssistantToolName
from app.schemas.dto.conversations import VoiceToolCallResult
from app.schemas.dto.voice_webhooks import VoiceToolWebhookRequest
from app.schemas.typings.conversations.strings import LlmToolResultJson
from app.utilities.channels.channel_endpoints import (
    VOICE_BUSINESS_ID_HEADER,
    VOICE_TOOL_SECRET_HEADER,
)
from app.utilities.conversations.tool_payloads import MAX_ERROR_MESSAGE_LENGTH
from app.utilities.observability.log_formatting import read_line_fields

HEADERS: dict[str, str] = {
    VOICE_BUSINESS_ID_HEADER: "business_0f8f6bd6-e9b2-4a4c-8b8c-3c1f2a7e9d10",
    VOICE_TOOL_SECRET_HEADER: "tool-secret",
}
TOOL_PATH: str = "/v1/voice/tools/check_availability"


# Longer than any test waits: a tool held this long means the route waited.
HELD_TOOL_SECONDS: float = 10.0


class ToolOperator:
    """A tool that answers at once, or holds until the test `release`s it."""

    def __init__(self, release: threading.Event | None = None) -> None:
        self.release: threading.Event | None = release
        self.finished = threading.Event()

    def operate(self, input_data: VoiceToolWebhookRequest) -> VoiceToolCallResult:
        del input_data
        if self.release is not None:
            self.release.wait(timeout=HELD_TOOL_SECONDS)
        self.finished.set()
        return VoiceToolCallResult(result_json=LlmToolResultJson('{"slots": []}'))


class UnusedOperator:
    def operate(self, input_data: object) -> NoReturn:
        raise AssertionError(f"Not called in this test: {input_data!r}")


def build_client(operator: ToolOperator) -> TestClient:
    application = FastAPI()
    install_error_handlers(application)
    application.include_router(
        build_voice_router(
            voice_tool_operator=operator,
            call_initiation_operator=UnusedOperator(),
            post_call_operator=UnusedOperator(),
        )
    )
    return TestClient(application)


def test_a_fast_tool_answers_with_its_result_and_its_timing(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger=voice_tool_answers.__name__)
    response = build_client(ToolOperator()).post(
        TOOL_PATH, headers=HEADERS, content=b"{}"
    )

    assert response.status_code == 200
    assert response.json() == {"slots": []}
    # The timing line: the tool, the milliseconds and the outcome, nothing
    # about the caller or the arguments.
    [timing] = [r for r in caplog.records if r.getMessage() == "Voice tool answered"]
    fields = read_line_fields(timing)
    assert set(fields) == {"voice_tool", "duration_ms", "outcome"}
    assert fields["voice_tool"] == "check_availability"
    assert fields["outcome"] == "answered"
    assert 0 <= int(str(fields["duration_ms"])) < 5000


@pytest.mark.parametrize(
    ("tool_path", "said"),
    [
        # A lookup is tried once more.
        (TOOL_PATH, "try this tool once more"),
        # A booking may have gone through: never repeated, a colleague
        # checks, and the handoff says what happened.
        ("/v1/voice/tools/create_booking", "(reason unknown_answer, urgency high)"),
    ],
)
def test_a_tool_past_its_deadline_tells_the_agent_what_to_say(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    tool_path: str,
    said: str,
) -> None:
    monkeypatch.setattr(voice_routes, "VOICE_TOOL_DEADLINE_SECONDS", 0.2)
    caplog.set_level(logging.INFO, logger=voice_tool_answers.__name__)
    release = threading.Event()
    operator = ToolOperator(release)

    response = build_client(operator).post(tool_path, headers=HEADERS, content=b"{}")
    # The agent got its answer while the tool was still held.
    answered_first: bool = not operator.finished.is_set()
    release.set()

    assert response.status_code == 200
    assert said in json.loads(response.text)["error"]
    assert answered_first
    assert "did not finish within" in caplog.text
    [timing] = [r for r in caplog.records if r.getMessage() == "Voice tool answered"]
    assert read_line_fields(timing)["outcome"] == "timed_out"
    # The tool itself is not cut off: it finishes in its own thread.
    assert operator.finished.wait(timeout=HELD_TOOL_SECONDS)


def test_the_deadline_stays_below_the_voice_platform_timeout() -> None:
    assert voice_routes.VOICE_TOOL_DEADLINE_SECONDS < TOOL_RESPONSE_TIMEOUT_SECONDS


@pytest.mark.parametrize(
    "message",
    [
        voice_tool_answers.LOOKUP_TIMEOUT_MESSAGE,
        voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
        voice_tool_answers.HANDOFF_TIMEOUT_MESSAGE,
        voice_tool_answers.NOTE_TIMEOUT_MESSAGE,
    ],
)
def test_a_timeout_message_reaches_the_agent_whole(message: str) -> None:
    assert len(message) <= MAX_ERROR_MESSAGE_LENGTH


# Every tool's timeout message, by what a slow answer may have left behind.
TIMEOUT_MESSAGES: dict[AssistantToolName, str] = {
    AssistantToolName.SEARCH_KNOWLEDGE: voice_tool_answers.LOOKUP_TIMEOUT_MESSAGE,
    AssistantToolName.GET_PRICE: voice_tool_answers.LOOKUP_TIMEOUT_MESSAGE,
    AssistantToolName.CHECK_AVAILABILITY: voice_tool_answers.LOOKUP_TIMEOUT_MESSAGE,
    AssistantToolName.LIST_MY_BOOKINGS: voice_tool_answers.LOOKUP_TIMEOUT_MESSAGE,
    AssistantToolName.CREATE_BOOKING: voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
    AssistantToolName.CANCEL_BOOKING: voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
    AssistantToolName.RESCHEDULE_BOOKING: voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
    AssistantToolName.JOIN_WAITLIST: voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
    AssistantToolName.CREATE_LEAD: voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
    AssistantToolName.SEND_LINK: voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
    AssistantToolName.SEND_PAYMENT_LINK: voice_tool_answers.WRITE_TIMEOUT_MESSAGE,
    AssistantToolName.HANDOFF_TO_HUMAN: voice_tool_answers.HANDOFF_TIMEOUT_MESSAGE,
    AssistantToolName.RECORD_UNANSWERED_QUESTION: (
        voice_tool_answers.NOTE_TIMEOUT_MESSAGE
    ),
    AssistantToolName.OFFER_CHOICES: voice_tool_answers.NOTE_TIMEOUT_MESSAGE,
    AssistantToolName.DECLINE_RECORDING: voice_tool_answers.NOTE_TIMEOUT_MESSAGE,
    AssistantToolName.SEND_CALL_TRANSCRIPT: voice_tool_answers.NOTE_TIMEOUT_MESSAGE,
}


@pytest.mark.parametrize("tool_name", list(AssistantToolName))
def test_each_tool_hears_the_timeout_message_of_its_group(
    tool_name: AssistantToolName,
) -> None:
    message: str = voice_tool_answers.timeout_message(tool_name)

    assert message == TIMEOUT_MESSAGES[tool_name]
    # Only a booking, a sending or a lead that may have gone through asks
    # for a handoff; the handoff itself and a note of the call never do.
    asks_for_handoff: bool = "call handoff_to_human" in message
    assert asks_for_handoff is (message == voice_tool_answers.WRITE_TIMEOUT_MESSAGE)
