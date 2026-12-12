from collections.abc import Generator
from contextlib import contextmanager

from app.contracts.monitoring import SignalCounterAdapterContract
from app.schemas.constants.monitoring import PlatformSignal
from app.schemas.exceptions.application_errors import ExternalServiceError


@contextmanager
def count_openai_call(signals: SignalCounterAdapterContract | None) -> Generator[None]:
    """Count direct requests that bypass the conversational model adapter."""
    if signals is None:
        yield
        return
    signals.count(PlatformSignal.LLM_CALL)
    try:
        yield
    except ExternalServiceError:
        signals.count(PlatformSignal.LLM_ERROR)
        raise
