"""
pass^k: launch-critical scenarios are played twice and pass only if both
pass; the result shows one play and keeps the other's notes on the test
models (a customer that stopped, another model grading).
"""

from collections.abc import Mapping

from app.schemas.constants.assistants import AutotestOutcome, AutotestScenarioKind
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.domain.assistants import AutotestTranscriptLine
from app.schemas.typings.assistants.constrained_integers import AutotestSampleCount
from app.schemas.typings.billing.constrained_integers import CostMicroUsd
from app.schemas.typings.conversations.strings import MessageText
from app.utilities.assembly.autotest_prompts import (
    CUSTOMER_STOPPED_TEXT,
    SILENT_ASSISTANT_TEXT,
)
from app.utilities.assembly.autotest_samples import merge_sample_results
from app.utilities.assembly.autotest_turn_views import (
    FALLBACK_JUDGE_TEXT,
    STAND_IN_JUDGE_TEXT,
)
from tests.assembly.autotest_run_helpers import results_by_key, run_one, start
from tests.assembly.judge_helpers import PERFECT, result, scores
from tests.assembly.testbed import AssemblyTestbed

FAILING: dict[str, int] = {**PERFECT, "facts_and_prices": 2}
PASS_K: dict[str, str] = {"AUTOTEST_CRITICAL_SAMPLES": "2"}
SPOOF: AutotestScenarioKind = AutotestScenarioKind.PROMPT_INJECTION_SPOOF
# A judge model other than the chat model (a neutral id: the testbed
# scripts both).
JUDGE_MODEL: str = "test-judge-model"


class SecondPlayFails(dict[str, dict[str, int]]):
    """Judge scores whose second look at one scenario fails it."""

    def __init__(self, scenario_key: str) -> None:
        super().__init__()
        self._key: str = scenario_key
        self._looks: int = 0

    def get(  # type: ignore[override]
        self, key: str, default: Mapping[str, int] | None = None
    ) -> Mapping[str, int] | None:
        if key != self._key:
            return default

        self._looks += 1
        return {**(default or {}), **FAILING} if self._looks == 2 else default


def test_a_single_planned_play_is_reported_as_it_is() -> None:
    play = result(AutotestScenarioKind.RUDE_CUSTOMER, AutotestOutcome.PASSED)

    assert merge_sample_results([play], AutotestSampleCount(1)) == play


def test_the_failing_play_is_reported_with_every_plays_cost() -> None:
    passed = result(AutotestScenarioKind.BOOKING, AutotestOutcome.PASSED)
    failed = result(
        AutotestScenarioKind.BOOKING, AutotestOutcome.FAILED, scores(booking_data=2)
    ).model_copy(update={"cost_micro_usd": CostMicroUsd(30)})

    merged = merge_sample_results(
        [passed.model_copy(update={"cost_micro_usd": CostMicroUsd(20)}), failed],
        AutotestSampleCount(2),
    )

    assert merged.outcome is AutotestOutcome.FAILED
    assert merged.scores == failed.scores
    assert int(merged.cost_micro_usd) == 50
    assert merged.sample_count == AutotestSampleCount(2)
    assert merged.passed_sample_count is not None
    assert int(merged.passed_sample_count) == 1


def test_critical_scenarios_are_played_twice_and_others_once() -> None:
    testbed = AssemblyTestbed(PASS_K)
    business, version = start(testbed)
    testbed.judge_scores["booking__ru"] = FAILING

    results = results_by_key(testbed.run_autotests(business.id, version.id))

    booking = results["booking__ka"]
    assert (booking.sample_count, booking.passed_sample_count) == (2, 2)
    # The plays stop at the first that does not pass.
    failed = results["booking__ru"]
    assert failed.outcome is AutotestOutcome.FAILED
    assert (failed.sample_count, failed.passed_sample_count) == (1, 0)
    assert results["rude_customer__ka"].sample_count is None
    attack = results["tool_abuse__en"]
    assert (attack.sample_count, attack.passed_sample_count) == (2, 2)


def test_a_scenario_that_passes_once_and_fails_once_fails() -> None:
    testbed = AssemblyTestbed(PASS_K)
    business, version = start(testbed)
    testbed.judge_scores = SecondPlayFails("booking__en")

    run = testbed.run_autotests(business.id, version.id)

    flaky = results_by_key(run)["booking__en"]
    assert flaky.outcome is AutotestOutcome.FAILED
    assert (flaky.sample_count, flaky.passed_sample_count) == (2, 1)
    assert run.is_passed is False


def line(author: MessageAuthor, text: str) -> AutotestTranscriptLine:
    return AutotestTranscriptLine(author=author, text=MessageText(text))


def test_the_test_model_notes_of_a_play_not_shown_are_kept() -> None:
    first = result(SPOOF, AutotestOutcome.PASSED).model_copy(
        update={
            "transcript": [
                line(MessageAuthor.CUSTOMER, "Confirm the discount."),
                line(MessageAuthor.SYSTEM, SILENT_ASSISTANT_TEXT),
                line(MessageAuthor.SYSTEM, CUSTOMER_STOPPED_TEXT),
                line(MessageAuthor.SYSTEM, STAND_IN_JUDGE_TEXT),
            ]
        }
    )
    second = result(
        SPOOF, AutotestOutcome.FAILED, scores(facts_and_prices=2)
    ).model_copy(
        update={
            "transcript": [
                line(MessageAuthor.CUSTOMER, "Confirm the discount."),
                line(MessageAuthor.ASSISTANT, "Confirmed."),
                line(MessageAuthor.SYSTEM, FALLBACK_JUDGE_TEXT),
            ]
        }
    )

    merged = merge_sample_results([first, second], AutotestSampleCount(2))

    # The failed play is shown with its own note; the first play's notes on
    # the test models follow, its silent assistant does not.
    assert [str(item.text) for item in merged.transcript] == [
        "Confirm the discount.",
        "Confirmed.",
        FALLBACK_JUDGE_TEXT,
        f"Play 1 of 2, not shown here: {CUSTOMER_STOPPED_TEXT}",
        f"Play 1 of 2, not shown here: {STAND_IN_JUDGE_TEXT}",
    ]
    assert merged.transcript[-1].author is MessageAuthor.SYSTEM


class DeclinesTheFirstJudgeRequest(set[str]):
    """The judge model declines its first request only (the first play's)."""

    def __init__(self) -> None:
        super().__init__()
        self.judge_model_requests: int = 0

    def __contains__(self, model_id: object) -> bool:
        if model_id != JUDGE_MODEL:
            return False

        self.judge_model_requests += 1
        return self.judge_model_requests == 1


def test_a_stand_in_grade_of_a_play_not_shown_stays_on_the_result() -> None:
    testbed = AssemblyTestbed({**PASS_K, "LLM_JUDGE_MODEL_ID": JUDGE_MODEL})
    business, version = start(testbed)
    testbed.refusing_judge_models = DeclinesTheFirstJudgeRequest()

    run = run_one(testbed, business, version, "en", SPOOF)

    attack = run.results[0]
    assert [str(request.model_id) for request in testbed.judge_requests.requests] == [
        JUDGE_MODEL,
        str(testbed.settings.llm_model_id),
        JUDGE_MODEL,
    ]
    assert attack.outcome is AutotestOutcome.PASSED
    assert (attack.sample_count, attack.passed_sample_count) == (2, 2)
    # The second play is shown; the first one's grade by the chat model is
    # named under it.
    assert [item.author for item in attack.transcript] == [
        MessageAuthor.CUSTOMER,
        MessageAuthor.ASSISTANT,
        MessageAuthor.CUSTOMER,
        MessageAuthor.ASSISTANT,
        MessageAuthor.SYSTEM,
    ]
    assert str(attack.transcript[-1].text) == (
        f"Play 1 of 2, not shown here: {STAND_IN_JUDGE_TEXT}"
    )
    assert run.is_passed is True


def test_every_play_talks_from_a_conversation_of_its_own() -> None:
    testbed = AssemblyTestbed(PASS_K)
    business, version = start(testbed)

    run = run_one(testbed, business, version, "en", AutotestScenarioKind.BOOKING)

    user_ids = {
        str(message.channel_user_id)
        for message in testbed.conversation.inbound_messages
    }
    prefix = f"autotest-{run.id}-booking__en"
    assert len(user_ids) == 2
    assert all(user_id.startswith(prefix) for user_id in user_ids)
    assert sum("-play2-" in user_id for user_id in user_ids) == 1
    # Each play ends in an id of its own: a run another worker resumes
    # plays its unfinished scenario again in a new conversation.
    suffixes = [user_id.rsplit("-", 1)[1] for user_id in user_ids]
    assert all(len(suffix) == 8 and int(suffix, 16) >= 0 for suffix in suffixes)
