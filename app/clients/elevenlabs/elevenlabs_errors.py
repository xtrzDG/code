"""ElevenLabs' refusals as the platform reports them."""

from typing import cast

import httpx

from app.schemas.exceptions.ai_account_errors import AiProviderAccountError
from app.schemas.exceptions.application_errors import (
    ExternalServiceError,
    ProviderRateLimitedError,
    ProviderRejectedMessageError,
)
from app.utilities.channels.json_values import (
    JsonObject,
    parse_json_object,
    read_object,
    read_objects,
    read_text,
)
from app.utilities.channels.retry_after import read_retry_after_seconds

RATE_LIMITED_STATUS_CODE: int = 429
REQUEST_TIMEOUT_STATUS_CODE: int = 408
SERVER_ERROR_STATUS_CODE: int = 500


def raise_for_error(response: httpx.Response, path: str) -> None:
    """
    The platform's reason for an HTTP error, typed by who is at fault: a
    429 is a pause ElevenLabs asked for (ProviderRateLimitedError), any
    other 4xx but a 408 is a refusal it answered (ProviderRejectedMessageError:
    an agent setting, a voice or a key it does not accept), and a 408 or a
    5xx is the platform failing (ExternalServiceError). Only the last kind
    counts against the provider:elevenlabs circuit.
    """

    status_code: int = response.status_code
    if status_code < 400:
        return

    message: str = (
        f"ElevenLabs {path.split('/')[3]} request returned HTTP "
        f"{status_code}{_detail_suffix(response)}."
    )
    detail = read_object(parse_json_object(response.content) or {}, "detail") or {}
    reason = read_text(detail, "status")
    if status_code == 402 or reason in {
        "quota_exceeded",
        "insufficient_credits",
        "invalid_api_key",
    }:
        raise AiProviderAccountError(
            "ElevenLabs rejected the platform credentials or available credits."
        )

    if status_code == RATE_LIMITED_STATUS_CODE:
        raise ProviderRateLimitedError(
            message,
            retry_after_seconds=read_retry_after_seconds(
                None, response.headers.get("retry-after")
            ),
        )

    if status_code < SERVER_ERROR_STATUS_CODE and (
        status_code != REQUEST_TIMEOUT_STATUS_CODE
    ):
        raise ProviderRejectedMessageError(message)

    raise ExternalServiceError(message)


def _detail_suffix(response: httpx.Response) -> str:
    body: JsonObject = parse_json_object(response.content) or {}
    detail: object = body.get("detail")
    detail_text: str = detail if isinstance(detail, str) else ""
    detail_object: JsonObject | None = read_object(body, "detail")
    if detail_object is not None:
        detail_text = read_text(detail_object, "message") or ""

    # A refused body's validation errors: [{"loc": [...], "msg": "..."}].
    problems: list[str] = [
        describe_problem(item) for item in read_objects(body, "detail")
    ]
    if problems:
        detail_text = "; ".join(problem for problem in problems if problem)

    return f": {detail_text}" if detail_text else ""


def describe_problem(item: JsonObject) -> str:
    """One validation error: "conversation_config.tts.model_id: <msg>"."""

    location: object = item.get("loc")
    path: str = (
        ".".join(str(part) for part in cast(list[object], location) if part != "body")
        if isinstance(location, list)
        else ""
    )
    message: str = read_text(item, "msg") or read_text(item, "message") or ""
    return f"{path}: {message}" if path else message
