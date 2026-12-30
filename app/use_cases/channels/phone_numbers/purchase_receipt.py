"""One receipt links the request, the carrier's inventory and the local rental."""

from typed_time_provider import Microseconds

from app.contracts.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentRepoContract,
)
from app.contracts.phone_numbers import PhoneNumberProvisionerAdapterContract
from app.schemas.domain.phone_number_purchase_intents import (
    PhoneNumberPurchaseIntentDocument,
)
from app.schemas.dto.phone_numbers.provisioning import (
    PhoneNumberPurchase,
    ProvisionedPhoneNumber,
)
from app.schemas.exceptions.phone_number_errors import PhoneNumberUnavailableError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.localization.constrained_strings import E164PhoneNumber
from app.schemas.typings.telephony.constrained_strings import (
    PhoneNumberLabel,
    RentedLineNumber,
)


def carrier_purchase(intent: PhoneNumberPurchaseIntentDocument) -> PhoneNumberPurchase:
    return PhoneNumberPurchase(
        phone_number=E164PhoneNumber(str(intent.phone_number)),
        label=PhoneNumberLabel(str(intent.id)),
    )


def purchase_with_receipt(
    intents: PhoneNumberPurchaseIntentRepoContract,
    provisioner: PhoneNumberProvisionerAdapterContract,
    business_id: BusinessId,
    phone_number: E164PhoneNumber,
    now: Microseconds,
) -> tuple[PhoneNumberPurchaseIntentDocument, ProvisionedPhoneNumber]:
    # The session-held phone line lock permits each write to commit independently.
    intent = PhoneNumberPurchaseIntentDocument(
        carrier_account_sid=provisioner.carrier_account(),
        renting_business_id=business_id,
        phone_number=RentedLineNumber(str(phone_number)),
        created_at=now,
        updated_at=now,
    )
    intents.save(intent)
    try:
        return intent, provisioner.buy_number(carrier_purchase(intent))
    except PhoneNumberUnavailableError:
        # A definitive refusal. Timeouts and all uncertain outcomes retain the receipt.
        intents.discard(intent.id)
        raise
