import json
from typing import cast
from unittest.mock import Mock

import pytest

from app.adapters.llm.accounting_extraction_adapter import (
    AccountingExtractionAdapter,
    parse_reading,
)
from app.contracts.llm_clients import OpenAiResponsesClientContract
from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.assistants.constrained_strings import LlmModelId

FACTS = {
    "document_date": "2026-10-01",
    "total": "1.234",
    "subtotal": None,
    "tax": None,
    "tax_id": None,
    "kind": "invoice",
    "currencies": ["KWD"],
    "evidence": [],
    "currency": "KWD",
    "vendor": "Shop",
    "category": "services",
    "due_date": None,
    "expiry_date": None,
}


def test_responses_reads_document_with_tools_disabled_and_nullable_schema() -> None:
    client = Mock()
    client.create_response.return_value = Mock(
        status="completed", error=None, output_text=json.dumps(FACTS)
    )
    reader = AccountingExtractionAdapter(
        cast(OpenAiResponsesClientContract, client),
        LlmModelId("gpt-5-mini"),
        LlmModelId("gpt-5"),
    )
    fields = reader.extract(
        AccountingMediaType.PDF, b"offline fixture", verifying=False
    ).fields
    assert fields.amount_minor == 1234 and str(fields.document_date) == "2026-10-01"
    args = client.create_response.call_args.kwargs
    assert args["tools"] == [] and args["text_format"]["strict"] is True
    assert args["input_items"][0]["content"][0]["type"] == "input_file"
    reader.extract(AccountingMediaType.PDF, b"offline fixture", verifying=True)
    second = client.create_response.call_args.kwargs
    assert (
        second["model"] != args["model"]
        and second["instructions"] != args["instructions"]
    )
    assert second["input_items"] == args["input_items"]
    client.create_response.return_value.status = "incomplete"
    with pytest.raises(ExternalServiceError):
        reader.extract(AccountingMediaType.PNG, b"bytes", verifying=True)


def test_ambiguous_currency_never_falls_back_to_the_business_currency() -> None:
    facts = parse_reading(json.dumps({**FACTS, "currency": None})).fields
    assert (
        facts.amount_minor is None and facts.currency is None and facts.vendor == "Shop"
    )


@pytest.mark.parametrize(
    "value",
    [
        "invalid",
        "{}",
        json.dumps({**FACTS, "document_date": "not a date"}),
        json.dumps({**FACTS, "total": "1.23456"}),
        json.dumps({**FACTS, "currency": "XYZ"}),
        json.dumps({**FACTS, "currencies": 777}),
    ],
)
def test_unusable_model_result_can_be_manually_reviewed(value: str) -> None:
    with pytest.raises(ExternalServiceError):
        parse_reading(value)


def test_missing_currency_prevents_acceptance_even_for_a_contract() -> None:
    from datetime import date

    from app.schemas.constants.accounting import DocumentReviewState
    from app.utilities.accounting.decision import decide

    raw = {
        **FACTS,
        "vendor": 777,
        "currency": None,
        "currencies": [],
        "kind": "contract",
    }
    source = parse_reading(json.dumps(raw))
    assert source.fields.vendor is None and source.has_printed_money
    result = decide(
        source,
        source,
        today=date(2026, 12, 12),
        strict=True,
        duplicate=False,
        resolved={},
    )
    assert result.state is DocumentReviewState.UNREADABLE
