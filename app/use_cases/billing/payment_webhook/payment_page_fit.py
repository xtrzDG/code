"""
Whether the automatic charges a payment page started still fit the
subscription when the page's card or first payment arrives: a page stays
open for hours and its notice can come late, while the owner changes the
plan, pays a period another way or pauses meanwhile.
"""

from collections.abc import Sequence

from typed_time_provider import Microseconds

from app.schemas.constants.billing import InvoiceKind, InvoiceStatus
from app.schemas.constants.subscription_lifecycle import SubscriptionEventKind
from app.schemas.domain.billing import InvoiceDocument, SubscriptionDocument
from app.schemas.domain.payments import PaymentOrderDocument
from app.schemas.domain.subscription_events import SubscriptionEventDocument
from app.schemas.dto.billing import Money
from app.utilities.billing.billing_periods import get_interval_months

# A pause scheduled, called off or ended moves the first automatic charge a
# checkout set up from the pause as it stood when its page opened.
PAUSE_CHANGES: frozenset[SubscriptionEventKind] = frozenset(
    {SubscriptionEventKind.PAUSE_SCHEDULED, SubscriptionEventKind.RESUMED}
)


def is_checkout_schedule_current(
    payment_order: PaymentOrderDocument,
    subscription: SubscriptionDocument,
    invoices: Sequence[InvoiceDocument],
    recurring: Money,
    events: Sequence[SubscriptionEventDocument],
) -> bool:
    """
    Whether a checkout's automatic charges (Pay, the done-for-you trial's
    card page) still fit when its first payment arrives: they are of the
    subscription's billing period and price with tax now
    (`has_current_terms`), no service period but the page's own was paid
    since it opened (their first charge would pay it again; the page's own
    bills paid twice only owe the money back) and no pause was scheduled,
    called off or ended since (their first charge was set from the pause
    as it stood). A cancelled subscription's checkout still fits: paying
    it resumes the subscription.
    """

    others: list[InvoiceDocument] = [
        invoice for invoice in invoices if invoice.id not in payment_order.invoice_ids
    ]
    return (
        has_current_terms(payment_order, subscription, recurring)
        and not is_period_paid_since(others, payment_order.created_at)
        and not is_pause_changed_since(events, subscription, payment_order.created_at)
    )


def has_current_terms(
    payment_order: PaymentOrderDocument,
    subscription: SubscriptionDocument,
    recurring: Money,
) -> bool:
    """
    The page's charges are of the subscription's billing period and of its
    price with tax now (`recurring`), so a plan, period or discount changed
    meanwhile makes them stale.
    """

    return (
        payment_order.recurring_interval_months
        == get_interval_months(subscription.billing_period)
        and payment_order.recurring_amount_minor == recurring.amount_minor
        and payment_order.currency_code == recurring.currency_code
    )


def is_period_paid_since(
    invoices: Sequence[InvoiceDocument], since: Microseconds
) -> bool:
    """A service period was paid after `since` (by any order or by hand)."""

    return any(
        invoice.kind is InvoiceKind.SERVICE_PERIOD
        and invoice.status is InvoiceStatus.PAID
        and invoice.paid_at is not None
        and int(invoice.paid_at) > int(since)
        for invoice in invoices
    )


def is_pause_changed_since(
    events: Sequence[SubscriptionEventDocument],
    subscription: SubscriptionDocument,
    since: Microseconds,
) -> bool:
    """The subscription's pause was scheduled, called off or ended after `since`."""

    return any(
        event.subscription_id == subscription.id
        and event.kind in PAUSE_CHANGES
        and int(event.occurred_at) > int(since)
        for event in events
    )
