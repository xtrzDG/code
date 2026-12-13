"""What a checkout collects: whether the service itself is unpaid, the order line."""

from typed_time_provider import Microseconds

from app.schemas.constants.billing import InvoiceKind, SubscriptionStatus
from app.schemas.domain.billing import InvoiceDocument, SubscriptionDocument
from app.schemas.typings.billing.strings import InvoiceDescription
from app.use_cases.shared.billing_records import find_covering_paid_invoice


def is_service_unpaid(
    subscription: SubscriptionDocument,
    invoices: list[InvoiceDocument],
    open_invoices: list[InvoiceDocument],
    now: Microseconds,
) -> bool:
    """
    Only other bills (e.g. minutes above the package) are open while the
    subscription is not active and no paid period or running trial
    covers now: the service itself must be paid too, or paying would
    not restore it. An active subscription is renewed by its automatic
    charges instead.
    """

    if any(invoice.kind is InvoiceKind.SERVICE_PERIOD for invoice in open_invoices):
        return False
    if subscription.status is SubscriptionStatus.ACTIVE:
        return False
    trial_end = subscription.trial_ends_at
    if trial_end is not None and now < trial_end:
        # A card page or a change of billing period can leave only the assisted
        # setup invoice open. Checkout still prepays the first uncovered period.
        return any(
            invoice.kind is InvoiceKind.SETUP_FEE for invoice in open_invoices
        ) and (find_covering_paid_invoice(invoices, trial_end) is None)
    return find_covering_paid_invoice(invoices, now) is None


def select_order_description(invoices: list[InvoiceDocument]) -> InvoiceDescription:
    """The service-period line when there is one, else the first invoice line."""

    for invoice in invoices:
        if invoice.kind is InvoiceKind.SERVICE_PERIOD:
            return invoice.description

    return invoices[0].description
