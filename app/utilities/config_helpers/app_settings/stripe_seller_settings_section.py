"""
STRIPE_SELLER_LEGAL_NAME, STRIPE_SELLER_ADDRESS, STRIPE_SELLER_COUNTRY_CODE,
STRIPE_SELLER_TIME_ZONE, STRIPE_SELLER_TAX_ID, STRIPE_SELLER_EMAIL and
STRIPE_SELLER_INVOICE_SERIES: the seller on the invoices of businesses that
pay through Stripe, when the Stripe account belongs to someone other than
the seller of SELLER_* (docs/LAUNCH.md 4.7.1): live, the operator as an
individual resident in Italy, the holder of the Italian Stripe account
(name, Italian address, optional codice fiscale, IT, Europe/Rome), set on
Render only. Unset, SELLER_* sells to everyone.
"""

from collections.abc import Mapping
from typing import TypedDict

from app.schemas.configurations.seller_settings import (
    DEFAULT_STRIPE_INVOICE_SERIES,
    SellerSettings,
)
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.invoicing.constrained_strings import (
    BillingAddressText,
    BillingLegalName,
    InvoiceSeries,
    TaxpayerIdentificationNumber,
)
from app.schemas.typings.localization.constrained_strings import CountryCode
from app.schemas.typings.users.constrained_strings import EmailAddress
from app.utilities.config_helpers.app_settings.environment_variable_readers import (
    optional_setting,
    parse_setting,
    read_text,
)
from app.utilities.config_helpers.app_settings.seller_settings_section import (
    read_time_zone,
)

# Named together: an invoice without one of them names no seller.
STRIPE_SELLER_REQUIRED_VARIABLES: tuple[str, ...] = (
    "STRIPE_SELLER_LEGAL_NAME",
    "STRIPE_SELLER_ADDRESS",
    "STRIPE_SELLER_COUNTRY_CODE",
    "STRIPE_SELLER_TIME_ZONE",
)


class StripeSellerSettingsSection(TypedDict):
    """The `AppSettings` field of the seller of Stripe payers."""

    stripe_seller: SellerSettings | None


def read_stripe_seller_settings(
    environment_variables: Mapping[str, str],
    main_series: InvoiceSeries,
) -> StripeSellerSettingsSection:
    """
    None while none of the STRIPE_SELLER_* identity is set. The seller is
    never VAT-registered here (it charges no VAT), and its invoices count
    in their own series, since one series belongs to one seller.

    Raises:
        ValidationFailedError: only some of the identity is set, a value
            has the wrong form, or the series is the one of SELLER_*.
    """

    present: list[str] = [
        variable_name
        for variable_name in STRIPE_SELLER_REQUIRED_VARIABLES
        if environment_variables.get(variable_name, "").strip() != ""
    ]
    if not present:
        return StripeSellerSettingsSection(stripe_seller=None)

    missing: list[str] = [
        variable_name
        for variable_name in STRIPE_SELLER_REQUIRED_VARIABLES
        if variable_name not in present
    ]
    if missing:
        raise ValidationFailedError(
            "The seller of Stripe payers needs all of "
            f"{', '.join(STRIPE_SELLER_REQUIRED_VARIABLES)}; "
            f"missing: {', '.join(missing)}."
        )

    series: InvoiceSeries = parse_setting(
        "STRIPE_SELLER_INVOICE_SERIES",
        read_text(
            environment_variables,
            "STRIPE_SELLER_INVOICE_SERIES",
            DEFAULT_STRIPE_INVOICE_SERIES,
        ).upper(),
        InvoiceSeries,
    )
    if series == main_series:
        raise ValidationFailedError(
            "STRIPE_SELLER_INVOICE_SERIES must differ from SELLER_INVOICE_SERIES: "
            "each seller numbers its invoices in its own series."
        )

    return StripeSellerSettingsSection(
        stripe_seller=SellerSettings(
            legal_name=parse_setting(
                "STRIPE_SELLER_LEGAL_NAME",
                environment_variables["STRIPE_SELLER_LEGAL_NAME"].strip(),
                BillingLegalName,
            ),
            tax_id=optional_setting(
                environment_variables,
                "STRIPE_SELLER_TAX_ID",
                TaxpayerIdentificationNumber,
            ),
            address=parse_setting(
                "STRIPE_SELLER_ADDRESS",
                environment_variables["STRIPE_SELLER_ADDRESS"].strip(),
                lambda raw: BillingAddressText(raw.replace("\\n", "\n")),
            ),
            email=optional_setting(
                environment_variables,
                "STRIPE_SELLER_EMAIL",
                lambda raw: EmailAddress(raw.lower()),
            ),
            country_code=parse_setting(
                "STRIPE_SELLER_COUNTRY_CODE",
                environment_variables["STRIPE_SELLER_COUNTRY_CODE"].strip().upper(),
                CountryCode,
            ),
            time_zone=parse_setting(
                "STRIPE_SELLER_TIME_ZONE",
                environment_variables["STRIPE_SELLER_TIME_ZONE"].strip(),
                read_time_zone,
            ),
            invoice_series=series,
            is_vat_registered=False,
        )
    )
