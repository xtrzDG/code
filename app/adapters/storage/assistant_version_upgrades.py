"""Read v12's item-keyed, base-only tariff snapshot as structured entries."""

from typing import cast


def upgrade_assistant_versions_from_v12(
    document: dict[str, object],
) -> dict[str, object]:
    upgraded = dict(document)
    prices = upgraded.pop("offer_prices", None)
    if isinstance(prices, dict):
        by_item = cast(dict[str, object], prices)
        upgraded["offer_price_entries"] = [
            {"item_id": item_id, "price": price} for item_id, price in by_item.items()
        ]
    elif prices is not None:
        raise ValueError("A stored version-12 offer snapshot must be an object.")
    return upgraded
