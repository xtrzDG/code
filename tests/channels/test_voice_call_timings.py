"""
The timings of a finished call reach the log as one line of numbers, tool
names and the platform's opaque ids of the call and the agent (never what
was said), once, as the post-call report arrives.
"""

import json
import logging
from typing import Any

import pytest

from app.adapters.voice import elevenlabs_call_timings
from app.adapters.voice.elevenlabs_voice_webhook_adapter import (
    ElevenLabsVoiceWebhookAdapter,
)
from app.utilities.observability.log_formatting import read_line_fields
from tests.channels.channels_settings import build_settings
from tests.contracts.contract_files import load_json_fixture

TIMINGS_LINE: str = "Voice call timings"


def logged_fields(caplog: pytest.LogCaptureFixture) -> dict[str, object]:
    [line] = [r for r in caplog.records if r.getMessage() == TIMINGS_LINE]
    return read_line_fields(line)


def report_with_turn_metrics() -> dict[str, Any]:
    report: dict[str, Any] = load_json_fixture(
        "elevenlabs", "post_call_transcription.json"
    )
    items: list[dict[str, Any]] = report["data"]["transcript"]
    items[-1]["conversation_turn_metrics"] = {
        "metrics": {
            "convai_llm_service_ttfb": {"elapsed_time": 0.82},
            "convai_tts_service_ttfb": {"elapsed_time": 0.21},
            "Not A Plain Name": {"elapsed_time": 9.0},
            "no_time": {"unit": "s"},
        }
    }
    items[0]["conversation_turn_metrics"] = {
        "metrics": {"convai_llm_service_ttfb": {"elapsed_time": 1.4}}
    }
    return report


def test_a_finished_call_logs_its_tools_turns_and_longest_wait(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger=elevenlabs_call_timings.__name__)
    report = report_with_turn_metrics()

    ElevenLabsVoiceWebhookAdapter(build_settings()).log_call_timings(
        json.dumps(report).encode()
    )

    fields = logged_fields(caplog)
    assert fields["tool_results"] == 1
    assert fields["slowest_tool"] == "create_booking"
    assert fields["slowest_tool_ms"] == 410
    assert fields["max_convai_llm_service_ttfb_ms"] == 1400
    assert fields["max_convai_tts_service_ttfb_ms"] == 210
    # From the start of the caller's line (6 s) to the agent's answer (14 s).
    assert fields["longest_turn_to_answer_s"] == 8
    # The line names its call and agent, so it matches a call and a business.
    assert fields["voice_call_id"] == "conv_8401k6contract0001"
    assert fields["voice_agent_id"] == "agent_7101k6contract0000"
    # Numbers and tool names only: nothing the caller or the agent said.
    said: list[str] = [item["message"] or "" for item in report["data"]["transcript"]]
    assert not any(text and text in str(fields) for text in said)
    assert not any("Plain" in name for name in fields)


def test_other_events_and_broken_bodies_log_nothing(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger=elevenlabs_call_timings.__name__)
    adapter = ElevenLabsVoiceWebhookAdapter(build_settings())

    adapter.log_call_timings(b"not json")
    adapter.log_call_timings(json.dumps({"type": "post_call_audio"}).encode())

    assert not [r for r in caplog.records if r.getMessage() == TIMINGS_LINE]


def test_a_call_without_tools_or_answers_logs_zero_tools() -> None:
    assert elevenlabs_call_timings.tool_timings([]) == {"tool_results": 0}
    assert elevenlabs_call_timings.longest_turn_to_answer_seconds([]) is None
    assert (
        elevenlabs_call_timings.longest_turn_to_answer_seconds(
            [
                {"role": "user", "time_in_call_secs": 3},
                {"role": "agent"},
                {"role": "agent", "time_in_call_secs": 7},
                {"role": "agent", "time_in_call_secs": 9},
            ]
        )
        == 4
    )


def test_only_plain_platform_ids_reach_the_line() -> None:
    assert (
        elevenlabs_call_timings.platform_ids(
            {"conversation_id": "conv 1\nforged", "agent_id": 7}
        )
        == {}
    )


def test_measured_audio_latency_excludes_missing_times_and_silent_tool_lines() -> None:
    def turn(seconds: float) -> dict[str, object]:
        return {
            "role": "agent",
            "conversation_turn_metrics": {
                "metrics": {"convai_ttf_audio_since_silence": {"elapsed_time": seconds}}
            },
        }

    items: list[dict[str, object]] = [
        {"role": "agent", "time_in_call_secs": 0, "message": None},
        {"role": "agent", "time_in_call_secs": 1, "message": "Hello"},
        {"role": "user", "time_in_call_secs": 3},
        turn(0.7),
        turn(1.0),
        turn(1.6),
        turn(float("nan")),
        turn(-2),
    ]
    fields = elevenlabs_call_timings.audible_response_timings(items)
    assert fields == {
        "first_agent_line_s": 1,
        "speech_to_audio_turns": 3,
        "speech_to_audio_over_1s": 1,
        "speech_to_audio_p50_ms": 1000,
        "speech_to_audio_p95_ms": 1600,
    }
    assert elevenlabs_call_timings.audible_response_timings([]) == {
        "speech_to_audio_turns": 0
    }


def test_missing_greeting_offset_is_not_filled_from_a_later_answer() -> None:
    fields = elevenlabs_call_timings.audible_response_timings(
        [
            {"role": "agent", "message": "Welcome"},
            {"role": "agent", "message": "What time?", "time_in_call_secs": 7},
        ]
    )
    assert "first_agent_line_s" not in fields
