"""
The tuning of a voice agent reaches ElevenLabs: the model (thinking off)
and temperature, a lively voice and fillers per language, the speech
recognition's keywords, the turn timeout, words before the tools that
take time and the evaluation of every call.
"""

from typing import Any

import pytest

from app.registries.localization.voice_profile_registry import (
    CONVERSATIONAL_MODEL,
    DEFAULT_VOICE_PROFILE,
    ENGLISH_FLASH_MODEL,
    FLASH_MODEL,
    VOICE_PROFILES,
    VoiceProfileRegistry,
)
from app.schemas.constants.assistants import AssistantToolName
from app.schemas.dto.voice import VoiceAgentSpec
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.schemas.typings.voice.constrained_strings import VoiceAgentLlmId
from app.utilities.config_helpers.app_settings.voice_agent_settings_section import (
    read_voice_agent_settings,
)
from tests.channels.testbed import ChannelsTestbed
from tests.channels.voice_agent_specs import (
    build_spec,
    fillers_of,
    provisioner,
    tool,
    voice_of,
)


def created_agent(spec: VoiceAgentSpec | None = None) -> dict[str, Any]:
    testbed = ChannelsTestbed()
    testbed.elevenlabs_transport.respond(
        "POST", r"^/v1/convai/tools$", {"id": "tool_new"}
    )
    testbed.elevenlabs_transport.respond(
        "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_1"}
    )
    provisioner(testbed).upsert_agent(spec or build_spec())
    [request] = testbed.elevenlabs_transport.requests_to("/agents/create")
    agent: dict[str, Any] = request.json()
    return agent


def test_model_temperature_keywords_and_turn_timeout_are_written() -> None:
    config = created_agent()["conversation_config"]

    prompt = config["agent"]["prompt"]
    assert prompt["llm"] == "gemini-3.5-flash"
    assert prompt["temperature"] == 0.2
    assert prompt["reasoning_effort"] == "minimal"
    assert "thinking_budget" not in prompt
    assert config["asr"] == {
        "quality": "high",
        "keywords": ["Funicular VR", "VR arena 2"],
    }
    assert config["turn"]["turn_timeout"] == 8
    assert config["tts"] == voice_of("ka")
    assert config["language_presets"]["ru"]["overrides"]["tts"] == voice_of("ru")


def test_every_call_is_evaluated_for_its_booking_and_disclosure() -> None:
    platform = created_agent()["platform_settings"]

    criteria = platform["evaluation"]["criteria"]
    assert [criterion["id"] for criterion in criteria] == [
        "booking_correct",
        "disclosure_said",
    ]
    assert all(criterion["type"] == "prompt" for criterion in criteria)
    assert all(criterion["conversation_goal_prompt"] for criterion in criteria)
    collected = platform["data_collection"]
    assert {name: field["type"] for name, field in collected.items()} == {
        "booking_date": "string",
        "booking_time": "string",
        "party_size": "integer",
        "callback_requested": "boolean",
    }


def test_a_language_without_its_own_voice_falls_back() -> None:
    registry = VoiceProfileRegistry()

    assert registry.get(LanguageTag("ka")).tts_model == CONVERSATIONAL_MODEL
    assert registry.get(LanguageTag("ru")).tts_model == FLASH_MODEL
    assert registry.get(LanguageTag("it")).tts_model == FLASH_MODEL
    # ElevenLabs refuses an English agent on a v2.5 model.
    assert registry.get(LanguageTag("en")).tts_model == ENGLISH_FLASH_MODEL
    assert str(ENGLISH_FLASH_MODEL) == "eleven_flash_v2"
    # A regional tag takes its base language's voice.
    assert registry.get(LanguageTag("en-GB")) == registry.get(LanguageTag("en"))
    assert registry.get(LanguageTag("it-CH")) == registry.get(LanguageTag("it"))
    assert registry.get(LanguageTag("it-CH")).tts_model == FLASH_MODEL
    assert registry.get(LanguageTag("hy")) == DEFAULT_VOICE_PROFILE


def test_the_tuning_variables_are_read_and_checked() -> None:
    defaults = read_voice_agent_settings({})["voice_agents"]
    assert str(defaults.llm_model) == "gemini-3.5-flash"
    assert defaults.are_checks_enabled is True

    tuned = read_voice_agent_settings(
        {
            "ELEVENLABS_AGENT_LLM": " GPT-4.1-mini ",
            "ELEVENLABS_AGENT_TEMPERATURE": "0.5",
            "ELEVENLABS_TURN_TIMEOUT_SECONDS": "12",
            "VOICE_CHECKS_ENABLED": "false",
        }
    )["voice_agents"]
    assert str(tuned.llm_model) == "gpt-4.1-mini"
    assert float(tuned.temperature) == 0.5
    assert int(tuned.turn_timeout_seconds) == 12
    assert tuned.are_checks_enabled is False


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("ELEVENLABS_AGENT_TEMPERATURE", "1.5"),
        ("ELEVENLABS_TURN_TIMEOUT_SECONDS", "0"),
        ("ELEVENLABS_AGENT_LLM", "gpt 4"),
        ("VOICE_CHECKS_ENABLED", "maybe"),
    ],
)
def test_a_wrong_tuning_value_names_its_variable(name: str, value: str) -> None:
    with pytest.raises(ValidationFailedError, match=name):
        read_voice_agent_settings({name: value})


@pytest.mark.parametrize("model", ["gemini-2.5-flash", "gemini-2.5-flash-lite"])
def test_legacy_flash_overrides_keep_their_supported_budget(model: str) -> None:
    spec = build_spec().model_copy(update={"llm_model": VoiceAgentLlmId(model)})
    prompt = created_agent(spec)["conversation_config"]["agent"]["prompt"]
    assert prompt["thinking_budget"] == 0
    assert "reasoning_effort" not in prompt


def test_a_model_that_cannot_turn_thinking_off_gets_no_budget() -> None:
    spec = build_spec().model_copy(
        update={"llm_model": VoiceAgentLlmId("gpt-4.1-mini")}
    )

    prompt = created_agent(spec)["conversation_config"]["agent"]["prompt"]

    assert "thinking_budget" not in prompt


def test_a_late_answer_gets_a_filler_in_the_callers_language() -> None:
    config = created_agent()["conversation_config"]

    # At 800 ms without an answer: a short phrase of the default
    # language (Georgian), another one at random the next time.
    assert config["turn"]["soft_timeout_config"] == {
        "timeout_seconds": 1.5,
        "message": "ერთი წუთით…",
        "additional_soft_timeout_messages": ["ახლავე ვნახავ…"],
        "randomize_fillers": True,
        "max_soft_timeouts_per_generation": 1,
        "use_llm_generated_message": False,
        "disable_until_first_user_message": True,
    }
    # A caller who speaks English hears English ones.
    presets = config["language_presets"]
    assert presets["en"]["overrides"]["turn"] == fillers_of("en")
    assert fillers_of("en")["soft_timeout_config"] == {
        "message": "One sec…",
        "additional_soft_timeout_messages": ["Just a moment…", "Let me see…"],
    }


def test_a_language_without_its_own_fillers_says_a_neutral_sound() -> None:
    spec = build_spec(languages=("hy",)).model_copy(update={"voice_profiles": []})

    soft_timeout = created_agent(spec)["conversation_config"]["turn"][
        "soft_timeout_config"
    ]

    assert soft_timeout["message"] == "Mmm…"
    assert soft_timeout["additional_soft_timeout_messages"] == []
    assert [str(text) for text in DEFAULT_VOICE_PROFILE.wait_fillers] == ["Mmm…"]


def test_the_voices_are_lively_but_never_wobbly_or_rushed() -> None:
    english = VOICE_PROFILES["en"]
    assert float(english.stability) == 0.4
    assert float(english.speed) == 1.05
    for profile in [*VOICE_PROFILES.values(), DEFAULT_VOICE_PROFILE]:
        assert 0.4 <= float(profile.stability) <= 0.6
        assert 1.0 <= float(profile.speed) <= 1.05
        assert profile.wait_fillers


def test_tools_that_take_time_are_announced_before_they_run() -> None:
    testbed = ChannelsTestbed()
    testbed.elevenlabs_transport.respond(
        "POST", r"^/v1/convai/tools$", {"id": "tool_new"}
    )
    testbed.elevenlabs_transport.respond(
        "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_1"}
    )
    names = [AssistantToolName.CHECK_AVAILABILITY, AssistantToolName.HANDOFF_TO_HUMAN]
    provisioner(testbed).upsert_agent(
        build_spec(tools=[tool(name, '{"type": "object"}') for name in names])
    )

    lookup, handoff = [
        request.json()["tool_config"]
        for request in testbed.elevenlabs_transport.requests_to("/v1/convai/tools")
    ]
    assert lookup["pre_tool_speech"] == "force"
    assert lookup["execution_mode"] == "immediate"
    assert lookup["tool_call_sound"] == "typing"
    assert lookup["tool_call_sound_behavior"] == "always"
    # A handoff the platform may hold back is left to the model.
    assert handoff["pre_tool_speech"] == "auto"
    assert "tool_call_sound" not in handoff


def test_an_english_and_spanish_agent_follows_the_callers_language() -> None:
    # A new business in the USA speaks English and Spanish by default.
    config = created_agent(build_spec(tools=[], languages=("en", "es")))[
        "conversation_config"
    ]

    # ElevenLabs takes an English agent only on the English flash model.
    assert config["tts"]["model_id"] == str(ENGLISH_FLASH_MODEL)
    assert "language_detection" in config["agent"]["prompt"]["built_in_tools"]
    spanish = config["language_presets"]["es"]["overrides"]
    assert spanish["agent"] == {"first_message": "Greeting es", "language": "es"}
    assert spanish["tts"] == voice_of("es")
    assert spanish["tts"]["model_id"] == str(FLASH_MODEL)
    assert spanish["turn"] == fillers_of("es")
    assert spanish["turn"]["soft_timeout_config"]["message"] == "Un momento…"


@pytest.mark.parametrize("languages", [("it", "en", "de"), ("he", "en", "ru", "ar")])
def test_every_language_preset_has_a_greeting_a_voice_and_fillers(
    languages: tuple[str, ...],
) -> None:
    config = created_agent(build_spec(tools=[], languages=languages))[
        "conversation_config"
    ]

    presets = config["language_presets"]
    assert sorted(presets) == sorted(languages[1:])
    for code, preset in presets.items():
        overrides = preset["overrides"]
        assert overrides["agent"]["first_message"] == f"Greeting {code}"
        assert overrides["tts"] == voice_of(code)
        assert overrides["turn"]["soft_timeout_config"]["message"]
    assert presets["en"]["overrides"]["tts"]["model_id"] == str(ENGLISH_FLASH_MODEL)


def test_quick_turn_detection_preserves_time_to_spell_and_greeting() -> None:
    config = created_agent()["conversation_config"]
    turn = config["turn"]
    assert turn["turn_eagerness"] == "eager"
    assert turn["spelling_patience"] == "auto"
    assert turn["turn_timeout"] == 8
    assert turn["silence_end_call_timeout"] == 30
    assert config["agent"]["first_message"]
    assert "initial_wait_time" not in turn
    assert "speculative_turn" not in turn


@pytest.mark.parametrize("model", ["gemini-3.5-flash", "gemini-3.5-flash-lite"])
def test_successor_flash_models_get_low_reasoning_and_french_flash(model: str) -> None:
    spec = build_spec(languages=("en", "fr")).model_copy(
        update={"llm_model": VoiceAgentLlmId(model)}
    )
    config = created_agent(spec)["conversation_config"]
    prompt = config["agent"]["prompt"]
    assert prompt["llm"] == model and prompt["reasoning_effort"] == "minimal"
    assert "thinking_budget" not in prompt
    french = config["language_presets"]["fr"]["overrides"]
    assert french["tts"]["model_id"] == str(FLASH_MODEL)
    assert french["turn"]["soft_timeout_config"]["message"] == "Je vérifie…"
