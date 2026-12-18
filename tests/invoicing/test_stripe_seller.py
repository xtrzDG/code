"""
A business that pays through Stripe buys from the holder of the Stripe
account (STRIPE_SELLER_*), in that seller's own series and without VAT;
everyone else buys from SELLER_*. Unset, SELLER_* sells to everyone.
"""

import pytest

from app.facilitators.invoicing.invoice_issuing_facilitator import (
    InvoiceIssuingFacilitator,
)
from app.schemas.configurations.seller_settings import SellerSettings
from app.schemas.constants.billing import InvoiceKind
from app.schemas.constants.invoicing import TaxTreatment
from app.schemas.constants.payments import PaymentProvider
from app.schemas.domain.billing import InvoiceDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.billing import Money
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.billing.strings import InvoiceDescription
from app.schemas.typings.invoicing.constrained_strings import InvoiceSeries
from app.schemas.typings.localization.constrained_strings import CountryCode
from app.utilities.config_helpers.app_settings.stripe_seller_settings_section import (
    read_stripe_seller_settings,
)
from tests.billing.paid_world import PaidWorld
from tests.invoicing.invoicing_world import build_seller_trial

# The holder of the Italian Stripe account, an individual resident in Italy
# (the live values are set on Render only; this address is made up).
STRIPE_SELLER: dict[str, str] = {
    "STRIPE_SELLER_LEGAL_NAME": "Danila Goncharov",
    "STRIPE_SELLER_ADDRESS": "Via Esempio 1\\n00100 Roma RM\\nItalia",
    "STRIPE_SELLER_COUNTRY_CODE": "it",
    "STRIPE_SELLER_TIME_ZONE": "Europe/Rome",
}
MAIN_SERIES: InvoiceSeries = InvoiceSeries("AW")


class StripeInTheUnitedStates:
    """Stripe charges businesses in the United States, Flitt the rest."""

    def select(self, country_code: CountryCode) -> PaymentProvider:
        if str(country_code) == "US":
            return PaymentProvider.STRIPE

        return PaymentProvider.FLITT


def test_no_stripe_seller_is_read_while_none_of_it_is_set() -> None:
    assert read_stripe_seller_settings({}, MAIN_SERIES)["stripe_seller"] is None


def test_the_stripe_seller_is_read_in_its_own_series_without_vat() -> None:
    seller = read_stripe_seller_settings(
        {**STRIPE_SELLER, "STRIPE_SELLER_TAX_ID": "TSTTST00A01H501U"}, MAIN_SERIES
    )["stripe_seller"]

    assert seller is not None
    assert str(seller.legal_name) == "Danila Goncharov"
    assert str(seller.address) == "Via Esempio 1\n00100 Roma RM\nItalia"
    assert str(seller.country_code) == "IT"
    assert str(seller.time_zone) == "Europe/Rome"
    assert str(seller.tax_id) == "TSTTST00A01H501U"
    assert str(seller.invoice_series) == "AWUS"
    assert seller.is_vat_registered is False


@pytest.mark.parametrize("left_out", sorted(STRIPE_SELLER))
def test_a_partial_stripe_seller_names_what_is_missing(left_out: str) -> None:
    partial = {name: value for name, value in STRIPE_SELLER.items() if name != left_out}

    with pytest.raises(ValidationFailedError, match=left_out):
        read_stripe_seller_settings(partial, MAIN_SERIES)


def test_the_stripe_seller_may_not_share_the_main_series() -> None:
    with pytest.raises(ValidationFailedError, match="STRIPE_SELLER_INVOICE_SERIES"):
        read_stripe_seller_settings(
            {**STRIPE_SELLER, "STRIPE_SELLER_INVOICE_SERIES": "aw"}, MAIN_SERIES
        )


def issuing_with_stripe_seller(
    world: PaidWorld, stripe_seller: SellerSettings | None
) -> InvoiceIssuingFacilitator:
    testbed = world.testbed
    return InvoiceIssuingFacilitator(
        billing_profile_repo=testbed.invoicing.billing_profile_repo,
        invoice_counter_repo=testbed.invoicing.invoice_counter_repo,
        tax_policy_registry=testbed.invoicing.tax_policy_registry,
        seller=testbed.settings.seller,
        wall_clock=testbed.clock.wall_clock,
        stripe_seller=stripe_seller,
        payment_provider_registry=StripeInTheUnitedStates(),
    )


def draft_for(business: BusinessDocument) -> InvoiceDocument:
    return InvoiceDocument(
        business_id=business.id,
        kind=InvoiceKind.USAGE_OVERAGE,
        description=InvoiceDescription("Call minutes above the package"),
        amount_minor=MoneyAmountMinor(10_000),
        currency_code=business.currency_code,
        period_start=business.created_at,
        period_end=business.created_at,
        created_at=business.created_at,
        updated_at=business.created_at,
    )


def test_a_stripe_payer_buys_from_the_stripe_seller_and_the_rest_from_seller() -> None:
    world = build_seller_trial(is_vat_registered=True)
    stripe_seller = read_stripe_seller_settings(STRIPE_SELLER, MAIN_SERIES)[
        "stripe_seller"
    ]
    issuing = issuing_with_stripe_seller(world, stripe_seller)
    georgian: BusinessDocument = world.business
    american: BusinessDocument = georgian.model_copy(
        update={"country_code": CountryCode("US")}
    )

    in_georgia = issuing.issue(georgian, draft_for(georgian))
    in_the_us = issuing.issue(american, draft_for(american))

    assert in_georgia.seller is not None and in_the_us.seller is not None
    assert str(in_georgia.seller.legal_name) == "Assistant Workshop LLC"
    assert str(in_georgia.number).startswith("AW-")
    assert in_georgia.tax_treatment is TaxTreatment.STANDARD
    assert str(in_the_us.seller.legal_name) == "Danila Goncharov"
    assert str(in_the_us.seller.country_code) == "IT"
    assert str(in_the_us.number).startswith("AWUS-")
    assert str(in_the_us.number).endswith("-000001")
    assert in_the_us.tax_treatment is TaxTreatment.NOT_REGISTERED
    assert int(in_the_us.tax_minor or 0) == 0
    assert int(in_the_us.amount_minor) == 10_000
    net = Money(
        amount_minor=MoneyAmountMinor(10_000), currency_code=american.currency_code
    )
    assert int(issuing.price_with_tax(american, net).total.amount_minor) == 10_000


def test_without_a_stripe_seller_everyone_buys_from_seller() -> None:
    world = build_seller_trial(is_vat_registered=False)
    issuing = issuing_with_stripe_seller(world, None)
    american: BusinessDocument = world.business.model_copy(
        update={"country_code": CountryCode("US")}
    )

    issued = issuing.issue(american, draft_for(american))

    assert issued.seller is not None
    assert str(issued.seller.legal_name) == "Assistant Workshop LLC"
    assert str(issued.number).startswith("AW-")
