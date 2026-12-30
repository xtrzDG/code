"""A web chat may display an exact disclosure once while retaining both messages."""

import json
from typing import TypedDict, cast

import pytest

from tests.channels.widget_node_runner import extract_function, run_in_node

DISCLOSURE = "Hello! I am the AI assistant of Café."
BODY = "Privacy: https://example.test/privacy\nConfirmed at 4:00 PM"


class VisibleChanges(TypedDict, total=False):
    language: str | None
    disclosure: object
    greeting: str
    answer: str
    author: str
    new_chat: bool


def visible(
    *,
    language: str | None = "en",
    disclosure: object = DISCLOSURE,
    greeting: str = DISCLOSURE + " How can I help?",
    answer: str = DISCLOSURE + "\n" + BODY,
    author: str = "assistant",
    new_chat: bool = True,
    streamed: bool = False,
    confirmation_language: str | None = None,
) -> list[list[str]]:
    payload = json.dumps(
        {
            "config": {
                "business_name": "Café",
                "greetings": [
                    {"language": "en", "text": greeting, "disclosure": disclosure}
                ],
            },
            "message": {
                "language": language,
                "author": author,
                "id": "m1",
                "text": answer,
            },
            "fresh": new_chat,
            "streamed": streamed,
            "confirmationLanguage": confirmation_language,
        }
    )
    functions = (
        "baseLanguage",
        "configGreeting",
        "rememberOpeningReply",
        "visibleReplyText",
        "renderLog",
        "receiveMessages",
        "receiveAnswerEvent",
        "isKnownMessage",
    )
    output = run_in_node(
        "\n".join(extract_function(name) for name in functions)
        + f"\nvar input = {payload};\n"
        + """
var config = input.config;
var state = {language:"en", history:[{role:"visitor", text:"Book"}]};
var canIdentifyOpening = input.fresh, openingReply = null;
var spoken = [], seen = [], typingRow = null;
var log = {appendChild:function(row){seen.push(row);}};
function messageRow(role, text) { return text; }
function text(key) { return key; }
function readChoices(){return [];}
function noteReply(value){spoken.push(value);}
function setHandedOff(){} function clearPending(){} function markActivity(){}
function saveHistory(){} function appendRating(){} function renderActions(){}
function scrollToEnd(){}
function catchUp(){}
if(input.streamed) {
  receiveAnswerEvent(JSON.stringify({...input.message, message_id:input.message.id}));
} else {
  receiveMessages({items:[input.message]});
}
var first = seen.slice();
seen = [];
if(input.confirmationLanguage) {
  receiveMessages({items:[{...input.message, language:input.confirmationLanguage}]});
} else {
  receiveMessages({items:[Object.assign({}, input.message, {id:"m2"})]});
}
console.log(JSON.stringify([first, seen, state.history.map(x=>x.text), spoken]));
"""
    )
    return cast(list[list[str]], output)


@pytest.mark.parametrize("streamed", [False, True], ids=["poll", "stream"])
def test_only_first_visible_assistant_reply_drops_an_exact_repeated_line(
    streamed: bool,
) -> None:
    original = DISCLOSURE + "\n" + BODY
    greeting = DISCLOSURE + " How can I help?"
    assert visible(streamed=streamed) == [
        [greeting, "Book", BODY],
        [greeting, "Book", BODY, original],
        ["Book", original, original],
        [original, original],
    ]


@pytest.mark.parametrize(
    "changes",
    [
        {"language": "fr"},
        {"language": None},
        {"author": "staff"},
        {"author": "unknown"},
        {"new_chat": False},
        {"greeting": "Welcome to Café"},
        {"disclosure": None},
        {"disclosure": 123},
        {"disclosure": "Hello!"},
        {"answer": DISCLOSURE},
        {"answer": DISCLOSURE + " Other words."},
        {"answer": "Hello! I am the AI assistant of Café Nord.\n" + BODY},
    ],
)
@pytest.mark.parametrize("streamed", [False, True], ids=["poll", "stream"])
def test_uncertain_or_disclosure_only_replies_remain_complete(
    changes: VisibleChanges,
    streamed: bool,
) -> None:
    initial, _, stored, spoken = visible(streamed=streamed, **changes)
    assert initial[-1] == stored[-1] == spoken[-1]


def test_a_legacy_stream_waits_for_its_own_stored_language_and_keeps_the_audio() -> (
    None
):
    original = DISCLOSURE + "\n" + BODY
    greeting = DISCLOSURE + " How can I help?"
    assert visible(streamed=True, language=None, confirmation_language="en") == [
        [greeting, "Book", original],
        [greeting, "Book", BODY],
        ["Book", original],
        [original],
    ]
