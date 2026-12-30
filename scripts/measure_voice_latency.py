"""Measure local call initiation and the first availability tool on synthetic data."""

import json
from statistics import median, quantiles
from time import perf_counter_ns

from app.schemas.constants.assistants import AssistantToolName
from tests.brain.brain_world import build_world
from tests.brain.scripted_turns import scripted
from tests.brain.test_voice_tool_calls import AVAILABILITY_INPUT, voice_call
from tests.channels.voice_setup import (
    ASSISTANT_LINE,
    CALLER,
    build_voice_setup,
    tool_secret,
)


def measure() -> dict[str, dict[str, float]]:
    initiation: list[float] = []
    first_tool: list[float] = []
    setup = build_voice_setup()
    headers = {
        "X-Assistant-Business-Id": str(setup.business.id),
        "X-Assistant-Tool-Secret": tool_secret(setup.business.id),
    }
    with setup.testbed.build_http_client() as client:
        for index in range(32):
            world = build_world(scripted())
            start = perf_counter_ns()
            response = client.post(
                "/v1/voice/webhooks/conversation-initiation",
                headers=headers,
                json={
                    "caller_id": CALLER,
                    "agent_id": "agent_1",
                    "called_number": ASSISTANT_LINE,
                },
            )
            greeting_returned = perf_counter_ns()
            response.raise_for_status()
            if not response.json()["conversation_config_override"]["agent"][
                "first_message"
            ]:
                raise RuntimeError("The synthetic call received no greeting.")
            start_tool = perf_counter_ns()
            slots, failed = voice_call(
                world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT
            )
            tool_returned = perf_counter_ns()
            if failed or not slots:
                raise RuntimeError("The synthetic availability lookup failed.")
            if index:  # Drop the warm-up sample; each tool starts a fresh call.
                initiation.append((greeting_returned - start) / 1e6)
                first_tool.append((tool_returned - start_tool) / 1e6)
    return {
        name: {
            "p50_ms": round(median(values), 3),
            "p95_ms": round(quantiles(values, n=20, method="inclusive")[18], 3),
        }
        for name, values in (
            ("init_http", initiation),
            ("first_availability_tool", first_tool),
        )
    }


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
