"""Provider credit refusals reach operators, including when the fallback succeeds."""

import httpx
import httpx2
import pytest

from app.adapters.embeddings.openai_text_embedder_adapter import (
    OpenAiTextEmbedderAdapter,
)
from app.adapters.llm.anthropic_llm_adapter import AnthropicLlmAdapter
from app.adapters.llm.openai_llm_adapter import OpenAiLlmAdapter
from app.adapters.llm.routing_llm_adapter import RoutingLlmAdapter
from app.adapters.media.openai_voice_transcriber_adapter import (
    OpenAiVoiceTranscriberAdapter,
)
from app.clients.elevenlabs.elevenlabs_errors import raise_for_error
from app.schemas.constants.monitoring import PlatformAlertCode, PlatformSignal
from app.schemas.exceptions.ai_account_errors import AiProviderAccountError
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.knowledge.constrained_strings import EmbeddingModelId
from app.schemas.typings.knowledge.strings import EmbeddingInputText
from tests.brain.menu_extraction_helpers import build_adapter, extraction_request
from tests.brain.provider_http_fakes import (
    ScriptedHttp,
    build_anthropic_client,
    build_openai_client,
)
from tests.contracts.openai.test_openai_embeddings import build_client
from tests.media.test_transcription import client_answering, voice_input
from tests.platform_ops.ops_world import OpsWorld
from tests.platform_ops.test_alert_checks_signals import observe
from tests.platform_ops.test_platform_alert_cooldown import TICK, first_lines
from tests.resilience.failover_fakes import (
    FALLBACK_MODEL,
    PRIMARY_MODEL,
    answering,
    build_request,
)


def openai_refusal(code: str) -> httpx2.Response:
    return httpx2.Response(
        429, json={"error": {"code": code, "type": code, "message": "Unavailable"}}
    )


def test_a_blocked_primary_pages_even_though_the_customer_gets_a_fallback() -> None:
    world = OpsWorld()
    http = ScriptedHttp([openai_refusal("insufficient_quota")])
    router = RoutingLlmAdapter(
        openai_adapter=OpenAiLlmAdapter(build_openai_client(http)),
        anthropic_adapter=answering("A table is available."),
        fallback_model_id=FALLBACK_MODEL,
        signal_counter=world.signals,
    )
    answer = router.complete(build_request(model_id=PRIMARY_MODEL))
    assert answer.text == "A table is available."
    assert answer.fallback_model_id == FALLBACK_MODEL
    alert = observe(world, PlatformAlertCode.LLM_ERRORS)
    assert alert.is_firing and "OpenAI" in alert.detail
    episodes = world.alerts_use_case(cooldown_minutes=60)
    episodes.run(TICK)
    episodes.run(TICK)
    assert first_lines(world) == ["[SEV1] FIRING: Model calls fail"] * 2


@pytest.mark.parametrize("feature", ["menu", "voice", "embedding"])
@pytest.mark.parametrize(
    "code",
    [
        "insufficient_quota",
        "organization_spend_limit_exceeded",
        "project_spend_limit_exceeded",
        "api_key_spend_limit_exceeded",
        "organization_usage_limit_exceeded",
        "credit_balance_exhausted",
        "rate_limit_exceeded",
    ],
)
def test_direct_openai_calls_count_errors_and_only_page_on_confirmed_credit(
    feature: str,
    code: str,
) -> None:
    world = OpsWorld()
    http = ScriptedHttp([openai_refusal(code)])
    with pytest.raises(ExternalServiceError) as refused:
        if feature == "menu":
            build_adapter(http, signal_counter=world.signals).extract(
                extraction_request()
            )
        elif feature == "voice":
            client, _ = client_answering(http.handle)
            OpenAiVoiceTranscriberAdapter(client, world.signals).transcribe(
                voice_input("gpt-4o-transcribe", ["en"])
            )
        else:
            OpenAiTextEmbedderAdapter(
                build_client(http),
                EmbeddingModelId("text-embedding-3-small"),
                world.signals,
            ).embed([EmbeddingInputText("Opening hours")])

    assert isinstance(refused.value, AiProviderAccountError) == (
        code != "rate_limit_exceeded"
    )
    assert len(http.requests) == 1
    now = world.clock.wall_clock.now_unix()
    assert world.signals.read(PlatformSignal.LLM_CALL, now).current == 1
    assert world.signals.read(PlatformSignal.LLM_ERROR, now).current == 1
    alert = observe(world, PlatformAlertCode.LLM_ERRORS)
    assert alert.is_firing == (code != "rate_limit_exceeded")


@pytest.mark.parametrize(
    "message,blocked",
    [
        ("Your credit balance is too low to access the Anthropic API.", True),
        ("A field named 'your credit balance is too low' is invalid.", False),
    ],
)
def test_anthropic_billing_is_distinct_from_a_bad_request(
    message: str, blocked: bool
) -> None:
    world = OpsWorld()
    http = ScriptedHttp(
        [
            httpx2.Response(
                400,
                json={
                    "type": "error",
                    "error": {
                        "type": "invalid_request_error",
                        "message": message,
                    },
                },
            )
        ]
    )
    router = RoutingLlmAdapter(
        openai_adapter=answering("Hello"),
        anthropic_adapter=AnthropicLlmAdapter(build_anthropic_client(http)),
        signal_counter=world.signals,
    )
    with pytest.raises(ExternalServiceError):
        router.complete(build_request(model_id=FALLBACK_MODEL))
    alert = observe(world, PlatformAlertCode.LLM_ERRORS)
    assert alert.is_firing == blocked


def test_elevenlabs_credit_refusals_do_not_look_like_transient_throttling() -> None:
    response = httpx.Response(401, json={"detail": {"status": "quota_exceeded"}})
    with pytest.raises(AiProviderAccountError):
        raise_for_error(response, "/v1/convai/agents")
