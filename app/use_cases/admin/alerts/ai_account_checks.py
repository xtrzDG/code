"""A confirmed account block pages even before the error-rate window fills."""

from collections.abc import Mapping

from typed_time_provider import Microseconds

from app.contracts.monitoring import SignalCounterAdapterContract
from app.schemas.constants.monitoring import PlatformSignal
from app.schemas.dto.platform_alerts import AlertObservation
from app.schemas.typings.monitoring.strings import AlertDetailText

MODEL_ACCOUNTS: Mapping[PlatformSignal, str] = {
    PlatformSignal.OPENAI_ACCOUNT_BLOCKED: "OpenAI",
    PlatformSignal.ANTHROPIC_ACCOUNT_BLOCKED: "Anthropic",
}
VOICE_ACCOUNT: Mapping[PlatformSignal, str] = {
    PlatformSignal.ELEVENLABS_ACCOUNT_BLOCKED: "ElevenLabs",
}


def include_account_blocks(
    observation: AlertObservation,
    signals: SignalCounterAdapterContract,
    now: Microseconds,
    accounts: Mapping[PlatformSignal, str],
) -> AlertObservation:
    blocked: list[str] = []
    for signal, name in accounts.items():
        tally = signals.read(signal, now)
        if tally.current or tally.previous:
            blocked.append(name)

    if not blocked:
        return observation

    detail = AlertDetailText(
        f"{observation.detail} Check the platform credentials, model access and "
        f"available credits for {', '.join(blocked)}: the provider refused the "
        "account or does not serve the configured model."
    )
    return observation.model_copy(update={"is_firing": True, "detail": detail})
