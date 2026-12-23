"""
A reply to a booking asked at or after closing that states the closing
hour from the facts and the free times an availability check returned
passes the reply guard as it is: nothing in it is invented, so the turn
is never handed to a colleague (the engine's handoff after a failed
guard). A time no check returned is still caught.
"""

from app.schemas.constants.assistants import AssistantToolName
from app.schemas.constants.conversations import MessageAuthor, ReplyGuardVerdict
from app.schemas.constants.reply_safety import ReplyGuardReason
from tests.brain.brain_orchestrators import GuardOptions
from tests.brain.brain_world import BrainWorld, build_world
from tests.brain.fake_claim_check import FakeClaimCheck
from tests.brain.scripted_turns import call_tool, say, scripted

OPENING_HOURS: tuple[str, str, str] = (
    "opening_hours",
    "Opening hours",
    "Mon-Fri 10:00-20:00, Sat-Sun 10:00-18:00",
)
CHECK: str = (
    '{"resource_type":null,"date":"2026-10-02","time":"20:00",'
    '"party_size":1,"duration_minutes":null,"nights":null}'
)
CLOSED_HOURS_REPLY: str = (
    "8 PM is after closing; we close at 8 PM. Free times tomorrow: "
    "5:00 PM, 6:00 PM and 7:00 PM. Which one suits you?"
)


def world_answering(check: FakeClaimCheck, *replies: str) -> BrainWorld:
    world = build_world(
        scripted(
            call_tool(AssistantToolName.CHECK_AVAILABILITY, CHECK),
            *(say(reply) for reply in replies),
        ),
        facts=[OPENING_HOURS],
        guard=GuardOptions(claim_check=check),
    )
    world.availability.free_times = ["17:00", "18:00", "19:00"]
    return world


def test_the_closing_hour_and_the_checked_free_times_pass_the_guard() -> None:
    check = FakeClaimCheck()
    world = world_answering(check, CLOSED_HOURS_REPLY)

    reply = world.send("Can I book a barber for tomorrow at 8:00 PM? Just for me.")

    assert reply.guard_verdict is ReplyGuardVerdict.CLEAN
    assert reply.is_handed_off is False
    assert world.handoffs() == []
    assert reply.text is not None and reply.text.endswith(CLOSED_HOURS_REPLY)
    # The "free times" sentence reaches the verifier with what backs it: the
    # opening hours of the facts and the check's free times.
    (request,) = check.requests
    assert [str(claim.claim) for claim in request.claims] == [
        "Free times tomorrow: 5:00 PM, 6:00 PM and 7:00 PM."
    ]
    evidence = "\n".join(str(text) for text in request.evidence)
    assert "Mon-Fri 10:00-20:00" in evidence
    assert '"time":"17:00"' in evidence.replace(" ", "")


def test_a_free_time_no_check_returned_is_still_caught() -> None:
    check = FakeClaimCheck()
    world = world_answering(
        check,
        "We close at 8 PM. Free times tomorrow: 4:00 PM and 5:00 PM.",
        CLOSED_HOURS_REPLY,
    )

    reply = world.send("Can I book a barber for tomorrow at 8:00 PM? Just for me.")

    assert reply.guard_verdict is ReplyGuardVerdict.REWRITTEN
    assert reply.text is not None and reply.text.endswith(CLOSED_HOURS_REPLY)
    assert world.handoffs() == []
    (stored,) = [
        message
        for message in world.messages(reply.conversation_id)
        if message.author is MessageAuthor.ASSISTANT
    ]
    assert stored.guard_reasons == [ReplyGuardReason.UNVERIFIED_VALUES]
    assert stored.unverified_values == ["4:00 PM"]
