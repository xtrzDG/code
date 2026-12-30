"""
The timings of a finished call, from ElevenLabs' post-call report, as one
log line: how long its tools took at the platform (`tool_latency_secs`),
the slowest of the per-turn measurements ElevenLabs keeps
(`conversation_turn_metrics`: the model's and the voice's time to the
first word and the like) and the longest time from the start of a
caller's line to the start of the agent's answer (the caller's own
speaking time included: use the platform's end-of-speech to first-audio metric
when it is present). The line carries the platform's opaque ids of the call
and the agent, so it can be matched to a call and a business; otherwise
numbers and tool names only, never what was said: the platform keeps its
own copy of a call no longer than its backstop, so this line is what
shows later where a pause came from.
"""

import logging
import math
import re

from app.utilities.channels.json_values import (
    JsonObject,
    read_integer,
    read_number,
    read_object,
    read_objects,
    read_text,
)
from app.utilities.observability.log_formatting import log_fields

LOGGER: logging.Logger = logging.getLogger(__name__)
MILLISECONDS_PER_SECOND: int = 1000
# A measurement's name becomes a log field only when it is a plain name.
METRIC_NAME_PATTERN: re.Pattern[str] = re.compile(r"^[a-z0-9_]{1,40}$")
# The platform's call and agent ids are logged only when they look like ids.
PLATFORM_ID_PATTERN: re.Pattern[str] = re.compile(r"^[A-Za-z0-9_-]{1,80}$")
# The report's keys of those ids and the log fields they become.
ID_FIELDS: dict[str, str] = {
    "conversation_id": "voice_call_id",
    "agent_id": "voice_agent_id",
}


def log_transcript_timings(data: JsonObject) -> None:
    """One line with the timings of the call whose report's data is `data`."""

    items: list[JsonObject] = read_objects(data, "transcript")
    fields: dict[str, int | str] = platform_ids(data)
    fields.update(tool_timings(items))
    fields.update(turn_metric_maxima(items))
    fields.update(audible_response_timings(items))
    turn_to_answer: int | None = longest_turn_to_answer_seconds(items)
    if turn_to_answer is not None:
        fields["longest_turn_to_answer_s"] = turn_to_answer

    LOGGER.info("Voice call timings", extra=log_fields(**fields))


def platform_ids(data: JsonObject) -> dict[str, int | str]:
    """The platform's opaque ids of the call and its agent (not personal data)."""

    ids: dict[str, int | str] = {}
    for key, field in ID_FIELDS.items():
        value: str | None = read_text(data, key)
        if value is not None and PLATFORM_ID_PATTERN.match(value):
            ids[field] = value

    return ids


def tool_timings(items: list[JsonObject]) -> dict[str, int | str]:
    """How many tool results the call had, and the slowest one."""

    latencies: list[tuple[int, str]] = []
    for item in items:
        for result in read_objects(item, "tool_results"):
            seconds: float | None = read_number(result, "tool_latency_secs")
            name: str | None = read_text(result, "tool_name")
            if (
                seconds is not None
                and math.isfinite(seconds)
                and seconds >= 0
                and name is not None
            ):
                latencies.append((round(seconds * MILLISECONDS_PER_SECOND), name))

    if not latencies:
        return {"tool_results": 0}

    slowest_ms, slowest_name = max(latencies)
    return {
        "tool_results": len(latencies),
        "slowest_tool": slowest_name,
        "slowest_tool_ms": slowest_ms,
    }


def turn_metric_maxima(items: list[JsonObject]) -> dict[str, int]:
    """The largest value of every per-turn measurement, in milliseconds."""

    maxima: dict[str, int] = {}
    for item in items:
        turn_metrics: JsonObject = read_object(item, "conversation_turn_metrics") or {}
        metrics: JsonObject = read_object(turn_metrics, "metrics") or {}
        for name in metrics:
            record: JsonObject = read_object(metrics, name) or {}
            seconds: float | None = read_number(record, "elapsed_time")
            if (
                seconds is None
                or not math.isfinite(seconds)
                or seconds < 0
                or not METRIC_NAME_PATTERN.fullmatch(name)
            ):
                continue

            field: str = f"max_{name}_ms"
            value: int = round(seconds * MILLISECONDS_PER_SECOND)
            maxima[field] = max(value, maxima.get(field, 0))

    return maxima


def audible_response_timings(items: list[JsonObject]) -> dict[str, int]:
    """Provider-observed end of speech to first agent audio, in milliseconds.

    Timeout turns may omit the measurement. Never substitute an LLM timestamp
    or the start of a caller's transcript for the end of their speech.
    """
    delays: list[float] = []
    fields: dict[str, int] = {}
    saw_spoken_line = False
    for item in items:
        if read_text(item, "role") != "agent":
            continue
        offset = read_integer(item, "time_in_call_secs")
        if not saw_spoken_line and read_text(item, "message"):
            saw_spoken_line = True
            if offset is not None and offset >= 0:
                fields["first_agent_line_s"] = offset
        metrics = (
            read_object(read_object(item, "conversation_turn_metrics") or {}, "metrics")
            or {}
        )
        metric = read_object(metrics, "convai_ttf_audio_since_silence") or {}
        seconds = read_number(metric, "elapsed_time")
        if seconds is not None and math.isfinite(seconds) and seconds >= 0:
            delays.append(seconds)
    fields["speech_to_audio_turns"] = len(delays)
    if delays:
        delays.sort()
        fields["speech_to_audio_p50_ms"] = round(
            delays[math.ceil(0.50 * len(delays)) - 1] * 1000
        )
        fields["speech_to_audio_p95_ms"] = round(
            delays[math.ceil(0.95 * len(delays)) - 1] * 1000
        )
        fields["speech_to_audio_over_1s"] = sum(delay > 1 for delay in delays)
    return fields


def longest_turn_to_answer_seconds(items: list[JsonObject]) -> int | None:
    """
    The longest time, in whole seconds, from the start of a line of the
    caller to the start of the agent's next line (the caller's own speech
    included); None without such a pair.
    """

    longest: int | None = None
    caller_said_at: int | None = None
    for item in items:
        offset: int | None = read_integer(item, "time_in_call_secs")
        role: str | None = read_text(item, "role")
        if offset is None:
            continue

        if role == "user":
            caller_said_at = offset
        elif role == "agent" and caller_said_at is not None:
            gap: int = max(offset - caller_said_at, 0)
            longest = gap if longest is None else max(longest, gap)
            caller_said_at = None

    return longest
