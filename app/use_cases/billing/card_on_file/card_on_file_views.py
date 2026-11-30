"""The card on file as the billing page shows it, and when it may change."""

from typed_time_provider import Microseconds

from app.contracts.payment_methods import PaymentProviderRegistryContract
from app.schemas.constants.billing import InvoiceKind, SubscriptionStatus
from app.schemas.constants.payments import PaymentProvider
from app.schemas.domain.billing import InvoiceDocument, SubscriptionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.payment_methods import PaymentMethodSummary
from app.schemas.dto.payment_methods import PaymentCardView
from app.schemas.typings.billing.constrained_integers import TrialCardPromptDayOffset
from app.use_cases.billing.card_on_file.card_setup_terms import find_first_charge_at
from app.use_cases.shared.billing_records import list_open_invoices
from app.utilities.billing.billing_periods import add_local_days

# "Save card" is asked for from day 10 of a trial (nine full days in).
TRIAL_CARD_PROMPT_DAY_OFFSET: TrialCardPromptDayOffset = TrialCardPromptDayOffset(9)
# A card setup's page must be finished before its first automatic charge:
# Stripe's page expires 10 minutes before it and lives at least 35 minutes
# (stripe_checkout_parameters), so no page opens when that charge is
# nearer than this; the spare quarter of an hour covers the time between
# this check and the page's creation.
CARD_SETUP_LEAD_MICROSECONDS: int = 60 * 60 * 1_000_000


def select_card_provider(
    registry: PaymentProviderRegistryContract,
    business: BusinessDocument,
    subscription: SubscriptionDocument | None,
) -> PaymentProvider:
    """Who charges the card: the running schedule's provider, else the region's."""

    if (
        subscription is not None
        and subscription.provider_reference is not None
        and subscription.payment_provider is not None
    ):
        return subscription.payment_provider

    return registry.select(business.country_code)


def build_card_view(summary: PaymentMethodSummary | None) -> PaymentCardView | None:
    if summary is None:
        return None

    return PaymentCardView(
        brand=summary.brand,
        last_digits=summary.last_digits,
        expiry_month=summary.expiry_month,
        expiry_year=summary.expiry_year,
        saved_at=summary.saved_at,
    )


def takes_card_setup(subscription: SubscriptionDocument) -> bool:
    """
    Whether a new card may take over the subscription's automatic charges:
    in a trial or a paid subscription, and while Flitt retries a declined
    charge (past due with the charges still running: the retries and the
    next charges use the new card). Not while a pause is scheduled or runs
    (it stopped the charges), and not while the subscription is past due
    at Stripe: Stripe's retries pay the invoice of the Stripe subscription
    that runs, with its card, and a new card starts another subscription,
    which that invoice is not part of; paying the bill saves the card.
    """

    if subscription.pause_starts_at is not None:
        return False

    match subscription.status:
        case SubscriptionStatus.TRIALING | SubscriptionStatus.ACTIVE:
            return True
        case SubscriptionStatus.PAST_DUE:
            return (
                subscription.provider_reference is not None
                and subscription.payment_provider is not PaymentProvider.STRIPE
            )
        case _:
            return False


def can_save_card(
    subscription: SubscriptionDocument | None,
    invoices: list[InvoiceDocument],
    now: Microseconds,
) -> bool:
    """
    "Save card" / "Update card" is offered when the subscription takes a
    card setup (`takes_card_setup`) and no bill is open but a trial's setup
    fee (the card's page pays it; another unpaid bill is paid instead, and
    its checkout saves the card too). Outside Flitt's retries the new
    card's first automatic charge must also be CARD_SETUP_LEAD_MICROSECONDS
    away or more: its page must be finished before that charge, so from
    an hour before a paid period or trial ends until its charge is booked
    no card is saved (two cards could otherwise pay one period).
    """

    if subscription is None or not takes_card_setup(subscription):
        return False

    if subscription.status is SubscriptionStatus.PAST_DUE:
        # Flitt's retries charge the new card for the declined period.
        return True

    open_invoices: list[InvoiceDocument] = list_open_invoices(invoices)
    if subscription.status is SubscriptionStatus.ACTIVE and open_invoices != []:
        return False

    if any(invoice.kind is not InvoiceKind.SETUP_FEE for invoice in open_invoices):
        return False

    first_charge_at: Microseconds = find_first_charge_at(subscription, invoices, now)
    return int(first_charge_at) >= int(now) + CARD_SETUP_LEAD_MICROSECONDS


def is_trial_card_prompt_due(
    subscription: SubscriptionDocument | None,
    business: BusinessDocument,
    now: Microseconds,
) -> bool:
    """From day 10 of a trial that has no card for its first charge."""

    if (
        subscription is None
        or subscription.status is not SubscriptionStatus.TRIALING
        or subscription.trial_ends_at is None
        or subscription.provider_reference is not None
        or now >= subscription.trial_ends_at
    ):
        return False

    prompt_from: Microseconds = add_local_days(
        subscription.period_start,
        int(TRIAL_CARD_PROMPT_DAY_OFFSET),
        business.timezone,
    )
    return now >= prompt_from
