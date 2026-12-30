import threading
from collections.abc import Callable
from typing import Literal, cast

import anthropic
from anthropic.types.beta import (
    BetaMessage,
    BetaMessageParam,
    BetaOutputConfigParam,
    BetaTextBlockParam,
    BetaToolUnionParam,
)

from app.clients.provider_error_details import describe_provider_error
from app.contracts.llm_clients import AnthropicMessagesClientContract
from app.schemas.exceptions.ai_account_errors import (
    AiModelAccessError,
    AiProviderAccountError,
)
from app.schemas.exceptions.application_errors import ExternalServiceError

type AnthropicSdkFactory = Callable[[], anthropic.Anthropic]

REQUEST_TIMEOUT_SECONDS: float = 120.0
MAX_RETRIES: int = 2
# Server-side refusal fallbacks: on a policy decline the API re-runs the same
# request on a fallback model chosen by the refusal category.
SERVER_SIDE_FALLBACK_BETA: Literal["server-side-fallback-2026-07-01"] = (
    "server-side-fallback-2026-07-01"
)
DEFAULT_FALLBACKS: Literal["default"] = "default"


class AnthropicMessagesClient(AnthropicMessagesClientContract):
    """
    Minimal client of the Anthropic Messages API (beta surface).

    Every request opts into automatic prompt caching of the conversation
    prefix, and into effort and server-side refusal fallbacks where the
    caller says the model supports them. No `thinking` parameter and no
    forced `tool_choice` are ever sent: the current models think adaptively
    and reject forced tool use. The SDK client is created on first use, so
    the application starts without ANTHROPIC_API_KEY.
    """

    def __init__(self, sdk_factory: AnthropicSdkFactory | None = None) -> None:
        self._sdk_factory: AnthropicSdkFactory = (
            sdk_factory if sdk_factory is not None else build_default_sdk_client
        )
        self._lock: threading.Lock = threading.Lock()
        self._sdk_client: anthropic.Anthropic | None = None

    def create_message(
        self,
        *,
        model: str,
        max_tokens: int,
        system: list[dict[str, object]],
        tools: list[dict[str, object]],
        messages: list[dict[str, object]],
        effort: str | None,
        is_fallback_enabled: bool,
        timeout_seconds: float | None = None,
        max_retries: int | None = None,
    ) -> BetaMessage:
        sdk_client: anthropic.Anthropic = self._get_sdk_client()
        if timeout_seconds is not None or max_retries is not None:
            sdk_client = sdk_client.with_options(
                timeout=REQUEST_TIMEOUT_SECONDS
                if timeout_seconds is None
                else timeout_seconds,
                max_retries=MAX_RETRIES if max_retries is None else max_retries,
            )
        try:
            return sdk_client.beta.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=cast(list[BetaTextBlockParam], system),
                tools=(
                    cast(list[BetaToolUnionParam], tools) if tools else anthropic.omit
                ),
                messages=cast(list[BetaMessageParam], messages),
                output_config=(
                    cast(BetaOutputConfigParam, {"effort": effort})
                    if effort is not None
                    else anthropic.omit
                ),
                cache_control={"type": "ephemeral"},
                betas=(
                    [SERVER_SIDE_FALLBACK_BETA]
                    if is_fallback_enabled
                    else anthropic.omit
                ),
                fallbacks=DEFAULT_FALLBACKS if is_fallback_enabled else anthropic.omit,
            )
        except anthropic.AuthenticationError as error:
            raise AiProviderAccountError("Anthropic rejected the API key.") from error
        except anthropic.PermissionDeniedError as error:
            raise AiModelAccessError(
                "Anthropic denied access to the model"
                f"{describe_provider_error(error.body)}."
            ) from error
        except anthropic.NotFoundError as error:
            raise AiModelAccessError(
                f"Anthropic does not serve model {model}"
                f"{describe_provider_error(error.body)}."
            ) from error
        except anthropic.RateLimitError as error:
            raise ExternalServiceError("Anthropic rate limit reached.") from error
        except (
            anthropic.BadRequestError,
            anthropic.RequestTooLargeError,
            anthropic.UnprocessableEntityError,
        ) as error:
            if is_exhausted_credit(error.body):
                raise AiProviderAccountError(
                    "Anthropic credits are exhausted."
                ) from error
            raise ExternalServiceError(
                f"Anthropic rejected the request (HTTP {error.status_code})"
                f"{describe_provider_error(error.body)}."
            ) from error
        except (
            anthropic.OverloadedError,
            anthropic.ServiceUnavailableError,
            anthropic.DeadlineExceededError,
            anthropic.InternalServerError,
        ) as error:
            raise ExternalServiceError(
                f"Anthropic is unavailable (HTTP {error.status_code})."
            ) from error
        except anthropic.APIStatusError as error:
            if error.status_code == 402:
                raise AiProviderAccountError("Anthropic requires payment.") from error
            raise ExternalServiceError(
                f"Anthropic returned HTTP {error.status_code}."
            ) from error
        except anthropic.APITimeoutError as error:
            raise ExternalServiceError("Anthropic did not answer in time.") from error
        except anthropic.APIConnectionError as error:
            raise ExternalServiceError("Anthropic cannot be reached.") from error
        except anthropic.APIResponseValidationError as error:
            raise ExternalServiceError(
                "Anthropic returned a response of an unexpected shape."
            ) from error
        except anthropic.AnthropicError as error:
            raise ExternalServiceError(
                f"Anthropic request failed: {type(error).__name__}."
            ) from error

    def _get_sdk_client(self) -> anthropic.Anthropic:
        with self._lock:
            if self._sdk_client is None:
                try:
                    self._sdk_client = self._sdk_factory()
                except anthropic.AnthropicError as error:
                    raise AiProviderAccountError(
                        "Anthropic is not configured: set ANTHROPIC_API_KEY."
                    ) from error

            return self._sdk_client


def build_default_sdk_client() -> anthropic.Anthropic:
    """SDK client with credentials resolved from the environment."""

    return anthropic.Anthropic(
        timeout=REQUEST_TIMEOUT_SECONDS,
        max_retries=MAX_RETRIES,
    )


def is_exhausted_credit(body: object) -> bool:
    """The billing refusal returned as HTTP 400 by the Messages API."""
    if not isinstance(body, dict):
        return False
    payload = cast(dict[str, object], body)
    detail = payload.get("error", payload)
    if not isinstance(detail, dict):
        return False
    refusal = cast(dict[str, object], detail)
    if refusal.get("type") != "invalid_request_error":
        return False
    message = refusal.get("message")
    return isinstance(message, str) and message.lower().startswith(
        "your credit balance is too low"
    )
