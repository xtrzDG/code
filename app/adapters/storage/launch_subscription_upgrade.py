"""Upgrade the pre-launch subscription, never an invoice or a payment order."""

from app.adapters.storage.subscription_upgrades import upgrade_subscriptions_from_v5
from app.schemas.constants.billing import PlanKey
from app.utilities.billing.launch_price_snapshot import LAUNCH_BOOKS, PLAN_ORDER

# Full and further-location prices sold before the December 2026 catalogue.
# Never reprice a closed historical window just because an old inactive row
# still has a period_end from before this catalogue existed.
LAUNCH_EARLIEST_MICROS = 1797033600000000  # 2026-12-12 00:00 UTC

OLD_MONTHLY = {
    "EUR": ((99, 175, 349), (69, 125, 249)),
    "GEL": ((293, 517, 1031), (204, 369, 735)),
    "USD": ((109, 199, 389), (79, 139, 279)),
    "AMD": ((42900, 75900, 149900), (29900, 53900, 106900)),
    "ILS": ((399, 699, 1399), (279, 499, 999)),
    "KZT": ((55900, 97900, 195900), (38900, 69900, 139900)),
    "PLN": ((429, 749, 1499), (299, 539, 1069)),
}


def upgrade_subscriptions_from_v6(document: dict[str, object]) -> dict[str, object]:
    """Keep historical entitlements and locked charges. New terms start at renewal."""
    # A v6 record written without history, just like a v5 row, can only
    # attest to its plan from its last write. Preserve that known lower bound.
    upgraded = dict(upgrade_subscriptions_from_v5(document))
    cutoff = document.get("period_end")
    if not isinstance(cutoff, int):
        return upgraded
    upgraded["launch_pricing_at"] = max(cutoff, LAUNCH_EARLIEST_MICROS)
    if document.get("billing_period") == "annual":
        # Honor the free assisted setup that accompanied an existing annual order.
        upgraded["is_setup_fee_waived"] = True

    if document.get("status") == "cancelled" or document.get("provider_reference"):
        return upgraded

    code = str(document.get("currency_code"))
    plan = str(document.get("plan_key"))
    if code not in OLD_MONTHLY or plan not in PlanKey:
        return upgraded
    index = PLAN_ORDER.index(PlanKey(plan))
    multiplier = 1020 if document.get("billing_period") == "annual" else 100
    book = LAUNCH_BOOKS[code]
    # No surprise change of an agreed non-catalogue price. The old amounts
    # identify a full or further location even if its brand changed since sale.
    for old, new in zip(
        OLD_MONTHLY[code], (book.monthly, book.additional), strict=True
    ):
        if document.get("price_minor") == old[index] * multiplier:
            upgraded["price_minor"] = new[index] * multiplier
            break
    return upgraded
