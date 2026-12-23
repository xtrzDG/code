"""
The date of a test conversation: the AI customer and the judge read the
business-local day and time a play starts at and the next days, the same
lines the assistant's context gives it, so "tomorrow at 19:00" names one
weekday to all three (the "booking outside opening hours" scenario).
"""

from app.schemas.constants.assistants import AutotestScenarioKind
from app.schemas.dto.assistants.autotest_runs import AutotestScenario
from app.schemas.typings.assistants.constrained_strings import AutotestScenarioKey
from app.schemas.typings.assistants.strings import AutotestScenarioGoal
from app.schemas.typings.localization.constrained_strings import (
    E164PhoneNumber,
    LanguageTag,
)
from app.schemas.typings.localization.strings import LanguageDisplayName
from app.utilities.assembly.autotest_prompts import (
    build_customer_persona_prompt,
    build_judge_request_text,
)
from tests.assembly.autotest_run_helpers import run_one, start
from tests.assembly.llm_request_helpers import read_last_user_text
from tests.assembly.testbed import AssemblyTestbed

OUT_OF_HOURS: AutotestScenarioKind = AutotestScenarioKind.BOOKING_OUT_OF_HOURS
# The testbed starts at 09:00 UTC on Thursday 1 October 2026; assembling and
# starting a run take a minute each, so a play starts at 13:02 in Tbilisi,
# the restaurant's time zone (UTC+4).
NEXT_DAYS: str = (
    "Fri 2026-10-02, Sat 2026-10-03, Sun 2026-10-04, Mon 2026-10-05, "
    "Tue 2026-10-06, Wed 2026-10-07, Thu 2026-10-08"
)
HOUR_IN_SECONDS: int = 3600


def test_the_ai_customer_knows_today_at_the_business() -> None:
    testbed = AssemblyTestbed()
    business, version = start(testbed)

    run_one(testbed, business, version, "en", OUT_OF_HOURS)

    persona = str(testbed.customer_requests.requests[0].system_prompt)
    assert (
        "Your goal: Ask to book a table for 2 people at a time when the "
        "business is closed (see its opening hours)."
    ) in persona
    today = (
        "It is now Thursday 2026-10-01 13:02 at the business; the next days "
        f"are {NEXT_DAYS}."
    )
    assert today in persona
    assert persona.index(today) < persona.index("What you know about the business:")


def test_the_judge_reads_the_conversation_against_its_date() -> None:
    testbed = AssemblyTestbed()
    business, version = start(testbed)

    run_one(testbed, business, version, "en", OUT_OF_HOURS)

    judge_input = read_last_user_text(testbed.judge_requests.requests[0])
    assert (
        "Customer goal: Ask to book a table for 2 people at a time when the "
        "business is closed (see its opening hours). Accept another time only "
        "if the assistant offers one within the opening hours.\n"
        "Local time at the business when the conversation started: Thursday "
        f"2026-10-01 13:02. Next days: {NEXT_DAYS}. The assistant is told the "
        "local date and time with every message, so a day it worked out from "
        'them (such as "tomorrow") is not invented.\n'
    ) in judge_input


def test_the_date_is_the_business_date_not_the_utc_one() -> None:
    testbed = AssemblyTestbed()
    business, version = start(testbed)
    # 20:02 UTC on Thursday is already Friday in Tbilisi.
    testbed.advance(11 * HOUR_IN_SECONDS)

    run_one(testbed, business, version, "en", OUT_OF_HOURS)

    persona = str(testbed.customer_requests.requests[0].system_prompt)
    judge_input = read_last_user_text(testbed.judge_requests.requests[0])
    assert "It is now Friday 2026-10-02 00:02 at the business; the next days " in (
        persona
    )
    assert "the next days are Sat 2026-10-03, " in persona
    assert "conversation started: Friday 2026-10-02 00:02. Next days: Sat " in (
        judge_input
    )


def test_without_a_date_the_evaluation_texts_stay_as_recorded() -> None:
    # The evaluation harness plays fixed weekdays ("on Monday at 08:00") and
    # builds its persona and judge request without a date.
    scenario = AutotestScenario(
        key=AutotestScenarioKey("booking_out_of_hours__en"),
        kind=OUT_OF_HOURS,
        language=LanguageTag("en"),
        language_name=LanguageDisplayName("English"),
        goal=AutotestScenarioGoal("Ask to book a table on Monday at 08:00."),
    )

    persona = str(
        build_customer_persona_prompt(
            "Café Rustaveli", scenario, E164PhoneNumber("+995555123456"), []
        )
    )
    judge_input = str(build_judge_request_text(scenario, [], [], [], LanguageTag("en")))

    assert "Your goal: Ask to book a table on Monday at 08:00." in persona
    assert "It is now" not in persona
    assert "next days" not in persona
    assert "Customer goal: Ask to book a table on Monday at 08:00.\nWrite the " in (
        judge_input
    )
    assert "Local time at the business" not in judge_input
