"""Which voice tools the agent announces before they run."""

from app.schemas.constants.assistants import AssistantToolName
from tests.channels.testbed import ChannelsTestbed
from tests.channels.voice_agent_specs import build_spec, provisioner, tool


def test_quick_lookups_behind_most_answers_need_no_words_first() -> None:
    # Forced words before the knowledge search put "one sec" before every
    # answer of a call.
    testbed = ChannelsTestbed()
    testbed.elevenlabs_transport.respond(
        "POST", r"^/v1/convai/tools$", {"id": "tool_new"}
    )
    testbed.elevenlabs_transport.respond(
        "POST", r"^/v1/convai/agents/create$", {"agent_id": "agent_1"}
    )
    names = [AssistantToolName.SEARCH_KNOWLEDGE, AssistantToolName.GET_PRICE]
    provisioner(testbed).upsert_agent(
        build_spec(tools=[tool(name, '{"type": "object"}') for name in names])
    )

    configs = [
        request.json()["tool_config"]
        for request in testbed.elevenlabs_transport.requests_to("/v1/convai/tools")
    ]
    assert [config["pre_tool_speech"] for config in configs] == ["auto", "auto"]
