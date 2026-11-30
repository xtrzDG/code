"""
Whether the automatic charges a payment page started still fit the
subscription when the page's card or first payment arrives: a page stays
open for hours and its notice can come late, while the owner changes the
plan, pays a period another way, pauses, cancels or closes the business
meanwhile.
"""

from collections.abc import Sequence

from typed_time_provider import Microseconds

from app.schemas.constants.billing import InvoiceKind, InvoiceStatus
from app.schemas.constants.business_closures import BusinessClosureReason
from app.schemas.constants.subscription_lifecycle import SubscriptionEventKind
from app.schemas.domain.billing import InvoiceDocument, SubscriptionDocument
from app.schemas.domain.business_closures import BusinessClosureDocument
from app.schemas.domain.payments import PaymentOrderDocument
from app.schemas.domain.subscription_events import SubscriptionEventDocument
from app.schemas.dto.billing import Money
from app.use_cases.billing.payment_webhook.payment_order_rules import (
    build_order_reference,
)
from app.utilities.billing.billing_periods import get_interval_months

# What an owner did that moves or ends the charges a page set up: a pause
# scheduled, a pause called off or ended early, a cancellation. The pause
# job's own end of a pause on time (a step with no actor) moves nothing: a
# page opened during the pause starts its charges at the pause's end.
OWNER_CHANGES: frozenset[SubscriptionEventKind] = frozenset(
    {
        SubscriptionEventKind.PAUSE_SCHEDULED,
        SubscriptionEventKind.RESUMED,
        SubscriptionEventKind.CANCELLED,
    }
)


def is_checkout_schedule_current(
    payment_order: PaymentOrderDocument,
    subscription: SubscriptionDocument,
    invoices: Sequence[InvoiceDocument],
    recurring: Money,
    events: Sequence[SubscriptionEventDocument],
    closure: BusinessClosureDocument | None,
) -> bool:
    """
    Whether a checkout's automatic charges (Pay, the done-for-you trial's
    card page) still fit when its first payment arrives: they already run
    (a repeated attempt keeps them), or they are of the subscription's
    billing period and price with tax now (`has_current_terms`), no
    service period billed since the page opened was paid but its own
    (their first charge would pay it again; the page's own bills paid twice
    only owe the money back), and the owner has not paused, ended a pause
    early, cancelled (`is_changed_by_owner_since`) nor closed the business
    since (`is_closed_by_owner_since`).
    """

    if is_schedule_adopted(payment_order, subscription):
        return True

    others: list[InvoiceDocument] = [
        invoice for invoice in invoices if invoice.id not in payment_order.invoice_ids
    ]
    return (
        has_current_terms(payment_order, subscription, recurring)
        and not is_period_paid_since(others, payment_order.created_at)
        and not is_changed_by_owner_since(
            events, subscription, payment_order.created_at
        )
        and not is_closed_by_owner_since(closure, payment_order.created_at)
    )


def is_schedule_adopted(
    payment_order: PaymentOrderDocument, subscription: SubscriptionDocument
) -> bool:
    """The order's charges are the subscription's already (an earlier attempt)."""

    return subscription.provider_reference == build_order_reference(payment_order)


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
    """
    A service period billed after `since` is paid: a renewal of the earlier
    charges, or a month paid ahead. A period billed before (paid ahead,
    open, or declined and being retried) was counted when the page set its
    first charge, so paying it later moves nothing.
    """

    return any(
        invoice.kind is InvoiceKind.SERVICE_PERIOD
        and invoice.status is InvoiceStatus.PAID
        and int(invoice.created_at) > int(since)
        for invoice in invoices
    )


def is_changed_by_owner_since(
    events: Sequence[SubscriptionEventDocument],
    subscription: SubscriptionDocument,
    since: Microseconds,
) -> bool:
    """The owner paused, ended a pause early or cancelled after `since`."""

    return any(
        event.subscription_id == subscription.id
        and event.kind in OWNER_CHANGES
        and event.actor_id is not None
        and int(event.occurred_at) > int(since)
        for event in events
    )


def is_closed_by_owner_since(
    closure: BusinessClosureDocument | None, since: Microseconds
) -> bool:
    """
    The owner closed the business after `since`: nothing is charged while it
    closes. A closure for non-payment is not one: paying again keeps the
    business.
    """

    return (
        closure is not None
        and closure.reason is BusinessClosureReason.OWNER_REQUEST
        and closure.cancelled_at is None
        and int(closure.requested_at) > int(since)
    )
