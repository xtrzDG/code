"""
Processor uses: every flow of personal data to a model provider is declared
once, and a process refuses to start in production (warns elsewhere) when
its settings send a flow to a provider the sub-processor list does not name
for that purpose on that day. The probe: an OpenAI deployment with
ANTHROPIC_API_KEY set judges the nightly quality sample with OpenAI until
the owners' notice of Anthropic as the quality judge has run its 30 days.
"""

import logging
from collections.abc import Mapping
from datetime import UTC, datetime

import pytest
from typed_time_provider import Microseconds, WallClock

from app.containers.app import AppContainer
from app.gateways.startup_checks import check_processor_uses
from app.registries.legal.processor_use_catalog import PROCESSOR_USES
from app.registries.legal.processor_use_registry import ProcessorUseRegistry
from app.registries.legal.subprocessor_entries_models import ANTHROPIC_QUALITY_FROM
from app.registries.legal.subprocessor_registry import SubprocessorRegistry
from app.schemas.constants.legal import ProcessorFlow
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.legal.constrained_strings import ClientModuleName
from app.utilities.config_helpers.app_settings.app_settings_assembler import (
    assemble_app_settings,
)
from app.utilities.legal.processor_coverage import (
    configure_uses,
    configured_client_module,
    model_client_module,
    quality_judge_model_id,
)
from tests.e2e.workshop_container import replace_provider

OPENAI_WITH_ANTHROPIC_KEY: dict[str, str] = {
    "LLM_PROVIDER": "openai",
    "ANTHROPIC_API_KEY": "test-key-0000",
}
PRODUCTION: dict[str, str] = {"APP_ENV": "production", "ENCRYPTION_KEY": "x" * 32}
OTHER_JUDGE: dict[str, str] = {"QUALITY_SAMPLING_JUDGE_SAME_PROVIDER": "false"}
TODAY: str = "2026-10-05"


def container_on(environment: Mapping[str, str], day: str = TODAY) -> AppContainer:
    container = AppContainer()
    replace_provider(container.config.app_settings, assemble_app_settings(environment))
    moment = datetime.fromisoformat(f"{day}T12:00:00").replace(tzinfo=UTC)
    nanoseconds: int = int(moment.timestamp()) * 1_000_000_000
    replace_provider(
        container.time_provider.microsecond_wall_clock,
        WallClock(
            preferred_time_unit_type=Microseconds,
            unix_nanosecond_factory=lambda: nanoseconds,
        ),
    )
    return container


def test_every_flow_is_declared_once() -> None:
    declared = [use.flow for use in ProcessorUseRegistry().list_uses()]

    assert sorted(declared) == sorted(ProcessorFlow)
    with pytest.raises(ValueError, match="twice"):
        ProcessorUseRegistry((*PROCESSOR_USES, PROCESSOR_USES[0]))


def test_an_openai_deployment_with_an_anthropic_key_starts_by_default() -> None:
    container = container_on({**PRODUCTION, **OPENAI_WITH_ANTHROPIC_KEY})
    settings = container.config.app_settings()

    assert check_processor_uses(container) == []
    # The automatic checks are judged by Claude (the list covers it), the
    # real conversations by the assistant's own model.
    assert str(settings.llm_judge_model_id).startswith("claude-")
    assert quality_judge_model_id(settings) == settings.llm_model_id
    assert configured_client_module(ProcessorFlow.QUALITY_SAMPLING, settings) == (
        "openai"
    )


def test_production_refuses_anthropic_as_quality_judge_before_the_notice_ran() -> None:
    container = container_on({**PRODUCTION, **OPENAI_WITH_ANTHROPIC_KEY, **OTHER_JUDGE})

    with pytest.raises(ValidationFailedError, match="quality_sampling -> anthropic"):
        check_processor_uses(container)


def test_development_only_warns(caplog: pytest.LogCaptureFixture) -> None:
    container = container_on({**OPENAI_WITH_ANTHROPIC_KEY, **OTHER_JUDGE})

    with caplog.at_level(logging.WARNING, logger="app.gateways.startup_checks"):
        [uncovered] = check_processor_uses(container)

    assert uncovered.flow is ProcessorFlow.QUALITY_SAMPLING
    assert str(uncovered.client_module) == "anthropic"
    assert "customer_messages" in caplog.text
    assert "QUALITY_SAMPLING_JUDGE_SAME_PROVIDER" in caplog.text


def test_anthropic_judges_the_sample_once_its_notice_has_run() -> None:
    container = container_on(
        {**PRODUCTION, **OPENAI_WITH_ANTHROPIC_KEY, **OTHER_JUDGE},
        day=str(ANTHROPIC_QUALITY_FROM),
    )

    assert check_processor_uses(container) == []
    assert str(quality_judge_model_id(container.config.app_settings())).startswith(
        "claude-"
    )


def test_a_flow_that_is_off_reaches_nobody() -> None:
    settings = assemble_app_settings(
        {**OPENAI_WITH_ANTHROPIC_KEY, **OTHER_JUDGE, "QUALITY_SAMPLE_PERCENT": "0"}
    )
    scripted = assemble_app_settings({"LLM_PROVIDER": "scripted"})

    assert configured_client_module(ProcessorFlow.QUALITY_SAMPLING, settings) is None
    assert all(
        configured_client_module(flow, scripted) is None for flow in ProcessorFlow
    )


def test_an_anthropic_deployment_is_covered() -> None:
    container = container_on(
        {**PRODUCTION, "LLM_PROVIDER": "anthropic", "OPENAI_API_KEY": "test-0000"}
    )
    settings = container.config.app_settings()

    assert check_processor_uses(container) == []
    # Voice notes still go to OpenAI's speech-to-text, which the list covers.
    assert configured_client_module(ProcessorFlow.TRANSCRIPTION, settings) == "openai"


@pytest.mark.parametrize(
    "environment",
    [
        OPENAI_WITH_ANTHROPIC_KEY,
        {"LLM_PROVIDER": "anthropic", "OPENAI_API_KEY": "test-0000"},
    ],
)
def test_the_chat_model_may_stand_in_for_the_automatic_checks(
    environment: dict[str, str],
) -> None:
    # A declining AI customer or judge is asked again as the chat model: the
    # startup check sends the automatic checks to both providers, and the
    # list names both for them.
    container = container_on({**PRODUCTION, **environment})
    settings = container.config.app_settings()
    routes = [
        item.client_module
        for item in configure_uses(list(PROCESSOR_USES), settings)
        if item.use.flow is ProcessorFlow.AUTOTEST_JUDGE
    ]

    assert routes == [
        model_client_module(settings.llm_judge_model_id),
        model_client_module(settings.llm_model_id),
    ]
    assert routes[0] != routes[1]
    assert check_processor_uses(container) == []


def test_production_refuses_a_stand_in_the_list_does_not_name_for_the_checks() -> None:
    container = container_on({**PRODUCTION, **OPENAI_WITH_ANTHROPIC_KEY})
    openai = ClientModuleName("openai")
    entries = tuple(
        entry.model_copy(
            update={
                "flows": [
                    flow
                    for flow in entry.flows
                    if flow is not ProcessorFlow.AUTOTEST_JUDGE
                ]
            }
        )
        if openai in entry.client_modules
        else entry
        for entry in container.registries.subprocessor_registry().list_entries()
    )
    replace_provider(
        container.registries.subprocessor_registry, SubprocessorRegistry(entries)
    )

    # The judge model's provider (Anthropic) is still listed; the chat
    # model's, asked when the judge model declines, no longer is.
    with pytest.raises(ValidationFailedError, match="autotest_judge -> openai"):
        check_processor_uses(container)
