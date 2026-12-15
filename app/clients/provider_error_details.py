"""The provider's own reason for a refused request, short enough for a log line."""

from typing import cast

MAX_DETAIL_LENGTH: int = 200


def describe_provider_error(body: object) -> str:
    """
    ": <type>: <message>" from an OpenAI or Anthropic error body
    ({"error": {"type" | "code", "message"}}), on one line and cut to
    MAX_DETAIL_LENGTH characters; "" when the body names no reason. The
    providers word these reasons about the request's shape (a parameter,
    a model, a field path), so the log keeps why a call failed.
    """

    error: dict[str, object] | None = read_mapping(body)
    if error is not None and "error" in error:
        error = read_mapping(error["error"])
    if error is None:
        return ""

    parts: list[str] = [
        part
        for part in (error.get("type") or error.get("code"), error.get("message"))
        if isinstance(part, str) and part
    ]
    if not parts:
        return ""

    detail: str = " ".join(": ".join(parts).split())
    if len(detail) > MAX_DETAIL_LENGTH:
        detail = f"{detail[: MAX_DETAIL_LENGTH - 1]}…"
    return f": {detail}"


def read_mapping(value: object) -> dict[str, object] | None:
    """A JSON object as a dict with string keys; None for anything else."""

    if not isinstance(value, dict):
        return None
    return cast(dict[str, object], value)
