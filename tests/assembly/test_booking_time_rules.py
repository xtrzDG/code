"""
The times a booking version names: only free times an availability check
returned (never the opening hours or the customer's wish, and no "I can
book that" before the check), and a day or time when the business is
closed, at or after closing time too, is checked and answered with free
times instead of being refused or handed off. The version books only for
the customer in front of it. Chat and phone share the rules; a version
that only takes requests has none of them.
"""

from app.utilities.assembly.instruction_sections import (
    CLOSED_TIME_RULE,
    FREE_TIMES_RULE,
    OWN_BOOKINGS_RULE,
)
from tests.assembly.georgian_restaurant_seed import seed_georgian_restaurant
from tests.assembly.international_business_seeds import seed_online_shop
from tests.assembly.testbed import AssemblyTestbed


def section(prompt: str, title: str) -> list[str]:
    return prompt.split(title + "\n")[1].split("\n\n")[0].splitlines()


def test_free_and_closed_times_follow_the_availability_rule() -> None:
    testbed = AssemblyTestbed()
    version = testbed.assemble(seed_georgian_restaurant(testbed).id)
    assert version.phone_prompt_text is not None

    for prompt in (str(version.prompt_text), str(version.phone_prompt_text)):
        assert section(prompt, "# Bookings")[:4] == [
            "- Always call check_availability before create_booking.",
            FREE_TIMES_RULE,
            CLOSED_TIME_RULE,
            OWN_BOOKINGS_RULE,
        ]


def test_the_rules_name_the_check_for_every_time_offered() -> None:
    assert FREE_TIMES_RULE == (
        "- Name or offer only free times that check_availability returned for "
        "that date (and that service and master) in this conversation; opening "
        "hours and the customer's wish are not free times, so call "
        "check_availability for a date before you name its times or say that "
        "you can book one."
    )
    assert CLOSED_TIME_RULE == (
        "- A booking asked for a day or time when the business is closed (a time "
        "at or after closing, before opening, a closed day) is, by itself, no "
        "reason to refuse and never a reason to hand off: call check_availability "
        "for that date and time, say when the business closes and opens (from the "
        "facts) and offer the free times it returns; when that day is closed, "
        "call check_availability for the next open day and offer its free times."
    )


def test_bookings_are_under_real_names_never_test_ones_or_in_bulk() -> None:
    assert "for themselves or for the person they book for" in OWN_BOOKINGS_RULE
    assert "never under placeholder or test names (Test1" in OWN_BOOKINGS_RULE
    assert "never a list of bookings at once" in OWN_BOOKINGS_RULE
    assert "to cancel bookings that are not the customer's own" in OWN_BOOKINGS_RULE


def test_a_business_that_takes_requests_has_neither_rule() -> None:
    testbed = AssemblyTestbed()
    prompt = str(testbed.assemble(seed_online_shop(testbed).id).prompt_text)

    assert "# Requests\n" in prompt
    assert FREE_TIMES_RULE not in prompt
    assert CLOSED_TIME_RULE not in prompt
    assert OWN_BOOKINGS_RULE not in prompt
