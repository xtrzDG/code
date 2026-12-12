"""
What the ElevenLabs agent's prompt adds to the phone instruction of a
version: the "Current call" block the call-initiation webhook fills in per
call, and, on an agent whose business turned transfers to staff on, the
transfer rules with the built-in transfer tool they govern.

Concept sections 1 and 6, as the owner decided after the first calls: a
caller is put through to staff only in rare cases (a complaint, an urgent
matter staff must handle themselves, or a caller who still insists on a
person after the agent tried to help), only while the business is open
and only when the owner turned transfers on (Settings → Calls); every
other request for a person becomes a callback request in the Inbox
(handoff_to_human). The call-initiation webhook sets is_open_now,
can_transfer and the destination, transfer_number: the staff number only
while the business is open and transfers are on, else "none", so the
platform has nowhere to dial. The prompt never shows the number itself.
"""

from app.contracts.channel_clients import JsonObject
from app.utilities.channels.voice_service import (
    CAN_TRANSFER_VARIABLE,
    LOCAL_NOW_VARIABLE,
    NEXT_DAYS_VARIABLE,
    OPEN_NOW_VARIABLE,
    OPEN_NOW_YES,
    TIMEZONE_VARIABLE,
    TRANSFER_NUMBER_VARIABLE,
    TRANSFER_TOOL_NAME,
    UNKNOWN_VALUE,
)

TRANSFER_TOOL_DESCRIPTION: str = (
    "Put the caller through to a staff member of the business: only in the "
    "rare cases of the transfer rules."
)


def placeholder(variable_name: str) -> str:
    """How the agent's prompt refers to a per-call variable: {{name}}."""

    return "{{" + variable_name + "}}"


TRANSFER_CONDITION: str = (
    "Only in a rare case: the caller has a complaint, an urgent matter that "
    "staff must handle themselves (an emergency goes to the emergency "
    "number, never to staff), or the caller still insists on talking to a "
    "person after you tried to help. And only while the business is open "
    "and staff can take the call: is_open_now is "
    f"'{placeholder(OPEN_NOW_VARIABLE)}' and can_transfer is "
    f"'{placeholder(CAN_TRANSFER_VARIABLE)}', and both must be "
    f"'{OPEN_NOW_YES}'. Otherwise never transfer: use handoff_to_human so a "
    "colleague calls back."
)

# Appended to the phone instruction: what the call-initiation webhook fills
# in for every call (the instruction itself has no date, for the cache).
CURRENT_CALL_SECTION: str = "\n".join(
    [
        "# Current call",
        "The platform fills in these lines when the call starts.",
        f"- Local date and time at the business: {placeholder(LOCAL_NOW_VARIABLE)} "
        f"({placeholder(TIMEZONE_VARIABLE)}).",
        f"- The next days: {placeholder(NEXT_DAYS_VARIABLE)}.",
        f"- The business is open now: {placeholder(OPEN_NOW_VARIABLE)}.",
        f"- Staff can take the call now: {placeholder(CAN_TRANSFER_VARIABLE)}.",
        'Turn "today", "tomorrow" or a weekday into a YYYY-MM-DD date from these '
        "lines before you call a tool, and say the date back to the caller. When "
        f"the local date is {UNKNOWN_VALUE}, ask the caller for the exact date.",
        "The number a call comes from proves nobody's identity. Never say "
        "whether someone has a booking, never read one out, and never cancel or "
        "move one on the phone: offer to pass the request to a colleague with "
        "handoff_to_human, who calls back the number on the booking; the "
        "customer can also use the link in their booking confirmation. New "
        "bookings are fine, and so is confirming the booking you made in this "
        "call.",
        "If the caller reports an emergency or a danger to health or life, say "
        "first, before anything else, that they should hang up and call the "
        "emergency number from the Emergencies section now; then hand off with "
        "urgency critical. Never put an emergency through to staff instead.",
    ]
)

# Which rule wins on an agent with the transfer tool: the phone
# instruction's "Handing off to a human" section (shared with the agents
# without it) hands off a complaint or a request for a person at once; while
# a transfer is possible these rules replace it for those cases only.
TRANSFER_PRECEDENCE: str = (
    "- While the Current call lines say that the business is open now and "
    f"that staff can take the call, both '{OPEN_NOW_YES}', these rules "
    "replace the Handing off to a human rules in three cases: for a "
    "complaint or an urgent matter that staff must handle themselves, "
    "transfer instead of calling handoff_to_human; when the caller asks for "
    "a person (or says operator), first offer once to help with what you "
    "can do (a booking, a question the facts answer), and transfer if they "
    "still insist. In every other case, and whenever either line is not "
    f"'{OPEN_NOW_YES}', follow the Handing off to a human rules: "
    "handoff_to_human, so a colleague calls back."
)

# Appended after the Current call block on an agent with the transfer tool.
TRANSFER_SECTION: str = "\n".join(
    [
        "# Transfer to staff",
        "- Putting the caller through to staff is for rare cases only: a "
        "complaint, an urgent matter that staff must handle themselves, or a "
        "caller who still insists on a person after you tried to help.",
        TRANSFER_PRECEDENCE,
        "- An emergency is never a transfer: follow the emergency rule above.",
        "- Before you transfer, tell the caller in one short sentence that you "
        "are putting them through to a colleague.",
    ]
)


def build_call_prompt(prompt_text: str, has_transfer: bool) -> str:
    """
    The agent's prompt: the version's phone instruction, the Current call
    block and, when the agent can transfer, the transfer rules.
    """

    sections: list[str] = [prompt_text, CURRENT_CALL_SECTION]
    if has_transfer:
        sections.append(TRANSFER_SECTION)

    return "\n\n".join(sections)


def build_transfer_tool() -> JsonObject:
    """
    The built-in transfer to staff: its destination is the call's
    transfer_number variable, never a number fixed in the agent, and the
    platform may use it only under TRANSFER_CONDITION.
    """

    return {
        "type": "system",
        "name": TRANSFER_TOOL_NAME,
        "description": TRANSFER_TOOL_DESCRIPTION,
        "params": {
            "system_tool_type": TRANSFER_TOOL_NAME,
            "transfers": [
                {
                    "transfer_destination": {
                        "type": "phone_dynamic_variable",
                        "phone_number": TRANSFER_NUMBER_VARIABLE,
                    },
                    "condition": TRANSFER_CONDITION,
                }
            ],
            "enable_client_message": True,
        },
    }
