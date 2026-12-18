"""One authenticated attachment. The relay never sends the body of an email."""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field

from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.typings.accounting.constrained_strings import AccountingFileBase64
from app.schemas.typings.accounting_mail.constrained_strings import MailDeliveryId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.users.constrained_strings import EmailAddress


class ForwardedAttachment(ImmutableDTO):
    delivery_id: MailDeliveryId
    recipient: EmailAddress = Field(repr=False)
    verified_sender: EmailAddress = Field(repr=False)
    media_type: AccountingMediaType
    data_base64: AccountingFileBase64 = Field(repr=False)


class MailRoute(ImmutableDTO):
    business_id: BusinessId
    sender: EmailAddress = Field(repr=False)
