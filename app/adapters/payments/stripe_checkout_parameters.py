"""
The parameters of Stripe's hosted page: a Checkout Session in subscription
mode (the open bills charged now as a one-time line, the plan price as the
recurring line from the paid period's end). A card setup, a first card or
one that replaces another, is the same page with nothing charged now.
"""

from app.clients.stripe.stripe_protocol import FormValue
from app.schemas.constants.payments import PaymentOrderPurpose
from app.schemas.dto.payments import PaymentCheckoutRequest
from app.utilities.localization.language_tags import split_language_tag_text

MICROSECONDS_PER_SECOND: int = 1_000_000
MONTHS_IN_YEAR: int = 12
# Checkout accepts a trial end only this far ahead; nearer recurring starts
# anchor the billing cycle instead, without prorating the gap.
MIN_TRIAL_SECONDS: int = 48 * 60 * 60
# A page with an anchor expires this long before it, so it is never
# finished once its anchor has passed. Checkout lets a page live from 30
# minutes to 24 hours after it is created (by Stripe's clock); the limits
# below keep five minutes inside both ends. A page that cannot expire in
# time keeps Stripe's default of a day (a card setup never opens one so
# near its first charge: CARD_SETUP_LEAD_MICROSECONDS).
ANCHOR_EXPIRY_MARGIN_SECONDS: int = 10 * 60
MIN_PAGE_LIFETIME_SECONDS: int = 35 * 60
MAX_PAGE_LIFETIME_SECONDS: int = 24 * 60 * 60 - 5 * 60
# Checkout page languages (https://docs.stripe.com/api/checkout/sessions).
STRIPE_CHECKOUT_LANGUAGES: frozenset[str] = frozenset(
    {
        "bg", "cs", "da", "de", "el", "en", "es", "et", "fi", "fil", "fr",
        "hr", "hu", "id", "it", "ja", "ko", "lt", "lv", "ms", "mt", "nb",
        "nl", "pl", "pt", "ro", "ru", "sk", "sl", "sv", "th", "tr", "vi",
        "zh",
    }
)  # fmt: skip
AUTO_LANGUAGE: str = "auto"
# Cards only (Apple Pay and Google Pay are cards too). Left out, Checkout
# offers every method the Stripe account has switched on (Link, Revolut Pay,
# SEPA debits), and the platform reads the saved card of the subscription:
# another method counts as no card on file (trial caps, no number rental),
# and a debit that settles days later has no place in the charge schedule.
# Valid for the pinned Stripe-Version; check it when that version changes.
CHECKOUT_PAYMENT_METHOD_TYPES: tuple[str, ...] = ("card",)
# Managed Payments (Stripe as merchant of record) picks the payment methods
# itself and rejects a session that names them with a 400; newer accounts
# have it on by default. The platform is the seller and keeps its card-only
# list, so every session opts out explicitly.
CHECKOUT_MANAGED_PAYMENTS: dict[str, FormValue] = {"enabled": False}


def build_checkout_parameters(
    request: PaymentCheckoutRequest, return_url: str, now_unix_seconds: int
) -> dict[str, FormValue]:
    """A subscription-mode session; nothing is charged now for a card setup."""

    order_id: str = str(request.payment_order_id)
    currency: str = str(request.amount.currency_code).lower()
    recurring_name: str = str(
        request.recurring_charge.description or request.description
    )
    line_items: list[FormValue] = [
        {
            "price_data": {
                "currency": currency,
                "unit_amount": int(request.recurring_charge.amount.amount_minor),
                "product_data": {"name": recurring_name},
                "recurring": recurring_interval(
                    int(request.recurring_charge.interval_months)
                ),
            },
            "quantity": 1,
        }
    ]
    if request.purpose is PaymentOrderPurpose.CHECKOUT and (
        int(request.amount.amount_minor) > 0
    ):
        line_items.append(
            {
                "price_data": {
                    "currency": currency,
                    "unit_amount": int(request.amount.amount_minor),
                    "product_data": {"name": str(request.description)},
                },
                "quantity": 1,
            }
        )

    start: dict[str, FormValue] = schedule_start(
        int(request.recurring_charge.starts_at) // MICROSECONDS_PER_SECOND,
        now_unix_seconds,
    )
    return {
        "mode": "subscription",
        "client_reference_id": order_id,
        "success_url": return_url,
        "cancel_url": return_url,
        "locale": select_checkout_language(str(request.language)),
        "payment_method_types": list(CHECKOUT_PAYMENT_METHOD_TYPES),
        "payment_method_collection": "always",
        "managed_payments": dict(CHECKOUT_MANAGED_PAYMENTS),
        "metadata": {"payment_order_id": order_id},
        "line_items": line_items,
        "subscription_data": {"metadata": {"payment_order_id": order_id}, **start},
        **page_expiry(start, now_unix_seconds),
    }


def recurring_interval(interval_months: int) -> dict[str, FormValue]:
    """Monthly as month x1, annual as year x1."""

    if interval_months % MONTHS_IN_YEAR == 0:
        return {"interval": "year", "interval_count": interval_months // 12}

    return {"interval": "month", "interval_count": interval_months}


def schedule_start(
    starts_at_seconds: int, now_unix_seconds: int
) -> dict[str, FormValue]:
    """
    The first automatic charge at the paid period's end: a free trial up
    to then (any length Checkout allows), or, when it is less than two
    days away, the billing cycle anchored there with no proration.
    """

    if starts_at_seconds - now_unix_seconds >= MIN_TRIAL_SECONDS:
        return {"trial_end": starts_at_seconds}

    return {
        "billing_cycle_anchor": max(starts_at_seconds, now_unix_seconds + 60),
        "proration_behavior": "none",
    }


def page_expiry(
    start: dict[str, FormValue], now_unix_seconds: int
) -> dict[str, FormValue]:
    """
    `expires_at` of a page whose charges start at an anchor: shortly
    before the anchor, at most about a day ahead, when Checkout allows it.
    """

    anchor: FormValue | None = start.get("billing_cycle_anchor")
    if not isinstance(anchor, int) or isinstance(anchor, bool):
        return {}

    expires_at: int = min(
        anchor - ANCHOR_EXPIRY_MARGIN_SECONDS,
        now_unix_seconds + MAX_PAGE_LIFETIME_SECONDS,
    )
    if expires_at < now_unix_seconds + MIN_PAGE_LIFETIME_SECONDS:
        return {}

    return {"expires_at": expires_at}


def select_checkout_language(language_tag: str) -> str:
    """Checkout's language for a tag ("ru-GE" -> "ru"), else Stripe's guess."""

    language: str = split_language_tag_text(language_tag).language
    return language if language in STRIPE_CHECKOUT_LANGUAGES else AUTO_LANGUAGE
