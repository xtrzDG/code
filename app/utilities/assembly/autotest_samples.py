"""
pass^k: a launch-critical scenario is played several times and passes only
when every play passed, since a model that books correctly one time in two
is not ready for customers.
"""

from collections.abc import Sequence

from app.schemas.constants.assistants import AutotestOutcome
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.domain.assistants import AutotestScenarioResult, AutotestTranscriptLine
from app.schemas.typings.assistants.constrained_integers import (
    AutotestPassedSampleCount,
    AutotestSampleCount,
)
from app.schemas.typings.billing.constrained_integers import CostMicroUsd
from app.schemas.typings.conversations.strings import MessageText
from app.utilities.assembly.autotest_prompts import CUSTOMER_STOPPED_TEXT
from app.utilities.assembly.autotest_turn_views import (
    FALLBACK_JUDGE_TEXT,
    STAND_IN_JUDGE_TEXT,
)

# The lines on the platform's test models a play can hold: its AI customer
# stopped, or another model graded it in the judge model's place. The result
# keeps them from every play, not only from the one it shows.
TEST_MODEL_NOTES: frozenset[str] = frozenset(
    {CUSTOMER_STOPPED_TEXT, STAND_IN_JUDGE_TEXT, FALLBACK_JUDGE_TEXT}
)
OTHER_PLAY_NOTE_TEXT: str = "Play {number} of {count}, not shown here: {note}"


def merge_sample_results(
    plays: Sequence[AutotestScenarioResult],
    planned: AutotestSampleCount,
) -> AutotestScenarioResult:
    """
    One result for a scenario's plays (at least one; the plays stop at the
    first that did not pass): that play (its outcome, transcript, scores
    and notes), else the last one; every play's cost; how many were played
    and passed; and the other plays' notes on the test models after its
    transcript (`carry_test_model_notes`). A scenario planned for a single
    play keeps its result as it is.
    """

    if int(planned) == 1:
        return plays[0]

    reported: AutotestScenarioResult = next(
        (play for play in plays if play.outcome is not AutotestOutcome.PASSED),
        plays[-1],
    )
    return reported.model_copy(
        update={
            "transcript": [
                *reported.transcript,
                *carry_test_model_notes(plays, reported),
            ],
            "cost_micro_usd": CostMicroUsd(
                sum(int(play.cost_micro_usd) for play in plays)
            ),
            "sample_count": AutotestSampleCount(len(plays)),
            "passed_sample_count": AutotestPassedSampleCount(
                sum(1 for play in plays if play.outcome is AutotestOutcome.PASSED)
            ),
        }
    )


def carry_test_model_notes(
    plays: Sequence[AutotestScenarioResult], reported: AutotestScenarioResult
) -> list[AutotestTranscriptLine]:
    """
    The test-model notes (`TEST_MODEL_NOTES`) of the plays other than the
    reported one, each named by its play, so a grade by the assistant's own
    chat model or a customer that stopped stays on the result.
    """

    return [
        AutotestTranscriptLine(
            author=MessageAuthor.SYSTEM,
            text=MessageText(
                OTHER_PLAY_NOTE_TEXT.format(
                    number=number, count=len(plays), note=line.text
                )
            ),
        )
        for number, play in enumerate(plays, start=1)
        if play is not reported
        for line in play.transcript
        if line.author is MessageAuthor.SYSTEM and str(line.text) in TEST_MODEL_NOTES
    ]
