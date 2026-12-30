"""An owner can retry a semantic check that no judge could complete."""

import pytest
from typed_time_provider import Microseconds

from app.schemas.constants.assistants import (
    AutotestCheckCode,
    AutotestExpectation,
    AutotestOutcome,
    AutotestScenarioKind,
)
from app.schemas.domain.autotest_cases import OwnerCheckProbe
from app.schemas.dto.conversations import LlmRequest
from app.schemas.dto.llm_scripts import ScriptedLlmTurn
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.use_cases.shared.owner_check_outcomes import (
    list_failed_owner_checks,
    to_probe_view,
)
from app.utilities.assembly.owner_check_scenarios import owner_check_key
from app.utilities.localization.localized_text_resolver import LocalizedTextResolver
from tests.assembly.autotest_run_helpers import run_one, start
from tests.assembly.autotest_scripts import build_reply
from tests.assembly.testbed import AssemblyTestbed
from tests.brain.scripted_turns import say
from tests.teaching.test_owner_check_runs import save_case


@pytest.mark.parametrize(
    "code", [AutotestCheckCode.JUDGE_UNAVAILABLE, AutotestCheckCode.JUDGE_UNREADABLE]
)
def test_unfinished_judgement_cannot_pass_or_blame_the_assistant(
    monkeypatch: pytest.MonkeyPatch, code: AutotestCheckCode
) -> None:
    def judge(_self: AssemblyTestbed, _request: LlmRequest) -> ScriptedLlmTurn:
        if code is AutotestCheckCode.JUDGE_UNAVAILABLE:
            raise ExternalServiceError("private provider diagnostic")
        return say("private malformed judgement")

    monkeypatch.setattr(AssemblyTestbed, "_judge_turn", judge)
    world = AssemblyTestbed({"LLM_JUDGE_MODEL_ID": "gpt-5-mini"})
    business, version = start(world)
    case = save_case(world, business, AutotestExpectation.MUST_NOT_MENTION, "скидка")
    world.reply_scripts[owner_check_key(case.id)] = lambda message, key, turn: (
        build_reply("ru", text="Для вас сделаем дешевле.")
    )
    run = run_one(world, business, version, "ru", AutotestScenarioKind.OWNER_CHECK)
    result = run.results[0]
    assert result.outcome is AutotestOutcome.ERRORED
    assert result.check_codes == [code]
    assert result.scores == [] and not run.is_passed
    assert len(world.judge_requests.requests) == 1
    stored = world.run_repo.get(business.id, run.id)
    assert stored is not None
    at = Microseconds(1)
    resolver = LocalizedTextResolver()
    probe = OwnerCheckProbe(
        assistant_version_id=version.id,
        outcome=result.outcome,
        check_codes=result.check_codes,
        checked_at=at,
    )
    expected = {
        "en": "meaning",
        "es": "sentido",
        "fr": "sens",
        "it": "significato",
        "ru": "смысл",
    }
    for language, word in expected.items():
        locale = LanguageTag(language)
        [outcome] = list_failed_owner_checks(
            resolver, stored, {case.id: case}, at, locale
        )
        assert outcome.reason and word in outcome.reason
        assert to_probe_view(resolver, case, probe, locale).reason == outcome.reason
    assert "private" not in str(result.check_notes)
