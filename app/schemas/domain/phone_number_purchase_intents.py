"""Outstanding purchases in the platform's carrier account."""

from base_pydantic_schemas import BaseDocument
from pydantic import Field

from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.messaging.constrained_strings import TwilioAccountSid
from app.schemas.typings.telephony.constrained_strings import RentedLineNumber
from app.schemas.typings.telephony.prefixed_id import PhoneNumberId
from app.schemas.typings.telephony.strings import ProviderPhoneNumberId


class PhoneNumberPurchaseIntentDocument(BaseDocument):
    """The same unique id labels the purchase at the carrier and keys its final rental.

    A platform receipt outlives tenant erasure until the purchased resource is
    accounted for. The account SID binds both purchase and return to the
    same inventory. Once an orphan is verified, keep its immutable carrier SID
    before attempting release so an indeterminate DELETE is safe to repeat.
    """

    id: PhoneNumberId = Field(default_factory=PhoneNumberId)
    carrier_account_sid: TwilioAccountSid
    renting_business_id: BusinessId
    phone_number: RentedLineNumber
    releasing_sid: ProviderPhoneNumberId | None = None
