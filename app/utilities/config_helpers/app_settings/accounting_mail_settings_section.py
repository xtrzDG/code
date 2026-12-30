"""Optional authenticated attachment relay. Fail closed on partial setup."""

from collections.abc import Mapping

from app.schemas.configurations.accounting_mail_settings import AccountingMailSettings
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.accounting_mail.constrained_strings import ForwardingDomain
from app.schemas.typings.platform.strings import PlatformSecret
from app.utilities.config_helpers.app_settings.environment_variable_readers import (
    optional_text,
)


def read_accounting_mail(variables: Mapping[str, str]) -> AccountingMailSettings:
    domain = optional_text(variables, "DOCUMENTS_MAIL_DOMAIN", ForwardingDomain)
    key = optional_text(variables, "DOCUMENTS_MAIL_SIGNING_KEY", PlatformSecret)
    if (domain is None) != (key is None) or (key is not None and len(key) < 32):
        raise ValidationFailedError(
            "Set DOCUMENTS_MAIL_DOMAIN and DOCUMENTS_MAIL_SIGNING_KEY together "
            "with a dedicated random key of at least 32 characters."
        )
    return AccountingMailSettings(domain=domain, signing_key=key)
