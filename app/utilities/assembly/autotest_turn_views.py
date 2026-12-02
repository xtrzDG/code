"""
What the AI customer and the judge of an autotest see besides the reply
texts (concept section 11): the business-local date and time a play starts
at, the same lines the assistant's context gives it, so "tomorrow" names one
day to all three; the options a reply offers to tap, as a channel shows
them under it; and, for the judge, the tools each reply called with their
results, shortened, so "it came from a tool result" can be checked. The
evaluation harness shows none of this, so its recorded requests stay the
same. A conversation another model graded in the judge model's place ends
with a line naming that model by its role, never by its id: owners read the
line, and model ids are for platform admins (the warning logged names them).
"""

from datetime import datetime

from app.schemas.constants.assistants import AssistantToolName
from app.schemas.domain.reply_choices import ReplyChoices
from app.schemas.dto.conversation_feed.conversation_views import ToolCallView
from app.schemas.dto.conversations import AssistantReply
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.schemas.typings.conversations.strings import MessageText
from app.utilities.conversations.turn_context import (
    describe_local_now,
    describe_next_days,
)

# A tool's input or result longer than this is cut for the judge. Room for
# every free time an availability check returns (up to five, about 200
# characters each, a stay's nightly prices more), which come before the
# services it lists: a time cut off would read as one the assistant made up.
TOOL_TEXT_LIMIT: int = 3000
ELLIPSIS: str = "…"
OPTION_SEPARATOR: str = " | "
# How the judge's transcript begins when each reply's tools and options
# follow it.
JUDGE_TRANSCRIPT_HEADER: str = (
    "Transcript (in brackets under an assistant reply: the tools it called, "
    "with their input and result shortened, and the options it offered to "
    "tap; the customer saw only the reply and its options; the notes may "
    "name a tool but not copy its raw input, result or ids):"
)
# The last line of a conversation another model graded instead of the judge
# model (the judge model declined to read it, or its provider failed): the
# assistant's own chat model, asked in its place, or the fallback model
# (LLM_FALLBACK_MODEL_ID) the call was rerun on.
STAND_IN_JUDGE_TEXT: str = (
    "(Graded by the assistant's own chat model instead of the judge model, "
    "which declined or could not answer.)"
)
FALLBACK_JUDGE_TEXT: str = (
    "(Graded by the platform's fallback model instead of the judge model, "
    "which declined or could not answer.)"
)


def describe_customer_today(local_now: datetime) -> str:
    """
    Today as the AI customer knows it when its conversation starts: "It is
    now Thursday 2026-10-01 14:05 at the business; the next days are Fri
    2026-10-02, ...".
    """

    return (
        f"It is now {describe_local_now(local_now)} at the business; the next "
        f"days are {describe_next_days(local_now)}."
    )


def describe_judged_day(local_now: datetime) -> str:
    """
    The date the judge reads a conversation against: the date and next days
    the assistant's context line gave it when the conversation started (the
    line comes with every message), so a day it worked out from them
    ("tomorrow") can be checked and is not taken for an invented one.
    """

    return (
        "Local time at the business when the conversation started: "
        f"{describe_local_now(local_now)}. Next days: "
        f"{describe_next_days(local_now)}. The assistant is told the local "
        "date and time with every message, so a day it worked out from them "
        '(such as "tomorrow") is not invented.'
    )


def describe_options(choices: ReplyChoices) -> str:
    """
    The options under a reply as the AI customer sees them: "(Buttons under
    the message; tapping one sends its text: 18:00 | 20:00)".
    """

    return (
        "(Buttons under the message; tapping one sends its text: "
        f"{join_options(choices)})"
    )


def describe_reply_details(reply: AssistantReply) -> list[str]:
    """
    What the judge reads under an assistant reply: each tool it called with
    its input and result, shortened, and the options it offered (the tool
    that offers them, offer_choices, shows as those options).
    """

    lines: list[str] = [
        describe_tool_call(call)
        for call in reply.tool_calls
        if call.tool_name is not AssistantToolName.OFFER_CHOICES
    ]
    if reply.choices is not None:
        lines.append(f"  [options offered: {join_options(reply.choices)}]")

    return lines


def describe_tool_call(call: ToolCallView) -> str:
    """One tool call for the judge: "  [tool <name>: <input> -> <result>]"."""

    failed: str = " (failed)" if call.is_error else ""
    return (
        f"  [tool {call.tool_name.value}{failed}: "
        f"{shorten_tool_text(call.input_json)} -> "
        f"{shorten_tool_text(call.result_json)}]"
    )


def describe_stand_in_judge(
    model_id: LlmModelId, chat_model_id: LlmModelId
) -> MessageText:
    """
    The transcript line naming by its role the model (`model_id`) that graded
    instead of the judge model: the chat model, else the fallback model.
    """

    return MessageText(
        STAND_IN_JUDGE_TEXT if model_id == chat_model_id else FALLBACK_JUDGE_TEXT
    )


def join_options(choices: ReplyChoices) -> str:
    return OPTION_SEPARATOR.join(str(option) for option in choices.options)


def shorten_tool_text(text: str | None) -> str:
    """A tool's input or result on one line, cut at TOOL_TEXT_LIMIT characters."""

    if text is None:
        return "(none)"

    one_line: str = " ".join(text.split())
    if len(one_line) <= TOOL_TEXT_LIMIT:
        return one_line

    return one_line[: TOOL_TEXT_LIMIT - 1].rstrip() + ELLIPSIS
