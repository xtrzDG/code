"""
The timings of a finished call, from ElevenLabs' post-call report, as one
log line: how long its tools took at the platform (`tool_latency_secs`),
the slowest of the per-turn measurements ElevenLabs keeps
(`conversation_turn_metrics`: the model's and the voice's time to the
first word and the like) and the longest gap between the caller's line
and the agent's answer. Numbers and tool names only, never what was said:
the platform keeps its own copy of a call no longer than its backstop, so
this line is what shows later where a pause came from.
"""

import logging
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


def log_transcript_timings(items: list[JsonObject]) -> None:
    """One line with the timings of the call whose transcript is `items`."""

    fields: dict[str, int | str] = {}
    fields.update(tool_timings(items))
    fields.update(turn_metric_maxima(items))
    gap: int | None = longest_answer_gap_seconds(items)
    if gap is not None:
        fields["longest_answer_gap_s"] = gap

    LOGGER.info("Voice call timings", extra=log_fields(**fields))


def tool_timings(items: list[JsonObject]) -> dict[str, int | str]:
    """How many tool results the call had, and the slowest one."""

    latencies: list[tuple[int, str]] = []
    for item in items:
        for result in read_objects(item, "tool_results"):
            seconds: float | None = read_number(result, "tool_latency_secs")
            name: str | None = read_text(result, "tool_name")
            if seconds is not None and name is not None:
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
            if seconds is None or not METRIC_NAME_PATTERN.match(name):
                continue

            field: str = f"max_{name}_ms"
            value: int = round(seconds * MILLISECONDS_PER_SECOND)
            maxima[field] = max(value, maxima.get(field, 0))

    return maxima


def longest_answer_gap_seconds(items: list[JsonObject]) -> int | None:
    """
    The longest wait, in whole seconds into the call, from a line of the
    caller to the agent's next line; None without such a pair.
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
