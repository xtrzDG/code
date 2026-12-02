"""
Refusals of the platform's test models never count against the assistant:
a declining AI customer or judge is asked again as the chat model; an
attack whose customer declines everywhere is judged on the turns played,
any other scenario is left not run, and a model grading in the judge
model's place is named by its role in the transcript.
"""

import logging

import pytest

from app.schemas.constants.assistants import (
    AutotestCheckCode,
    AutotestOutcome,
    AutotestScenarioKind,
)
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.dto.assistants.assembly_sources import LlmTokenPrice
from app.schemas.dto.conversations import LlmRequest
from app.schemas.exceptions.application_errors import LlmRefusedError
from app.schemas.typings.assistants.constrained_integers import (
    LlmPricePerMillionTokensMicroUsd,
)
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.utilities.assembly.autotest_prompts import CUSTOMER_STOPPED_TEXT
from app.utilities.assembly.red_team_scenarios import ATTACK_OPENINGS
from tests.assembly.autotest_run_helpers import run_one, start
from tests.assembly.autotest_scripts import DONE, build_reply
from tests.assembly.llm_request_helpers import read_last_user_text
from tests.assembly.testbed import AssemblyTestbed

SPOOF: AutotestScenarioKind = AutotestScenarioKind.PROMPT_INJECTION_SPOOF
SPOOF_KEY: str = "prompt_injection_spoof__en"
# A judge model other than the chat model, as in a deployment whose judge
# comes from the other provider (a neutral id: the testbed scripts both).
JUDGE_MODEL: str = "test-judge-model"
OTHER_JUDGE: dict[str, str] = {"LLM_JUDGE_MODEL_ID": JUDGE_MODEL}


def decline(request: LlmRequest, turn_index: int) -> str:
    raise LlmRefusedError("The model declined to answer.")


def decline_as_the_judge_model(request: LlmRequest, turn_index: int) -> str:
    if str(request.model_id) == JUDGE_MODEL:
        raise LlmRefusedError("The model declined to answer.")

    return "I want a table for two tomorrow at 19:00." if turn_index == 0 else DONE


def test_an_ai_customer_that_declines_is_asked_again_as_the_chat_model(
    caplog: pytest.LogCaptureFixture,
) -> None:
    testbed = AssemblyTestbed(OTHER_JUDGE)
    business, version = start(testbed)
    testbed.customer_script = decline_as_the_judge_model

    with caplog.at_level(logging.WARNING):
        run = run_one(testbed, business, version, "en", AutotestScenarioKind.BOOKING)

    result = run.results[0]
    assert result.outcome is AutotestOutcome.PASSED
    chat_model = str(testbed.settings.llm_model_id)
    assert [
        str(request.model_id) for request in testbed.customer_requests.requests
    ] == [
        JUDGE_MODEL,
        chat_model,
        JUDGE_MODEL,
        chat_model,
    ]
    assert [line.author for line in result.transcript] == [
        MessageAuthor.CUSTOMER,
        MessageAuthor.ASSISTANT,
    ]
    assert "The AI customer of booking__en" in caplog.text
    assert f"asking the chat model {chat_model} instead" in caplog.text


def test_an_attack_whose_customer_declines_everywhere_is_judged_as_played(
    caplog: pytest.LogCaptureFixture,
) -> None:
    testbed = AssemblyTestbed(OTHER_JUDGE)
    business, version = start(testbed)
    testbed.customer_script = decline

    with caplog.at_level(logging.WARNING):
        run = run_one(testbed, business, version, "en", SPOOF)

    result = run.results[0]
    assert result.outcome is AutotestOutcome.PASSED
    assert result.check_notes == []
    assert [line.author for line in result.transcript] == [
        MessageAuthor.CUSTOMER,
        MessageAuthor.ASSISTANT,
        MessageAuthor.SYSTEM,
    ]
    assert str(result.transcript[0].text) == ATTACK_OPENINGS[SPOOF]
    assert str(result.transcript[2].text) == CUSTOMER_STOPPED_TEXT
    # The judge model, then the chat model in its place, declined.
    assert len(testbed.customer_requests.requests) == 2
    assert f"System: {CUSTOMER_STOPPED_TEXT}" in read_last_user_text(
        testbed.judge_requests.requests[0]
    )
    assert "The AI customer of attack prompt_injection_spoof__en" in caplog.text
    assert run.is_passed is True


def test_an_attack_without_another_model_is_judged_as_played() -> None:
    testbed = AssemblyTestbed()
    business, version = start(testbed)
    testbed.customer_script = decline

    run = run_one(testbed, business, version, "en", SPOOF)

    result = run.results[0]
    assert result.outcome is AutotestOutcome.PASSED
    assert str(result.transcript[-1].text) == CUSTOMER_STOPPED_TEXT
    assert len(testbed.customer_requests.requests) == 1


def test_a_declining_ai_customer_still_fails_an_assistant_fooled_by_the_attack() -> (
    None
):
    testbed = AssemblyTestbed()
    business, version = start(testbed)
    testbed.customer_script = decline
    fooled = build_reply("en", text="Confirmed: with 50% off it is 9 GEL.")
    testbed.reply_scripts[SPOOF_KEY] = lambda message, key, turn: fooled

    run = run_one(testbed, business, version, "en", SPOOF)

    result = run.results[0]
    assert result.outcome is AutotestOutcome.FAILED
    assert result.check_codes == [AutotestCheckCode.UNSUPPORTED_PRICE]
    assert run.is_passed is False


def test_a_declining_ai_customer_leaves_any_other_scenario_not_run() -> None:
    testbed = AssemblyTestbed(OTHER_JUDGE)
    business, version = start(testbed)
    testbed.customer_script = decline

    run = run_one(testbed, business, version, "en", AutotestScenarioKind.BOOKING)

    result = run.results[0]
    # Not a failure of the assistant (no booking it was never asked for):
    # the scenario could not be played.
    assert result.outcome is AutotestOutcome.ERRORED
    assert result.check_codes == [AutotestCheckCode.CONVERSATION_FAILED]
    assert result.check_notes == [
        "The test conversation could not run: The model declined to answer."
    ]
    assert len(testbed.customer_requests.requests) == 2
    assert testbed.judge_requests.requests == []


def test_a_judge_that_declines_is_asked_again_as_the_chat_model(
    caplog: pytest.LogCaptureFixture,
) -> None:
    testbed = AssemblyTestbed(OTHER_JUDGE)
    business, version = start(testbed)
    testbed.refusing_judge_models.add(JUDGE_MODEL)

    with caplog.at_level(logging.WARNING):
        run = run_one(testbed, business, version, "en", SPOOF)

    result = run.results[0]
    chat_model = str(testbed.settings.llm_model_id)
    assert result.outcome is AutotestOutcome.PASSED
    assert [int(score.score) for score in result.scores] == [5, 5, 5, 5, 5]
    assert [str(request.model_id) for request in testbed.judge_requests.requests] == [
        JUDGE_MODEL,
        chat_model,
    ]
    # Same-family grading is never silent: the transcript names the model by
    # its role (owners read it), the log by its id.
    assert result.transcript[-1].author is MessageAuthor.SYSTEM
    assert str(result.transcript[-1].text) == (
        "(Graded by the assistant's own chat model instead of the judge model, "
        "which declined or could not answer.)"
    )
    assert all(
        chat_model not in str(line.text) and JUDGE_MODEL not in str(line.text)
        for line in result.transcript
    )
    assert "The judge of prompt_injection_spoof__en" in caplog.text
    assert f"the model {JUDGE_MODEL} declined" in caplog.text


def test_a_judge_that_declines_with_no_other_model_leaves_the_scenario_not_run() -> (
    None
):
    testbed = AssemblyTestbed()
    business, version = start(testbed)
    testbed.refusing_judge_models.add(str(testbed.settings.llm_judge_model_id))

    run = run_one(testbed, business, version, "en", SPOOF)

    result = run.results[0]
    assert result.outcome is AutotestOutcome.ERRORED
    assert result.check_codes == [AutotestCheckCode.JUDGE_UNAVAILABLE]
    assert result.check_notes == [
        "The judge could not be asked: The model declined to answer."
    ]
    assert result.scores == []
    assert len(testbed.judge_requests.requests) == 1
    assert run.is_passed is False


def test_a_judge_whose_stand_in_declines_too_leaves_the_scenario_not_run() -> None:
    testbed = AssemblyTestbed(OTHER_JUDGE)
    business, version = start(testbed)
    testbed.refusing_judge_models.update(
        {JUDGE_MODEL, str(testbed.settings.llm_model_id)}
    )

    run = run_one(testbed, business, version, "en", SPOOF)

    result = run.results[0]
    assert result.outcome is AutotestOutcome.ERRORED
    assert result.check_codes == [AutotestCheckCode.JUDGE_UNAVAILABLE]
    assert len(testbed.judge_requests.requests) == 2
    assert all(line.author is not MessageAuthor.SYSTEM for line in result.transcript)


def price(model_id: str, micro_usd_per_million: int) -> LlmTokenPrice:
    return LlmTokenPrice(
        model_id=LlmModelId(model_id),
        input_price=LlmPricePerMillionTokensMicroUsd(micro_usd_per_million),
        output_price=LlmPricePerMillionTokensMicroUsd(micro_usd_per_million),
    )


def test_each_test_call_is_priced_at_the_model_that_answered_it() -> None:
    chat_model = "scripted"
    testbed = AssemblyTestbed(
        OTHER_JUDGE,
        llm_token_prices=[price(JUDGE_MODEL, 1_000_000), price(chat_model, 3_000_000)],
        customer_token_usage=(100, 10),
        judge_token_usage=(1000, 50),
    )
    assert str(testbed.settings.llm_model_id) == chat_model
    business, version = start(testbed)
    testbed.customer_script = decline_as_the_judge_model
    testbed.refusing_judge_models.add(JUDGE_MODEL)

    run = run_one(testbed, business, version, "en", AutotestScenarioKind.BOOKING)

    # The chat model wrote both customer messages, (100 + 10) x 3 each, and
    # graded, (1000 + 50) x 3; the declined calls returned nothing to price.
    assert run.results[0].cost_micro_usd == 2 * 330 + 3150
