from typed_time_provider import Microseconds, WallClock

from app.contracts.invoicing import (
    BillingProfileRepoContract,
    InvoiceCounterRepoContract,
    InvoiceIssuingFacilitatorContract,
    TaxPolicyRegistryContract,
)
from app.contracts.payment_methods import PaymentProviderRegistryContract
from app.schemas.configurations.seller_settings import SellerSettings
from app.schemas.constants.invoicing import TaxTreatment
from app.schemas.constants.payments import PaymentProvider
from app.schemas.domain.billing import InvoiceDocument
from app.schemas.domain.billing_profiles import InvoiceParty
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.billing import Money
from app.schemas.dto.invoicing import TaxDecision, TaxedAmount
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.invoicing.constrained_integers import (
    InvoiceSequenceNumber,
    InvoiceYear,
    TaxRateBasisPoints,
)
from app.schemas.typings.invoicing.constrained_strings import InvoiceNumber
from app.utilities.billing.billing_periods import to_local_datetime
from app.utilities.billing.invoice_parties import (
    build_buyer_party,
    build_seller_party,
    build_tax_buyer,
)
from app.utilities.billing.invoicing_keys import build_invoice_number
from app.utilities.billing.tax_math import add_tax, extract_tax

NO_TAX: TaxRateBasisPoints = TaxRateBasisPoints(0)


class InvoiceIssuingFacilitator(InvoiceIssuingFacilitatorContract):
    """
    Makes an invoice the accountant's invoice when it is issued: the next
    number of the seller's series in the year of its issue (in the seller's
    time zone), the seller (SELLER_*) and the buyer (the business's billing
    details, else its name and country) copied as they are now, and the
    VAT the tax policy decides for that buyer added on top of the price.

    A business that pays through Stripe buys from the seller of Stripe
    payers (STRIPE_SELLER_*) when one is set: the holder of the Stripe
    account receives its money, so it issues the invoice, in its own
    series and without VAT. Everyone else buys from SELLER_*.
    """

    def __init__(
        self,
        billing_profile_repo: BillingProfileRepoContract,
        invoice_counter_repo: InvoiceCounterRepoContract,
        tax_policy_registry: TaxPolicyRegistryContract,
        seller: SellerSettings,
        wall_clock: WallClock[Microseconds],
        stripe_seller: SellerSettings | None = None,
        payment_provider_registry: PaymentProviderRegistryContract | None = None,
    ) -> None:
        self._wall_clock: WallClock[Microseconds] = wall_clock
        self._billing_profile_repo: BillingProfileRepoContract = billing_profile_repo
        self._invoice_counter_repo: InvoiceCounterRepoContract = invoice_counter_repo
        self._tax_policy_registry: TaxPolicyRegistryContract = tax_policy_registry
        self._seller: SellerSettings = seller
        self._stripe_seller: SellerSettings | None = stripe_seller
        self._payment_provider_registry: PaymentProviderRegistryContract | None = (
            payment_provider_registry
        )

    def price_with_tax(self, business: BusinessDocument, net: Money) -> TaxedAmount:
        return add_tax(net, self._decide(business, self._buyer(business)))

    def issue(
        self,
        business: BusinessDocument,
        invoice: InvoiceDocument,
        *,
        charged: Money | None = None,
    ) -> InvoiceDocument:
        if invoice.number is not None:
            return invoice

        buyer: InvoiceParty = self._buyer(business)
        decision: TaxDecision = self._decide(business, buyer)
        seller: SellerSettings = self._seller_of(business)
        taxed: TaxedAmount = (
            add_tax(
                Money(
                    amount_minor=invoice.amount_minor,
                    currency_code=invoice.currency_code,
                ),
                decision,
            )
            if charged is None or charged.currency_code != invoice.currency_code
            else extract_tax(charged, decision)
        )
        return invoice.model_copy(
            update={
                "number": self._take_number(seller, invoice),
                "seller": build_seller_party(seller),
                "buyer": buyer,
                "subtotal_minor": taxed.subtotal.amount_minor,
                "tax_rate_basis_points": taxed.decision.rate_basis_points,
                "tax_minor": taxed.tax.amount_minor,
                "tax_treatment": taxed.decision.treatment,
                "amount_minor": taxed.total.amount_minor,
            }
        )

    def complete(
        self, business: BusinessDocument, invoice: InvoiceDocument
    ) -> InvoiceDocument:
        if invoice.number is not None:
            return invoice

        seller: SellerSettings = self._seller_of(business)
        return invoice.model_copy(
            update={
                "number": self._take_number(seller, invoice),
                "seller": build_seller_party(seller),
                "buyer": self._buyer(business),
                "subtotal_minor": invoice.amount_minor,
                "tax_rate_basis_points": NO_TAX,
                "tax_minor": MoneyAmountMinor(0),
                "tax_treatment": TaxTreatment.NOT_REGISTERED,
            }
        )

    def _buyer(self, business: BusinessDocument) -> InvoiceParty:
        return build_buyer_party(
            business, self._billing_profile_repo.get_by_business(business.id)
        )

    def _decide(self, business: BusinessDocument, buyer: InvoiceParty) -> TaxDecision:
        if self._pays_stripe_seller(business):
            # The seller of Stripe payers is not registered for VAT.
            return TaxDecision(
                treatment=TaxTreatment.NOT_REGISTERED, rate_basis_points=NO_TAX
            )

        return self._tax_policy_registry.decide(build_tax_buyer(buyer))

    def _seller_of(self, business: BusinessDocument) -> SellerSettings:
        if self._stripe_seller is not None and self._pays_stripe_seller(business):
            return self._stripe_seller

        return self._seller

    def _pays_stripe_seller(self, business: BusinessDocument) -> bool:
        return (
            self._stripe_seller is not None
            and self._payment_provider_registry is not None
            and self._payment_provider_registry.select(business.country_code)
            is PaymentProvider.STRIPE
        )

    def _take_number(
        self, seller: SellerSettings, invoice: InvoiceDocument
    ) -> InvoiceNumber:
        year = InvoiceYear(to_local_datetime(invoice.created_at, seller.time_zone).year)
        sequence: InvoiceSequenceNumber = self._invoice_counter_repo.take_next(
            seller.invoice_series, year, self._wall_clock.now_unix()
        )
        return build_invoice_number(seller.invoice_series, year, sequence)
