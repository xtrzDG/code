"""An AI provider explicitly refused the platform's credentials or credits."""

from app.schemas.exceptions.application_errors import (
    ExternalServiceError,
    ProviderRejectedMessageError,
)


class AiProviderAccountError(ProviderRejectedMessageError):
    """A provider account needs attention. A transient throttle is a different error."""


class AiModelAccessError(ExternalServiceError):
    """
    The provider does not serve the configured model to the platform's key
    (HTTP 403 or 404): a project without access to the model, or a retired
    model. Every call fails until someone fixes the account or the pin, so
    it pages like a refused account; the fallback model still answers.
    """
