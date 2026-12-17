"""What the platform team hears about a new owner's payment."""

from base_pydantic_schemas import ImmutableDTO

from app.schemas.constants.payments import PaymentProvider
from app.schemas.dto.billing import Money
from app.schemas.typings.billing.booleans import IsLiveMode
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.businesses.strings import BusinessName


class PaymentNotice(ImmutableDTO):
    """
    A provider's payment that paid a business's invoices: whose, how much,
    through which provider and in which mode (None: not known).
    """

    business_id: BusinessId
    business_name: BusinessName | None = None
    amount: Money | None = None
    provider: PaymentProvider
    is_live_mode: IsLiveMode | None = None
