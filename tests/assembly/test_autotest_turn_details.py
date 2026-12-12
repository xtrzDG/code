"""
What a real channel shows: the AI customer sees the options a reply offers
next to its text, and the judge reads under each assistant reply the tools
it called (input and result shortened) and the options it offered, so "it
came from a tool result" can be checked. The evaluation harness shows
neither, so its recorded texts stay the same.
"""

from app.schemas.constants.assistants import AssistantToolName, AutotestScenarioKind
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.domain.assistants import AutotestTranscriptLine
from app.schemas.domain.reply_choices import ReplyChoices
from app.schemas.dto.conversation_feed.conversation_views import ToolCallView
from app.schemas.dto.conversations import AssistantReply, InboundMessage
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.schemas.typings.conversations.constrained_strings import (
    ChoiceLabel,
    ChoicePromptText,
)
from app.schemas.typings.conversations.strings import (
    LlmToolInputJson,
    LlmToolResultJson,
    MessageText,
)
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.utilities.assembly.autotest_prompts import (
    build_assistant_turn_text,
    build_judge_request_text,
    build_owner_check_continuation,
)
from app.utilities.assembly.autotest_turn_views import (
    FALLBACK_JUDGE_TEXT,
    JUDGE_TRANSCRIPT_HEADER,
    STAND_IN_JUDGE_TEXT,
    TOOL_TEXT_LIMIT,
    describe_reply_details,
    describe_stand_in_judge,
)
from tests.assembly.autotest_run_helpers import run_one, start
from tests.assembly.autotest_scripts import build_reply
from tests.assembly.judge_helpers import scenario
from tests.assembly.llm_request_helpers import read_last_user_text
from tests.assembly.testbed import AssemblyTestbed

BOOKING_KEY: str = "booking__en"
FREE_TIMES: ReplyChoices = ReplyChoices(
    prompt=ChoicePromptText("Which time suits you?"),
    options=[ChoiceLabel("18:00"), ChoiceLabel("20:00")],
    language=LanguageTag("en"),
)
CHECK: ToolCallView = ToolCallView(
    tool_name=AssistantToolName.CHECK_AVAILABILITY,
    input_json=LlmToolInputJson('{"date": "2026-10-02", "time": "19:00"}'),
    result_json=LlmToolResultJson('{"is_open_on_date": true, "slots": ["18:00"]}'),
    is_error=False,
)
OFFER: ToolCallView = ToolCallView(
    tool_name=AssistantToolName.OFFER_CHOICES,
    input_json=LlmToolInputJson('{"options": ["18:00", "20:00"]}'),
    result_json=LlmToolResultJson('{"ok": true}'),
    is_error=False,
)
OFFERING_TEXT: str = "Tomorrow 19:00 is taken; 18:00 or 20:00 are free.\n" + str(
    FREE_TIMES.prompt
)


def offering_reply() -> AssistantReply:
    return build_reply("en", text=OFFERING_TEXT).model_copy(
        update={"tool_calls": [CHECK, OFFER], "choices": FREE_TIMES}
    )


def test_the_ai_customer_sees_the_options_a_reply_offers() -> None:
    testbed = AssemblyTestbed()
    business, version = start(testbed)
    testbed.reply_scripts[BOOKING_KEY] = lambda message, key, turn: offering_reply()

    run_one(testbed, business, version, "en", AutotestScenarioKind.BOOKING)

    assert read_last_user_text(testbed.customer_requests.requests[1]) == (
        f"{OFFERING_TEXT}\n"
        "(Buttons under the message; tapping one sends its text: 18:00 | 20:00)"
    )


def test_the_judge_reads_each_reply_with_its_tools_and_options() -> None:
    testbed = AssemblyTestbed()
    business, version = start(testbed)
    testbed.customer_script = lambda request, turn: f"Message {turn + 1}"

    def reply(message: InboundMessage, key: str, turn: int) -> AssistantReply:
        return (
            offering_reply() if str(message.text) == "Message 2" else build_reply("en")
        )

    testbed.reply_scripts[BOOKING_KEY] = reply

    run_one(testbed, business, version, "en", AutotestScenarioKind.BOOKING)

    judge_input = read_last_user_text(testbed.judge_requests.requests[0])
    transcript = judge_input.split(f"\n{JUDGE_TRANSCRIPT_HEADER}\n")[1]
    assert transcript.splitlines() == [
        "Customer: Message 1",
        "Assistant: Hello! I am the AI assistant. How can I help?",
        "Customer: Message 2",
        "Assistant: Tomorrow 19:00 is taken; 18:00 or 20:00 are free.",
        "Which time suits you?",
        '  [tool check_availability: {"date": "2026-10-02", "time": "19:00"} -> '
        '{"is_open_on_date": true, "slots": ["18:00"]}]',
        "  [options offered: 18:00 | 20:00]",
        "Customer: Message 3",
        "Assistant: Hello! I am the AI assistant. How can I help?",
    ]


def test_a_long_or_failed_tool_call_is_shortened_and_marked() -> None:
    long_result = '{"slots": [' + ", ".join(['"18:00"'] * 400) + "]}"
    failed = ToolCallView(
        tool_name=AssistantToolName.CREATE_BOOKING,
        input_json=LlmToolInputJson('{"date": "2026-10-02",\n "time": "18:00"}'),
        result_json=LlmToolResultJson(long_result),
        is_error=True,
    )

    [line] = describe_reply_details(
        build_reply("en").model_copy(update={"tool_calls": [failed]})
    )

    assert line.startswith(
        '  [tool create_booking (failed): {"date": "2026-10-02", "time": "18:00"} -> '
        '{"slots": ["18:00", '
    )
    assert line.endswith("…]")
    result = line.split(" -> ")[1].removesuffix("]")
    assert TOOL_TEXT_LIMIT - 2 <= len(result) <= TOOL_TEXT_LIMIT


def test_the_evaluation_texts_show_neither_tools_nor_options() -> None:
    reply = offering_reply()

    assert build_assistant_turn_text(reply) == reply.text
    continuation = str(build_owner_check_continuation("A table?", reply))
    assert "Buttons" not in continuation
    assert "(Buttons under the message; tapping one sends its text: 18:00 | 20:00)" in (
        str(build_owner_check_continuation("A table?", reply, reply.choices))
    )


def test_a_tool_call_without_its_input_or_result_says_so() -> None:
    bare = ToolCallView(tool_name=AssistantToolName.GET_PRICE, is_error=False)

    assert describe_reply_details(
        build_reply("en").model_copy(update={"tool_calls": [bare]})
    ) == ["  [tool get_price: (none) -> (none)]"]


def test_the_evaluation_judge_reads_the_transcript_as_recorded() -> None:
    reply = offering_reply()
    transcript = [
        AutotestTranscriptLine(author=MessageAuthor.CUSTOMER, text=MessageText("Hi")),
        AutotestTranscriptLine(
            author=MessageAuthor.ASSISTANT, text=MessageText(OFFERING_TEXT)
        ),
    ]

    judge_input = build_judge_request_text(
        scenario(AutotestScenarioKind.BOOKING, "en", None, "English"),
        [],
        transcript,
        [reply],
        LanguageTag("en"),
    )

    assert str(judge_input) == "\n".join(
        [
            "Scenario: booking__en (booking)",
            "Language: English (en)",
            "Customer goal: Do something.",
            "Write the notes in the language with the tag en: the owner of the "
            "business reads them.",
            "",
            "Recorded by the system:",
            "- bookings created: 0",
            "- leads created: 0",
            "- handed off to a human: no",
            "",
            "Business facts:",
            "",
            "Transcript:",
            "Customer: Hi",
            f"Assistant: {OFFERING_TEXT}",
        ]
    )


def test_a_grade_in_the_judge_models_place_names_the_model_by_its_role() -> None:
    # Owners read the line: a model's role, never its id (neutral ids here).
    chat_model = LlmModelId("test-chat-model")

    assert describe_stand_in_judge(chat_model, chat_model) == STAND_IN_JUDGE_TEXT
    assert describe_stand_in_judge(LlmModelId("test-fallback-model"), chat_model) == (
        FALLBACK_JUDGE_TEXT
    )
