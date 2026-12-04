"""Creating the ElevenLabs voice agent of a business."""

import json
from typing import Any

import pytest

from app.adapters.voice.elevenlabs_call_prompt import TRANSFER_PRECEDENCE
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.utilities.assembly.instruction_rule_sections import build_handoff_section
from app.utilities.channels.voice_service import (
    MAX_CONCURRENT_CALLS,
    MAX_DAILY_CALLS,
)
from tests.channels.channels_settings import build_settings
from tests.channels.testbed import ChannelsTestbed
from tests.channels.voice_agent_specs import (
    BUSINESS_ID,
    TOOL_SECRET,
    build_spec,
    fillers_of,
    provisioner,
    voice_of,
)


class TestAgentCreation:
    def test_new_agent_with_webhook_tools(self) -> None:
        testbed = ChannelsTestbed()
        transport = testbed.elevenlabs_transport
        transport.respond("POST", r"^/v1/convai/tools$", {"id": "tool_new"})
        transport.respond(
            "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_1"}
        )

        agent_id = provisioner(testbed).upsert_agent(build_spec())

        assert agent_id == "agent_1"
        tool_requests = transport.requests_to("/v1/convai/tools")
        assert len(tool_requests) == 2
        assert all(
            r.headers["xi-api-key"] == "elevenlabs-api-key" for r in transport.requests
        )
        booking_tool: dict[str, Any] = tool_requests[0].json()["tool_config"]
        assert booking_tool["type"] == "webhook"
        assert booking_tool["name"] == "create_booking"
        api_schema = booking_tool["api_schema"]
        assert (
            api_schema["url"]
            == "https://api.workshop.test/v1/voice/tools/create_booking"
        )
        assert api_schema["method"] == "POST"
        assert api_schema["request_headers"] == {
            "X-Assistant-Business-Id": str(BUSINESS_ID),
            "X-Assistant-Tool-Secret": TOOL_SECRET,
        }
        body_schema = api_schema["request_body_schema"]
        assert body_schema["required"] == ["arguments", "conversation_id"]
        assert body_schema["properties"]["conversation_id"] == {
            "type": "string",
            "dynamic_variable": "system__conversation_id",
        }
        assert body_schema["properties"]["caller_id"]["dynamic_variable"] == (
            "system__caller_id"
        )
        arguments = body_schema["properties"]["arguments"]
        assert arguments["required"] == ["name", "starts_at", "party_size"]
        assert arguments["properties"]["party_size"] == {
            "type": "integer",
            "description": "party size",
        }
        assert "additionalProperties" not in json.dumps(arguments)

        agent: dict[str, Any] = transport.requests_to("/agents/create")[0].json()
        assert agent["tags"] == ["assistant-workshop", str(BUSINESS_ID)]
        config = agent["conversation_config"]
        assert config["agent"]["first_message"] == "Greeting ka"
        assert config["agent"]["language"] == "ka"
        assert config["agent"]["prompt"]["tool_ids"] == ["tool_new", "tool_new"]
        assert set(config["agent"]["prompt"]["built_in_tools"]) == {
            "end_call",
            "language_detection",
        }
        assert config["language_presets"] == {
            "ru": {
                "overrides": {
                    "agent": {"first_message": "Greeting ru", "language": "ru"},
                    "tts": voice_of("ru"),
                    "turn": fillers_of("ru"),
                }
            },
            "en": {
                "overrides": {
                    "agent": {"first_message": "Greeting en", "language": "en"},
                    "tts": voice_of("en"),
                    "turn": fillers_of("en"),
                }
            },
        }
        # The default language's voice is the agent's own.
        assert config["tts"] == voice_of("ka")
        platform = agent["platform_settings"]
        assert platform["overrides"][
            "enable_conversation_initiation_client_data_from_webhook"
        ]
        webhook = platform["workspace_overrides"][
            "conversation_initiation_client_data_webhook"
        ]
        assert webhook["url"] == (
            "https://api.workshop.test/v1/voice/webhooks/conversation-initiation"
        )
        assert webhook["request_headers"]["X-Assistant-Tool-Secret"] == TOOL_SECRET

    def test_single_language_agent_has_no_presets(self) -> None:
        testbed = ChannelsTestbed()
        testbed.elevenlabs_transport.respond(
            "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_pl"}
        )

        provisioner(testbed).upsert_agent(build_spec(tools=[], languages=("pl",)))

        agent = testbed.elevenlabs_transport.requests_to("/agents/create")[0].json()
        assert "language_presets" not in agent["conversation_config"]
        prompt = agent["conversation_config"]["agent"]["prompt"]
        assert set(prompt["built_in_tools"]) == {"end_call"}
        # Without the transfer tool the prompt has no transfer rules.
        assert "# Transfer to staff" not in prompt["prompt"]
        assert TRANSFER_PRECEDENCE not in prompt["prompt"]

    def test_staff_transfer_is_offered_only_with_a_number_and_when_open(
        self,
    ) -> None:
        testbed = ChannelsTestbed()
        testbed.elevenlabs_transport.respond(
            "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_tr"}
        )
        spec = build_spec(tools=[]).model_copy(
            update={"is_staff_transfer_confirmed": True}
        )

        provisioner(testbed).upsert_agent(spec)

        agent = testbed.elevenlabs_transport.requests_to("/agents/create")[0].json()
        agent_config = agent["conversation_config"]["agent"]
        transfer = agent_config["prompt"]["built_in_tools"]["transfer_to_number"]
        assert transfer["params"]["system_tool_type"] == "transfer_to_number"
        [destination] = transfer["params"]["transfers"]
        # Never a number fixed in the agent: the call's transfer_number,
        # which the call-initiation webhook sets only while open.
        assert destination["transfer_destination"] == {
            "type": "phone_dynamic_variable",
            "phone_number": "transfer_number",
        }
        assert "{{is_open_now}}" in destination["condition"]
        assert "{{can_transfer}}" in destination["condition"]
        # The model never sees the staff number itself.
        assert "{{transfer_number}}" not in json.dumps(agent_config["prompt"])
        assert "handoff_to_human" in destination["condition"]
        # Rare cases only, and the prompt says the same.
        assert "complaint" in destination["condition"]
        assert "insists" in destination["condition"]
        prompt_text = agent_config["prompt"]["prompt"]
        assert "# Transfer to staff" in prompt_text
        # The transfer rules say which rule wins over the phone instruction's
        # handoff rules (a complaint, a request for a person), and when.
        assert TRANSFER_PRECEDENCE in prompt_text
        # It names the phone instruction's own handoff section.
        [heading, *_] = build_handoff_section([], [], "Georgian (ka)")
        assert heading == "# Handing off to a human"
        assert "replace the Handing off to a human rules" in TRANSFER_PRECEDENCE
        assert "transfer instead of calling handoff_to_human" in TRANSFER_PRECEDENCE
        assert "offer once to help" in TRANSFER_PRECEDENCE
        assert "whenever either line is not 'yes'" in TRANSFER_PRECEDENCE
        assert agent_config["dynamic_variables"] == {
            "dynamic_variable_placeholders": {
                "is_open_now": "no",
                "can_transfer": "no",
                "transfer_number": "none",
                "local_now": "unknown",
                "next_days": "unknown",
                "timezone": "unknown",
            }
        }

    def test_the_agent_starts_no_conversation_without_a_signed_url(self) -> None:
        testbed = ChannelsTestbed()
        testbed.elevenlabs_transport.respond(
            "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_auth"}
        )

        provisioner(testbed).upsert_agent(build_spec(tools=[]))

        agent = testbed.elevenlabs_transport.requests_to("/agents/create")[0].json()
        platform = agent["platform_settings"]
        assert platform["auth"] == {"enable_auth": True, "allowlist": []}
        assert platform["call_limits"] == {
            "agent_concurrency_limit": MAX_CONCURRENT_CALLS,
            "daily_limit": MAX_DAILY_CALLS,
            "bursting_enabled": False,
        }
        # Phone calls still start through the call-initiation webhook.
        assert platform["overrides"][
            "enable_conversation_initiation_client_data_from_webhook"
        ]

    @pytest.mark.parametrize(
        ("is_recording_enabled", "retention_days"), [(False, 1), (True, 7)]
    )
    def test_the_platform_records_the_voice_only_while_the_business_records(
        self, is_recording_enabled: bool, retention_days: int
    ) -> None:
        testbed = ChannelsTestbed()
        testbed.elevenlabs_transport.respond(
            "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_rec"}
        )
        spec = build_spec(tools=[]).model_copy(
            update={"is_recording_enabled": is_recording_enabled}
        )

        provisioner(testbed).upsert_agent(spec)

        agent = testbed.elevenlabs_transport.requests_to("/agents/create")[0].json()
        # The provider's own retention is a short backstop: the platform
        # deletes the conversation itself after the call.
        assert agent["platform_settings"]["privacy"] == {
            "record_voice": is_recording_enabled,
            "retention_days": retention_days,
        }

    def test_brazilian_portuguese_uses_the_regional_code(self) -> None:
        testbed = ChannelsTestbed()
        testbed.elevenlabs_transport.respond(
            "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_br"}
        )

        provisioner(testbed).upsert_agent(
            build_spec(tools=[], languages=("pt-BR", "en"))
        )

        agent = testbed.elevenlabs_transport.requests_to("/agents/create")[0].json()
        assert agent["conversation_config"]["agent"]["language"] == "pt-br"

    def test_failed_agent_creation_removes_the_new_tools(self) -> None:
        testbed = ChannelsTestbed()
        transport = testbed.elevenlabs_transport
        transport.respond("POST", r"^/v1/convai/tools$", {"id": "tool_new"})
        transport.respond(
            "POST",
            r"^/v1/convai/agents/create$",
            {"detail": {"message": "language not supported"}},
            status_code=422,
        )
        transport.respond("DELETE", r"^/v1/convai/tools/", {})

        with pytest.raises(ExternalServiceError, match="language not supported"):
            provisioner(testbed).upsert_agent(build_spec())

        assert len([r for r in transport.requests if r.method == "DELETE"]) == 2

    def test_webhook_secret_is_required(self) -> None:
        testbed = ChannelsTestbed(build_settings(ELEVENLABS_WEBHOOK_SECRET=""))

        with pytest.raises(ExternalServiceError, match="ELEVENLABS_WEBHOOK_SECRET"):
            provisioner(testbed).upsert_agent(build_spec())

        assert testbed.elevenlabs_transport.requests == []
