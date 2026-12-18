from unittest.mock import Mock

import pytest

from app.adapters.llm.accounting_extraction_adapter import AccountingExtractionAdapter
from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.constants.monitoring import PlatformSignal
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.assistants.constrained_strings import LlmModelId


def test_provider_errors_from_both_passes_reach_platform_monitoring() -> None:
    client, signals = Mock(), Mock()
    client.create_response.side_effect = ExternalServiceError("unavailable")
    reader = AccountingExtractionAdapter(
        client, LlmModelId("gpt-5-mini"), signals=signals
    )
    for verifying in (False, True):
        with pytest.raises(ExternalServiceError, match="unavailable"):
            reader.extract(AccountingMediaType.PDF, b"offline", verifying=verifying)
    assert [call.args[0] for call in signals.count.call_args_list] == [
        PlatformSignal.LLM_CALL,
        PlatformSignal.LLM_ERROR,
    ] * 2


@pytest.mark.parametrize("mode", ["missing_key", "incomplete", "invalid_json"])
def test_unavailable_or_invalid_reading_reaches_error_counters(mode: str) -> None:
    signals = Mock()
    client = Mock()
    client.create_response.return_value.status = (
        "incomplete" if mode == "incomplete" else "completed"
    )
    client.create_response.return_value.error = None
    client.create_response.return_value.output_text = "{"
    reader = AccountingExtractionAdapter(
        None if mode == "missing_key" else client,
        LlmModelId("gpt-5-mini"),
        signals=signals,
    )
    with pytest.raises(ExternalServiceError):
        reader.extract(AccountingMediaType.PNG, b"offline", verifying=False)
    assert [call.args[0] for call in signals.count.call_args_list] == [
        PlatformSignal.LLM_CALL,
        PlatformSignal.LLM_ERROR,
    ]
