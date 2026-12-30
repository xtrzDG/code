from base_pydantic_schemas import ImmutableDTO

from app.schemas.typings.invoicing.booleans import IsPlatformVatRegistered
from app.schemas.typings.invoicing.constrained_strings import (
    BillingAddressText,
    BillingLegalName,
    InvoiceSeries,
    TaxpayerIdentificationNumber,
)
from app.schemas.typings.localization.constrained_strings import (
    CountryCode,
    TimezoneName,
)
from app.schemas.typings.users.constrained_strings import EmailAddress

# Development and tests only: production names its seller itself
# (SELLER_LEGAL_NAME, SELLER_COUNTRY_CODE, SELLER_TIME_ZONE; the startup
# check refuses these defaults there; the live seller is a Georgian
# individual entrepreneur, docs/LAUNCH.md 4.7.1).
DEFAULT_SELLER_LEGAL_NAME: str = "Assistant Workshop"
DEFAULT_SELLER_COUNTRY_CODE: str = "IT"
DEFAULT_SELLER_TIME_ZONE: str = "Europe/Rome"
DEFAULT_INVOICE_SERIES: str = "AW"
# The series of the seller of Stripe payers (STRIPE_SELLER_*: the operator as
# an individual resident in Italy, values on Render only), when one is set;
# the name predates that account and is kept so the numbering continues.
DEFAULT_STRIPE_INVOICE_SERIES: str = "AWUS"


class SellerSettings(ImmutableDTO):
    """
    The platform as the seller on every invoice (SELLER_*): its registered
    name, tax number, address and e-mail, the country whose VAT rules
    apply, the time zone its invoice years and dates follow, the prefix of
    its invoice numbers, and whether it is registered for VAT
    (PLATFORM_VAT_REGISTERED; the seller's country then adds its standard
    rate for buyers there, `app/registries/billing/tax_policy_catalog.py`).
    """

    legal_name: BillingLegalName = BillingLegalName(DEFAULT_SELLER_LEGAL_NAME)
    tax_id: TaxpayerIdentificationNumber | None = None
    address: BillingAddressText | None = None
    email: EmailAddress | None = None
    country_code: CountryCode = CountryCode(DEFAULT_SELLER_COUNTRY_CODE)
    time_zone: TimezoneName = TimezoneName(DEFAULT_SELLER_TIME_ZONE)
    invoice_series: InvoiceSeries = InvoiceSeries(DEFAULT_INVOICE_SERIES)
    is_vat_registered: IsPlatformVatRegistered = False
