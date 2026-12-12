"""An AI provider explicitly refused the platform's credentials or credits."""

from app.schemas.exceptions.application_errors import ProviderRejectedMessageError


class AiProviderAccountError(ProviderRejectedMessageError):
    """A provider account needs attention. A transient throttle is a different error."""
