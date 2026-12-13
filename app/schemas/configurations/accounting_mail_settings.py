"""The relay is disabled unless both values are present."""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field

from app.schemas.typings.accounting_mail.constrained_strings import ForwardingDomain
from app.schemas.typings.platform.strings import PlatformSecret


class AccountingMailSettings(ImmutableDTO):
    domain: ForwardingDomain | None = None
    signing_key: PlatformSecret | None = Field(default=None, repr=False)
