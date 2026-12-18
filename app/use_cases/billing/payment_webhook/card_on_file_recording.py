"""
The card on file: what a provider says about the card it saved for the
automatic charges of a payment order (with the first payment, through a
card setup, or replaced through the provider's own page).
"""

from app.contracts.billing import (
    PaymentGatewayAdapterContract,
    PaymentOrderRepoContract,
)
from app.contracts.secret_cipher import SecretCipherAdapterContract
from app.schemas.constants.payments import (
    PaymentOrderPurpose,
    PaymentStatus,
    PaymentWebhookOutcome,
)
from app.schemas.domain.billing import InvoiceDocument, SubscriptionDocument
from app.schemas.domain.payment_methods import PaymentMethodSummary
from app.schemas.domain.payments import PaymentOrderDocument
from app.schemas.dto.billing import Money
from app.schemas.dto.payments import PaymentMethodNotice, PaymentNotification
from app.schemas.typings.billing.strings import PaymentNotificationKey
from app.schemas.typings.channels.strings import ChannelSecret
from app.use_cases.billing.card_on_file.card_on_file_views import takes_card_setup
from app.use_cases.billing.payment_webhook.checkout_payment_settlement import (
    replace_charge_schedule,
)
from app.use_cases.billing.payment_webhook.payment_order_rules import (
    FINAL_ORDER_STATUSES,
    build_order_reference,
    stop_stray_schedule,
)
from app.use_cases.billing.payment_webhook.payment_page_fit import (
    has_current_terms,
    is_period_paid_since,
    is_schedule_adopted,
)

CARD_NOTICE_SUFFIX: str = "card"


def build_card_notice_key(notice: PaymentMethodNotice) -> PaymentNotificationKey:
    """One key per provider event that saved a card: each is applied once."""

    return PaymentNotificationKey(f"{notice.event_reference}:{CARD_NOTICE_SUFFIX}")


def record_card_references(
    notice: PaymentMethodNotice,
    payment_order: PaymentOrderDocument,
    secret_cipher: SecretCipherAdapterContract,
) -> None:
    """
    The provider's references of what the order started (Stripe's
    subscription and customer) and the card's token, sealed with the
    platform's key ring (Flitt's rectoken, for the retries).
    """

    if notice.schedule_reference is not None:
        payment_order.schedule_reference = notice.schedule_reference

    if notice.customer_reference is not None:
        payment_order.customer_reference = notice.customer_reference

    if notice.card_token is not None:
        payment_order.sealed_card_token = secret_cipher.encrypt(
            ChannelSecret(str(notice.card_token))
        )


def is_pending_card_setup(payment_order: PaymentOrderDocument) -> bool:
    return (
        payment_order.purpose is PaymentOrderPurpose.CARD_SETUP
        and not payment_order.is_initial_payment_settled
    )


def apply_card_setup(
    payment_gateway: PaymentGatewayAdapterContract,
    payment_order_repo: PaymentOrderRepoContract,
    payment_order: PaymentOrderDocument,
    subscription: SubscriptionDocument,
    invoices: list[InvoiceDocument],
    recurring: Money,
) -> PaymentWebhookOutcome:
    """
    A card setup saved its card: its charges take over (APPLIED) when its
    page still fits the subscription or they already did (a repeated
    attempt), else they stop at once (IGNORED).
    """

    if not (
        is_schedule_adopted(payment_order, subscription)
        or is_card_setup_current(payment_order, subscription, invoices, recurring)
    ):
        refuse_card_setup(payment_gateway, payment_order)
        return PaymentWebhookOutcome.IGNORED

    settle_card_setup(payment_gateway, payment_order_repo, payment_order, subscription)
    return PaymentWebhookOutcome.APPLIED


def is_card_setup_current(
    payment_order: PaymentOrderDocument,
    subscription: SubscriptionDocument,
    invoices: list[InvoiceDocument],
    recurring: Money,
) -> bool:
    """
    Whether a card setup's page still fits the subscription when its card
    arrives (the page stays open for hours, and its notice can come late):
    the subscription still takes a card setup (`takes_card_setup`: not
    cancelled, paused or with a pause scheduled, nor past due at Stripe or
    with no charges running),
    no service period billed since the page opened was paid (a renewal of
    the earlier charges, a month paid ahead in the trial: the new card's
    first charge would pay it again; a declined period that Flitt's retries
    pay was billed before and moves nothing), and its price with tax and
    billing period are still those the page's charges were set up for
    (`has_current_terms`).
    """

    return (
        takes_card_setup(subscription)
        and not is_period_paid_since(invoices, payment_order.created_at)
        and has_current_terms(payment_order, subscription, recurring)
    )


def settle_card_setup(
    payment_gateway: PaymentGatewayAdapterContract,
    payment_order_repo: PaymentOrderRepoContract,
    payment_order: PaymentOrderDocument,
    subscription: SubscriptionDocument,
) -> None:
    """
    A card setup saved its card: its automatic charges become the
    subscription's (those of an earlier checkout stop). Nothing is paid,
    so no invoice changes.
    """

    replace_charge_schedule(
        payment_gateway, payment_order_repo, payment_order, subscription
    )
    payment_order.is_initial_payment_settled = True
    payment_order.status = PaymentStatus.APPROVED


def refuse_card_setup(
    payment_gateway: PaymentGatewayAdapterContract,
    payment_order: PaymentOrderDocument,
) -> None:
    """
    A card setup that no longer fits (`is_card_setup_current`): the
    automatic charges its page started stop at once and its card is not
    kept, so the subscription's own charges, if any, run on. A later
    charge of the stopped schedule is a stray one (refunded).
    """

    stop_stray_schedule(payment_gateway, payment_order)
    payment_order.is_initial_payment_settled = True
    payment_order.status = PaymentStatus.EXPIRED


def is_card_setup_verification(
    notification: PaymentNotification, payment_order: PaymentOrderDocument
) -> bool:
    """
    The card setup's own verification (Flitt charges nothing for it), not
    an automatic charge of its schedule nor a retry.
    """

    return (
        payment_order.purpose is PaymentOrderPurpose.CARD_SETUP
        and notification.parent_order_reference is None
        and not notification.is_retry
        and str(notification.order_reference) == str(payment_order.id)
    )


def record_verification_status(
    notification: PaymentNotification, payment_order: PaymentOrderDocument
) -> None:
    """
    The card setup's own verification records its status until the card
    it saved settles the setup (APPROVED, or EXPIRED when its page no
    longer fit: a refused setup stays refused).
    """

    if (
        not payment_order.is_initial_payment_settled
        and payment_order.status not in FINAL_ORDER_STATUSES
    ):
        payment_order.status = notification.status


def keep_current_card(
    subscription: SubscriptionDocument,
    payment_order: PaymentOrderDocument,
    summary: PaymentMethodSummary,
) -> bool:
    """
    The card becomes the subscription's card on file (True) when the
    order's charges are the ones that run, unless a newer card was saved
    already (an older event that arrives late).
    """

    if subscription.provider_reference != build_order_reference(payment_order):
        return False

    current: PaymentMethodSummary | None = subscription.payment_method_summary
    if current is not None and int(current.saved_at) > int(summary.saved_at):
        return False

    subscription.payment_method_summary = summary
    return True
