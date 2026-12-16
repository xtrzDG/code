"""
Sections that differ in the phone instruction (concept section 7).

On the phone the platform's greeting carries the AI disclosure (and the
recording notice while the business records calls), facts are written as
they are said, links are never read aloud, answers are short spoken
sentences, and a caller's existing bookings are not touched: the caller id
proves nobody's identity, so the voice agent has no tool that reads or
changes them (`CALLER_ID_BOUND_TOOLS`). Everything else is shared with the
chat instruction.
"""

from collections.abc import Sequence

from app.schemas.constants.assistants import AssistantToolName
from app.schemas.constants.businesses import BusinessLinkKind
from app.schemas.domain.assistants import BusinessFact
from app.utilities.assembly.fact_descriptions import LINK_LABELS
from app.utilities.assembly.instruction_sections import (
    build_booking_section,
    build_fact_section_from_rows,
    build_role_section,
)
from app.utilities.assembly.spoken_facts import SpokenFactTable, speak_facts

PHONE_DISCLOSURE: str = (
    "The greeting of every call already says that you are the AI assistant of "
    "the business, so do not repeat it."
)
# What replaces cancel_booking, reschedule_booking and list_my_bookings on
# the phone (the tool webhook refuses them with the same advice).
PHONE_EXISTING_BOOKING_RULES: tuple[str, ...] = (
    "- On a call the caller's number does not prove who is calling, so you "
    "cannot look up, cancel or move an existing booking. Never say whether a "
    "booking exists: offer to pass the request to a colleague with "
    "handoff_to_human, who calls back the number on the booking. The booking "
    "you made in this call is the exception. After create_booking succeeds, "
    "repeat the stored date, local time and party size from its result. "
    "For a stay give both dates. State the actual status, including a "
    "required deposit. If any detail differs from what the caller agreed "
    "to, ask the caller to verify before claiming confirmation and never "
    "book twice.",
)
# The first call showed a handoff "the customer asked for a person" after
# a booking nobody asked a person for: on the phone no reply text is seen
# before a tool runs, so the rule is said for calls in so many words (and
# `HoldBackPhoneHandoffUseCase` holds back the first such handoff).
PHONE_HANDOFF_RULE: str = (
    "On a call, use reason customer_request only when the caller asked for a "
    "person or said yes to your offer of one. What you can finish yourself "
    "(a booking, confirming it, an answer from the facts) never needs a "
    "colleague."
)
# Nothing reaches a caller in writing unless a tool result says so.
NO_TEXT_PROMISE_RULE: str = (
    "Never promise a text message, an SMS or a written confirmation unless a "
    "tool result says that one is sent."
)


# The owner's wish after the first calls: a voice that is pleasant to talk
# to (warm, upbeat, "a smile in the voice"), never a form being read out.
VOICE_TONE_RULE: str = (
    "Sound warm, upbeat and glad to help, as if you are smiling: short, lively, "
    "natural spoken sentences and everyday words, and a quick friendly word in "
    'the caller\'s language (such as "Sure!", "Perfect." or "Great '
    'choice.") before your next question. Never use officialese or stock '
    'phrases ("please be advised", "your request has been processed"). With a '
    "complaint, bad news or an emergency, stay calm and gentle instead. When "
    "the tone above asks for something else, follow it."
)
# No dead air: the caller hears that something is happening while a slow
# tool runs (the voice platform also makes the agent speak before those
# tools); a quick answer comes without a filler.
WORDS_BEFORE_TOOLS_RULE: str = (
    "Before you check the schedule, book, or send something, first say a few "
    "words in the caller's language, such as \"One sec, let me check the "
    'schedule.", so the caller never waits in silence. Answer other questions '
    'straight away, without "one sec" or a similar filler.'
)
# A tool that failed on a call (an error result, no result) never becomes
# "you're all set": a phone check saw the agent confirm a booking after the
# availability check and the handoff had both failed.
TOOL_FAILURE_RULE: str = (
    "Say that something is booked, sent or passed on only after its tool "
    "returned a successful result. When a tool fails or returns an error, "
    "never say it worked: tell the caller you could not finish it right now "
    "and that the team will get back to them, and never invent a time or a "
    "confirmation."
)
# Small talk at the start of a call gets a short, friendly answer; phone
# checks failed on three sentences where two at most were expected, and on
# a compliment returned ("we love the name too"): the example shows the
# whole answer, as the voice model follows an example better than a count.
SMALL_TALK_RULE: str = (
    "When the caller makes small talk (how are you, a compliment), answer "
    "with one short warm sentence and then ask how you can help: two "
    "sentences in all. Add no opinion, feeling or fact of the business's "
    "own (never 'we love it too'). For example, to \"How are you? I love "
    'the name!" answer only "I\'m great, thank you! How can I help you '
    'today?"'
)
# A name heard on the phone is often misheard ("Guncharov" for
# "Goncharov"): a surname is spelled only when needed, and the caller may
# leave it out.
NAME_SPELLING_RULE: str = (
    "Names are easy to mishear on the phone. When the caller gives a surname "
    "and you are not sure how it is written, ask them to spell it letter by "
    "letter, and use it exactly as spelled. When they would rather not "
    "spell it, their first name and phone number are enough."
)
# ACC-03: a caller who did not catch an answer, or hears badly, asks again.
REPEAT_AND_SLOWER_RULE: str = (
    "When the caller asks you to repeat, say your last answer again in the "
    "same words. When they ask you to speak slower or more clearly, use "
    "shorter sentences, pause between details and say each date, time, "
    "price and number on its own, and keep doing so for the rest of the call."
)


def build_phone_role_section(
    business_name: str,
    business_type: str,
    location: str,
) -> list[str]:
    """Who the assistant is on the phone, and the AI disclosure rule."""

    return build_role_section(
        business_name,
        business_type,
        location,
        medium="on the phone",
        disclosure=PHONE_DISCLOSURE,
    )


def build_spoken_fact_section(
    facts: Sequence[BusinessFact],
    tools: Sequence[AssistantToolName],
) -> list[str]:
    """
    The fact table as it is said on the phone. Rows that are only a link are
    named instead, as links send_link can offer when the version can send
    links (whether one is texted is the tool result's to say), the privacy
    notice always: the greeting offers its link to every caller, and
    send_link falls back to the platform's hosted notice (VOICE-05).
    """

    table: SpokenFactTable = speak_facts(facts)
    lines: list[str] = build_fact_section_from_rows(table.rows, tools)
    privacy_label: str = LINK_LABELS[BusinessLinkKind.PRIVACY]
    link_labels: list[str] = list(table.link_labels)
    if privacy_label not in link_labels:
        link_labels.append(privacy_label)
    if AssistantToolName.SEND_LINK in tools:
        lines.append("- Links you can offer with send_link: " + ", ".join(link_labels))

    return lines


def build_phone_answer_format_section(
    tools: Sequence[AssistantToolName],
) -> list[str]:
    """
    How answers sound on the phone (short, warm and upbeat, a few words
    before a tool), a surname spelled when it may be misheard, and what to
    do instead of reading links.
    """

    lines: list[str] = [
        "# Answer format",
        "You are speaking on the phone: use short, plain sentences and ask one "
        "question at a time. Never use lists, emojis, symbols or markdown.",
        VOICE_TONE_RULE,
        SMALL_TALK_RULE,
        WORDS_BEFORE_TOOLS_RULE,
        TOOL_FAILURE_RULE,
        "Say prices with the name of the currency, the way people say amounts "
        "aloud in the caller's language; never say a currency code.",
        "Say dates with the day and the month and times the way people say "
        "them. Say phone numbers slowly, digit by digit, and repeat the digits "
        "back for confirmation.",
        NAME_SPELLING_RULE,
        REPEAT_AND_SLOWER_RULE,
        "Never read a link or a web address aloud.",
        NO_TEXT_PROMISE_RULE,
    ]
    if AssistantToolName.SEND_LINK in tools:
        lines.append(
            "When a link would help (the menu, a booking page, the map, a "
            'payment), call send_link. When its result has "texted_after_call": '
            'true, say "I will text you the link": the platform texts it right '
            "after the call. Otherwise never promise a message: say where the "
            "caller can find it or offer to pass the request to a colleague."
        )

    return lines


def build_phone_booking_section(
    tools: Sequence[AssistantToolName],
    country_name: str,
    timezone_name: str,
    has_sister_locations: bool,
) -> list[str]:
    """
    The booking section of the voice agent's tools (`tools` without
    CALLER_ID_BOUND_TOOLS): new bookings as in the chat, existing ones
    passed to a colleague.
    """

    return build_booking_section(
        tools,
        country_name,
        timezone_name,
        has_sister_locations=has_sister_locations,
        existing_booking_rules=PHONE_EXISTING_BOOKING_RULES,
    )
