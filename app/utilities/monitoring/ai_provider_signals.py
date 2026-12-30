"""Signals for direct AI calls outside the shared chat model pipeline."""

from collections.abc import Generator
from contextlib import contextmanager

from app.contracts.monitoring import SignalCounterAdapterContract
from app.schemas.constants.monitoring import PlatformSignal
from app.schemas.exceptions.ai_account_errors import AiProviderAccountError
from app.schemas.exceptions.application_errors import ExternalServiceError


@contextmanager
def count_openai_call(signals: SignalCounterAdapterContract | None) -> Generator[None]:
    """Count vision, embedding and speech requests, including a closed account."""
    if signals is None:
        yield
        return

    signals.count(PlatformSignal.LLM_CALL)
    try:
        yield
    except ExternalServiceError as error:
        signals.count(PlatformSignal.LLM_ERROR)
        if isinstance(error, AiProviderAccountError):
            signals.count(PlatformSignal.OPENAI_ACCOUNT_BLOCKED)
        raise
