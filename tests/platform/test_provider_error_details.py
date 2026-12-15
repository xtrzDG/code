"""The provider's reason for a refused call reaches the log line."""

from app.clients.provider_error_details import (
    MAX_DETAIL_LENGTH,
    describe_provider_error,
)


def test_an_anthropic_body_gives_its_type_and_message() -> None:
    body = {
        "type": "error",
        "error": {"type": "invalid_request_error", "message": "fallbacks: bad"},
    }

    assert describe_provider_error(body) == ": invalid_request_error: fallbacks: bad"


def test_an_openai_body_gives_its_code_and_message_on_one_line() -> None:
    body = {"error": {"code": "model_not_found", "message": "No\naccess  here"}}

    assert describe_provider_error(body) == ": model_not_found: No access here"


def test_a_body_without_a_reason_adds_nothing() -> None:
    assert describe_provider_error(None) == ""
    assert describe_provider_error({"error": {}}) == ""
    assert describe_provider_error("Bad Gateway") == ""


def test_a_long_reason_is_cut() -> None:
    detail = describe_provider_error({"error": {"message": "x" * 1000}})

    assert len(detail) == len(": ") + MAX_DETAIL_LENGTH
    assert detail.endswith("…")
