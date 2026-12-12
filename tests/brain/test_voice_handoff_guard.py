"""
A calm handoff the caller may not have asked for is held back once a call
when the call shows the symptom of an unasked one (the first real call
ended with "Customer asked for a person" after a booking nobody asked a
person for); every other handoff runs.
"""

import json

import pytest

from app.schemas.constants.assistants import AssistantToolName
from app.schemas.constants.handoffs import HandoffReason, HandoffUrgency
from app.use_cases.conversations.hold_back_phone_handoff_use_case import (
    FREE_TIMES_ON_THE_CALL,
    PERSON_NOT_ASKED_FOR,
)
from app.utilities.conversations.tool_payloads import MAX_ERROR_MESSAGE_LENGTH
from tests.brain.brain_world import BrainWorld, build_world
from tests.brain.scripted_turns import scripted
from tests.brain.test_voice_tool_calls import (
    AVAILABILITY_INPUT,
    BOOKING_INPUT,
    voice_call,
)


def handoff_input(
    reason: HandoffReason, urgency: HandoffUrgency = HandoffUrgency.NORMAL
) -> str:
    return json.dumps(
        {"reason": reason.value, "summary": "Wants a call back.", "urgency": urgency}
    )


def hand_off(
    world: BrainWorld,
    reason: HandoffReason,
    urgency: HandoffUrgency = HandoffUrgency.NORMAL,
) -> tuple[dict[str, object], bool]:
    return voice_call(
        world, AssistantToolName.HANDOFF_TO_HUMAN, handoff_input(reason, urgency)
    )


SEARCH_INPUT: str = json.dumps({"query": "Is there parking nearby?"})


def test_an_unasked_handoff_after_a_booking_waits_for_a_second_call() -> None:
    world = build_world(scripted())
    voice_call(world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT)
    voice_call(world, AssistantToolName.CREATE_BOOKING, BOOKING_INPUT)

    held, held_error = hand_off(world, HandoffReason.CUSTOMER_REQUEST)

    assert held_error
    assert held["error"] == PERSON_NOT_ASKED_FOR
    assert world.handoffs() == []
    # The caller did ask: the agent calls again and the handoff runs.
    _, error = hand_off(world, HandoffReason.CUSTOMER_REQUEST)
    assert not error
    assert len(world.handoffs()) == 1


def test_a_request_for_a_person_before_any_booking_runs_at_once() -> None:
    # The greeting offers "operator": the caller's first words get a person.
    world = build_world(scripted())

    _, error = hand_off(world, HandoffReason.CUSTOMER_REQUEST)

    assert not error
    assert len(world.handoffs()) == 1


def test_a_request_for_a_person_after_looking_at_times_runs() -> None:
    world = build_world(scripted())
    voice_call(world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT)

    _, error = hand_off(world, HandoffReason.CUSTOMER_REQUEST)

    assert not error
    assert len(world.handoffs()) == 1


def test_free_times_answer_an_unknown_question_first() -> None:
    world = build_world(scripted())
    voice_call(world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT)

    held, held_error = hand_off(world, HandoffReason.UNKNOWN_ANSWER)

    assert held_error
    assert held["error"] == FREE_TIMES_ON_THE_CALL
    assert world.handoffs() == []


def test_an_unknown_answer_after_the_booking_runs() -> None:
    world = build_world(scripted())
    voice_call(world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT)
    voice_call(world, AssistantToolName.CREATE_BOOKING, BOOKING_INPUT)

    # The free times were used: the question goes to a colleague at once.
    _, error = hand_off(world, HandoffReason.NON_STANDARD_REQUEST)

    assert not error
    assert len(world.handoffs()) == 1


@pytest.mark.parametrize(
    ("reason", "urgency"),
    [
        # An owner's case of the business ("a master not in the list").
        (HandoffReason.NON_STANDARD_REQUEST, HandoffUrgency.NORMAL),
        # A question that has nothing to do with the times (parking).
        (HandoffReason.UNKNOWN_ANSWER, HandoffUrgency.LOW),
    ],
)
def test_a_later_question_after_the_times_runs(
    reason: HandoffReason, urgency: HandoffUrgency
) -> None:
    world = build_world(scripted())
    voice_call(world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT)
    voice_call(world, AssistantToolName.SEARCH_KNOWLEDGE, SEARCH_INPUT)

    _, error = hand_off(world, reason, urgency)

    assert not error
    assert len(world.handoffs()) == 1


@pytest.mark.parametrize(
    ("reason", "urgency"),
    [
        (HandoffReason.COMPLAINT, HandoffUrgency.HIGH),
        (HandoffReason.EMERGENCY, HandoffUrgency.CRITICAL),
        # A booking system that did not answer in time.
        (HandoffReason.UNKNOWN_ANSWER, HandoffUrgency.HIGH),
        (HandoffReason.CUSTOMER_REQUEST, HandoffUrgency.HIGH),
    ],
)
def test_urgent_handoffs_always_run(
    reason: HandoffReason, urgency: HandoffUrgency
) -> None:
    world = build_world(scripted())
    voice_call(world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT)

    _, error = hand_off(world, reason, urgency)

    assert not error
    assert len(world.handoffs()) == 1


def test_a_booking_refusal_lets_the_handoff_run() -> None:
    world = build_world(scripted())
    voice_call(world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT)
    _, refused = voice_call(world, AssistantToolName.CREATE_BOOKING, "{}")

    _, error = hand_off(world, HandoffReason.CUSTOMER_REQUEST)

    assert refused
    assert not error
    assert len(world.handoffs()) == 1


def test_other_tools_and_malformed_handoffs_are_not_held() -> None:
    world = build_world(scripted())

    _, lookup_error = voice_call(
        world, AssistantToolName.CHECK_AVAILABILITY, AVAILABILITY_INPUT
    )
    malformed, malformed_error = voice_call(
        world, AssistantToolName.HANDOFF_TO_HUMAN, '{"reason": "whatever"}'
    )

    assert not lookup_error
    # The tool itself reports the invalid input, not the guard.
    assert malformed_error
    assert malformed["error"] not in {PERSON_NOT_ASKED_FOR, FREE_TIMES_ON_THE_CALL}


@pytest.mark.parametrize("message", [PERSON_NOT_ASKED_FOR, FREE_TIMES_ON_THE_CALL])
def test_the_guard_messages_reach_the_agent_whole(message: str) -> None:
    assert len(message) <= MAX_ERROR_MESSAGE_LENGTH
