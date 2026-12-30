from urllib.parse import quote

import httpx

from app.clients.elevenlabs.elevenlabs_errors import raise_for_error
from app.clients.http.provider_http_client import (
    API_RESPONSE_MAX_BYTES,
    build_provider_http_client,
)
from app.contracts.channel_clients import JsonObject
from app.contracts.voice_check_clients import ElevenLabsPlatformClientContract
from app.schemas.constants.assistants import AssistantToolName
from app.schemas.dto.call_recordings import RecordingAudio
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.assistants.strings import VoiceAgentId
from app.schemas.typings.channels.constrained_strings import PublicBaseUrl
from app.schemas.typings.channels.strings import VoicePlatformToolId
from app.schemas.typings.conversations.strings import ProviderCallId
from app.schemas.typings.platform.strings import PlatformSecret
from app.schemas.typings.voice.constrained_strings import (
    VoiceCheckInvocationId,
    VoiceCheckTestId,
)
from app.utilities.channels.json_values import (
    parse_json_object,
    read_identifier,
    read_object,
    read_strings,
    read_text,
)
from app.utilities.channels.voice_recordings import read_recording_media_type

API_KEY_HEADER: str = "xi-api-key"
REQUEST_TIMEOUT_SECONDS: float = 20.0
NOT_FOUND_STATUS_CODE: int = 404
ASSISTANT_TOOL_NAMES: frozenset[str] = frozenset(
    tool_name.value for tool_name in AssistantToolName
)


class ElevenLabsClient(ElevenLabsPlatformClientContract):
    """
    Minimal ElevenLabs Agents API client (header `xi-api-key`).

    Agents: POST /v1/convai/agents/create, GET, PATCH and DELETE
    /v1/convai/agents/{agent_id}. Tools: POST /v1/convai/tools, GET, PATCH and
    DELETE /v1/convai/tools/{tool_id}. Conversations: GET
    /v1/convai/conversations/{conversation_id}/audio (the call recording)
    and DELETE /v1/convai/conversations/{conversation_id}. Agent testing:
    POST /v1/convai/agent-testing/create, POST
    /v1/convai/agents/{agent_id}/run-tests, GET
    /v1/convai/test-invocations/{id}, DELETE
    /v1/convai/agent-testing/{test_id}. The base URL
    selects the data residency (https://api.eu.residency.elevenlabs.io keeps
    data in the EU).
    """

    def __init__(
        self,
        api_key: PlatformSecret,
        base_url: PublicBaseUrl,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._http_client: httpx.Client = build_provider_http_client(
            base_url=str(base_url).rstrip("/"),
            headers={API_KEY_HEADER: str(api_key)},
            timeout=REQUEST_TIMEOUT_SECONDS,
            transport=transport,
            max_response_bytes=API_RESPONSE_MAX_BYTES,
        )

    def create_agent(self, agent_config: JsonObject) -> VoiceAgentId:
        body: JsonObject = self._send("POST", "/v1/convai/agents/create", agent_config)
        agent_id: str | None = read_text(body, "agent_id")
        if agent_id is None:
            raise ExternalServiceError("ElevenLabs created an agent without an id.")

        return VoiceAgentId(agent_id)

    def request_outbound_call(self, payload: JsonObject) -> None:
        path = "/v1/convai/twilio/outbound-call"
        response = self._perform("POST", path, payload)
        # Keep the provider's standard refusal and circuit semantics, without
        # copying its error message (which can contain the destination).
        if response.is_error:
            self._raise_for_error(
                httpx.Response(response.status_code, headers=response.headers), path
            )
        if (
            response.is_success
            and (parse_json_object(response.content) or {}).get("success") is True
        ):
            return
        raise ExternalServiceError("The voice provider did not confirm a test call.")

    def get_agent_tool_ids(
        self,
        agent_id: VoiceAgentId,
    ) -> list[VoicePlatformToolId] | None:
        body: JsonObject | None = self._read(f"/v1/convai/agents/{agent_id}")
        if body is None:
            return None

        conversation_config: JsonObject = read_object(body, "conversation_config") or {}
        agent: JsonObject = read_object(conversation_config, "agent") or {}
        prompt: JsonObject = read_object(agent, "prompt") or {}
        return [
            VoicePlatformToolId(tool_id) for tool_id in read_strings(prompt, "tool_ids")
        ]

    def update_agent(self, agent_id: VoiceAgentId, agent_config: JsonObject) -> None:
        self._send("PATCH", f"/v1/convai/agents/{agent_id}", agent_config)

    def delete_agent(self, agent_id: VoiceAgentId) -> None:
        self._delete(f"/v1/convai/agents/{agent_id}")

    def create_tool(self, tool_config: JsonObject) -> VoicePlatformToolId:
        body: JsonObject = self._send(
            "POST",
            "/v1/convai/tools",
            {"tool_config": tool_config},
        )
        tool_id: str | None = read_identifier(body, "id")
        if tool_id is None:
            raise ExternalServiceError("ElevenLabs created a tool without an id.")

        return VoicePlatformToolId(tool_id)

    def get_tool_name(self, tool_id: VoicePlatformToolId) -> AssistantToolName | None:
        body: JsonObject | None = self._read(f"/v1/convai/tools/{tool_id}")
        if body is None:
            return None

        tool_config: JsonObject = read_object(body, "tool_config") or {}
        tool_name: str | None = read_text(tool_config, "name")
        if tool_name is None or tool_name not in ASSISTANT_TOOL_NAMES:
            return None

        return AssistantToolName(tool_name)

    def update_tool(
        self, tool_id: VoicePlatformToolId, tool_config: JsonObject
    ) -> None:
        self._send("PATCH", f"/v1/convai/tools/{tool_id}", {"tool_config": tool_config})

    def delete_tool(self, tool_id: VoicePlatformToolId) -> None:
        self._delete(f"/v1/convai/tools/{tool_id}")

    def get_conversation_audio(
        self,
        conversation_id: ProviderCallId,
    ) -> RecordingAudio | None:
        path: str = f"{conversation_path(conversation_id)}/audio"
        response: httpx.Response = self._perform("GET", path, None)
        if response.status_code == NOT_FOUND_STATUS_CODE:
            return None

        self._raise_for_error(response, path)
        if not response.content:
            return None

        return RecordingAudio(
            content=response.content,
            media_type=read_recording_media_type(response.headers.get("content-type")),
        )

    def delete_conversation(self, conversation_id: ProviderCallId) -> None:
        self._delete(conversation_path(conversation_id))

    def create_test(self, test_config: JsonObject) -> VoiceCheckTestId:
        body: JsonObject = self._send(
            "POST", "/v1/convai/agent-testing/create", test_config
        )
        test_id: str | None = read_text(body, "id")
        if test_id is None:
            raise ExternalServiceError("ElevenLabs created a test without an id.")

        return VoiceCheckTestId(test_id)

    def run_tests(
        self,
        agent_id: VoiceAgentId,
        test_ids: list[VoiceCheckTestId],
        agent_config_override: JsonObject | None,
    ) -> VoiceCheckInvocationId:
        payload: JsonObject = {
            "tests": [{"test_id": str(test_id)} for test_id in test_ids]
        }
        if agent_config_override is not None:
            payload["agent_config_override"] = agent_config_override

        body: JsonObject = self._send(
            "POST",
            f"/v1/convai/agents/{quote(str(agent_id), safe='')}/run-tests",
            payload,
        )
        invocation_id: str | None = read_text(body, "id")
        if invocation_id is None:
            raise ExternalServiceError("ElevenLabs started tests without a run id.")

        return VoiceCheckInvocationId(invocation_id)

    def get_test_invocation(
        self, invocation_id: VoiceCheckInvocationId
    ) -> JsonObject | None:
        return self._read(
            f"/v1/convai/test-invocations/{quote(str(invocation_id), safe='')}"
        )

    def delete_test(self, test_id: VoiceCheckTestId) -> None:
        self._delete(f"/v1/convai/agent-testing/{quote(str(test_id), safe='')}")

    def _read(self, path: str) -> JsonObject | None:
        response: httpx.Response = self._perform("GET", path, None)
        if response.status_code == NOT_FOUND_STATUS_CODE:
            return None

        return self._parse(response, path)

    def _send(self, method: str, path: str, payload: JsonObject) -> JsonObject:
        return self._parse(self._perform(method, path, payload), path)

    def _delete(self, path: str) -> None:
        response: httpx.Response = self._perform("DELETE", path, None)
        if response.status_code != NOT_FOUND_STATUS_CODE:
            self._parse(response, path)

    def _perform(
        self,
        method: str,
        path: str,
        payload: JsonObject | None,
    ) -> httpx.Response:
        try:
            return self._http_client.request(method, path, json=payload)
        except httpx.HTTPError as error:
            raise ExternalServiceError(
                f"ElevenLabs request failed: {type(error).__name__}."
            ) from None

    def _parse(self, response: httpx.Response, path: str) -> JsonObject:
        self._raise_for_error(response, path)
        return parse_json_object(response.content) or {}

    def _raise_for_error(self, response: httpx.Response, path: str) -> None:
        raise_for_error(response, path)


def conversation_path(conversation_id: ProviderCallId) -> str:
    """API path of a conversation; the id is one escaped path segment."""

    return f"/v1/convai/conversations/{quote(str(conversation_id), safe='')}"
