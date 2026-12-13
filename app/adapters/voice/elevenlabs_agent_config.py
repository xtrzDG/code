"""
The ElevenLabs agent of a business: languages, greetings, built-in tools,
the "Current call" block the call-initiation webhook fills in per call and
the transfer rules (`elevenlabs_call_prompt`), its
tuning (model, voices, speech recognition, turn timeout), the evaluation of
every call, the call caps (the longest call, the silence that ends one, the
calls at once and in a day) and its authentication: a conversation starts
only through the business's phone number or a signed URL made with the
platform's API key, never from a browser that found the agent's id.
"""

from app.adapters.voice.elevenlabs_agent_tuning import (
    asr_config,
    build_language_presets,
    find_profile,
    tts_config,
    turn_config,
)
from app.adapters.voice.elevenlabs_call_analysis import build_analysis_settings
from app.adapters.voice.elevenlabs_call_prompt import (
    build_call_prompt,
    build_transfer_tool,
)
from app.contracts.channel_clients import JsonObject
from app.schemas.dto.spend_guard import VoiceCallLimits
from app.schemas.dto.voice import VoiceAgentSpec, VoiceGreeting, VoiceProfile
from app.schemas.typings.channels.strings import VoicePlatformToolId
from app.schemas.typings.voice.constrained_strings import VoiceAgentLlmId
from app.utilities.channels.channel_endpoints import (
    VOICE_CALL_INITIATION_PATH,
    join_public_url,
)
from app.utilities.channels.language_codes import to_voice_platform_language
from app.utilities.channels.voice_service import (
    CALL_VARIABLE_PLACEHOLDERS,
    MAX_CONCURRENT_CALLS,
    MAX_DAILY_CALLS,
    TRANSFER_TOOL_NAME,
)

AGENT_TAG: str = "assistant-workshop"
# How long ElevenLabs keeps a conversation (transcript and audio) at the
# most: only a backstop, since the platform deletes it itself right after
# the call (or, for a recorded call, once the audio moved into the EU
# object storage). A recorded call keeps it long enough for the move to be
# retried; any other call a day. 0 (deletion as the call ends) could race
# the post-call webhook the platform reads the call from.
PROVIDER_RETENTION_DAYS: int = 1
RECORDED_PROVIDER_RETENTION_DAYS: int = 7
MAX_AGENT_NAME_LENGTH: int = 120
# A caller hears every second the model thinks before it answers: on the
# models whose thinking can be turned off and is on by default (Gemini 2.5
# Flash thinks for as long as it likes), it is off (`thinking_budget` 0).
# A booking turn takes two or three generations (a lookup, the booking,
# the answer), so this saves seconds a turn; the voice checks of autotests
# keep the answers' quality in view.
THINKING_OFF_MODELS: frozenset[VoiceAgentLlmId] = frozenset(
    {VoiceAgentLlmId("gemini-2.5-flash"), VoiceAgentLlmId("gemini-2.5-flash-lite")}
)
# Signed URLs only (no allowed host): a web or WebSocket conversation needs
# one made with the platform's API key. Phone calls through the business's
# number are not affected. No origin header is required: any client can
# send one, and the signed URL is already the proof.
AGENT_AUTH: JsonObject = {"enable_auth": True, "allowlist": []}


def build_agent_config(
    spec: VoiceAgentSpec,
    tool_ids: list[VoicePlatformToolId],
    request_headers: JsonObject,
    call_limits: VoiceCallLimits | None = None,
) -> JsonObject:
    """
    Create / update body of the business's agent: its instruction (with
    the Current call block and, with the transfer tool, the transfer rules:
    `build_call_prompt`) and tools, the language model (thinking off:
    THINKING_OFF_MODELS) and temperature, the voice of the default
    language (the other languages' voices and greetings in their presets),
    the speech recognition's keywords, the turn timeout, the evaluation of
    every call (`build_analysis_settings`) and the call caps: every call
    ends at `call_limits.max_duration_seconds` and after
    `call_limits.silence_end_seconds` of silence (the defaults: 10 minutes
    and 30 seconds), and the agent takes at most MAX_CONCURRENT_CALLS calls
    at once and MAX_DAILY_CALLS a day (no paid bursting). The agent's
    authentication (`AGENT_AUTH`) lets no web or WebSocket conversation
    start without a signed URL, the platform records the voice only while
    the business records calls (`privacy.record_voice`) and keeps a
    conversation a day at most (a week when recorded:
    `privacy.retention_days`).
    """

    limits: VoiceCallLimits = call_limits or VoiceCallLimits()
    default_profile: VoiceProfile | None = find_profile(spec, spec.default_language)
    default_greeting: VoiceGreeting | None = find_greeting(spec)
    prompt: JsonObject = {
        "prompt": build_call_prompt(
            str(spec.prompt_text), spec.is_staff_transfer_confirmed
        ),
        "llm": str(spec.llm_model),
        "temperature": float(spec.temperature),
        "tool_ids": [str(tool_id) for tool_id in tool_ids],
        "built_in_tools": build_built_in_tools(spec),
    }
    if spec.llm_model in THINKING_OFF_MODELS:
        prompt["thinking_budget"] = 0
    elif spec.llm_model in ("gemini-3.5-flash", "gemini-3.5-flash-lite"):
        prompt["reasoning_effort"] = "minimal"
    agent: JsonObject = {
        "language": to_voice_platform_language(spec.default_language),
        "prompt": prompt,
        # Set per call by the call-initiation webhook; closed and unknown
        # until then.
        "dynamic_variables": {
            "dynamic_variable_placeholders": dict(CALL_VARIABLE_PLACEHOLDERS)
        },
    }
    if default_greeting is not None:
        agent["first_message"] = str(default_greeting.text)

    conversation_config: JsonObject = {
        "agent": agent,
        "asr": asr_config(spec),
        "conversation": {"max_duration_seconds": int(limits.max_duration_seconds)},
        "turn": turn_config(spec, limits, default_profile),
    }
    if default_profile is not None:
        conversation_config["tts"] = tts_config(default_profile)

    language_presets: JsonObject = build_language_presets(spec)
    if language_presets:
        conversation_config["language_presets"] = language_presets

    return {
        "name": f"{spec.business_name} ({spec.business_id})"[:MAX_AGENT_NAME_LENGTH],
        "tags": [AGENT_TAG, str(spec.business_id)],
        "conversation_config": conversation_config,
        "platform_settings": {
            **build_analysis_settings(),
            "auth": dict(AGENT_AUTH),
            # The provider records the caller's voice only while the
            # business records calls (off by default), and keeps nothing
            # longer than its backstop retention.
            "privacy": {
                "record_voice": bool(spec.is_recording_enabled),
                "retention_days": (
                    RECORDED_PROVIDER_RETENTION_DAYS
                    if spec.is_recording_enabled
                    else PROVIDER_RETENTION_DAYS
                ),
            },
            "call_limits": {
                "agent_concurrency_limit": MAX_CONCURRENT_CALLS,
                "daily_limit": MAX_DAILY_CALLS,
                "bursting_enabled": False,
            },
            "overrides": {
                "enable_conversation_initiation_client_data_from_webhook": True,
                "conversation_config_override": {
                    "agent": {"first_message": True, "language": True}
                },
            },
            "workspace_overrides": {
                "conversation_initiation_client_data_webhook": {
                    "url": join_public_url(
                        str(spec.tool_webhook_base_url),
                        VOICE_CALL_INITIATION_PATH,
                    ),
                    "request_headers": dict(request_headers),
                }
            },
        },
    }


def build_built_in_tools(spec: VoiceAgentSpec) -> JsonObject:
    """
    Ending the call; the transfer to staff when the business turned
    transfers on (`build_transfer_tool`: dialled only as the call's
    transfer_number, in rare cases); language detection
    when the agent speaks more than one language.
    """

    built_in_tools: JsonObject = {
        "end_call": {
            "type": "system",
            "name": "end_call",
            "params": {"system_tool_type": "end_call"},
        }
    }
    if spec.is_staff_transfer_confirmed:
        built_in_tools[TRANSFER_TOOL_NAME] = build_transfer_tool()

    if len({to_voice_platform_language(tag) for tag in spec.languages}) > 1:
        built_in_tools["language_detection"] = {
            "type": "system",
            "name": "language_detection",
            "params": {"system_tool_type": "language_detection"},
        }

    return built_in_tools


def find_greeting(spec: VoiceAgentSpec) -> VoiceGreeting | None:
    """Greeting in the default language, else the first one."""

    for greeting in spec.greetings:
        if greeting.language == spec.default_language:
            return greeting

    return spec.greetings[0] if spec.greetings else None
