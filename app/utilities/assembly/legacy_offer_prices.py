"""Recover an archived pre-snapshot offer only from its own checked facts."""

from collections import Counter, defaultdict
from collections.abc import Sequence

from app.schemas.constants.knowledge import KnowledgeItemKind
from app.schemas.domain.assistants import AssistantVersionDocument, BusinessFact
from app.schemas.domain.knowledge import KnowledgeItemDocument, OfferPrice
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId
from app.utilities.assembly.archived_room_rates import read_archived_price
from app.utilities.assembly.fact_changes import KNOWLEDGE_KEY_PATTERN
from app.utilities.assembly.fact_table_limits import describe_item_label
from app.utilities.knowledge.offer_prices import price_snapshot


def archived_prices(
    version: AssistantVersionDocument, items: Sequence[KnowledgeItemDocument]
) -> dict[KnowledgeItemId, OfferPrice]:
    rows: defaultdict[str, list[BusinessFact]] = defaultdict(list)
    for fact in version.facts:
        if KNOWLEDGE_KEY_PATTERN.fullmatch(str(fact.key)):
            rows[str(fact.label)].append(fact)
    names = Counter(describe_item_label(item) for item in items)
    prices: dict[KnowledgeItemId, OfferPrice] = {}
    for item in items:
        label = describe_item_label(item)
        matches = rows[label]
        if (
            names[label] != 1
            or len(matches) != 1
            or item.created_at > version.created_at
        ):
            continue
        fact = matches[0]
        if not str(fact.key).startswith(f"{item.kind.value}_"):
            continue
        value = str(fact.value)
        # Free-form owner text can itself contain "Price: ...". Skip the
        # entire known body; changed/ambiguous bodies never supply a quote.
        if item.body and item.body.strip():
            prefix = item.body.strip() + "; "
            if not value.startswith(prefix):
                continue
            value = value.removeprefix(prefix)
        price = read_archived_price(value, item.kind)
        if price is not None:
            prices[item.id] = price
    return prices


def snapshot_legacy_prices(
    version: AssistantVersionDocument,
    items: Sequence[KnowledgeItemDocument],
    *,
    is_live: bool,
) -> dict[KnowledgeItemId, OfferPrice]:
    """Capture a live legacy catalog before replacing it. For an archived
    version only its own checked facts can supply an old room schedule.
    """
    prices = version.offer_prices
    if prices is None:
        prices = price_snapshot(items) if is_live else archived_prices(version, items)
        version.offer_prices = prices
        return prices

    incomplete = [
        room
        for room in items
        if room.kind is KnowledgeItemKind.ROOM_TYPE
        and (price := prices.get(room.id)) is not None
        and price.seasonal_rates is None
    ]
    if incomplete:
        source = price_snapshot(items) if is_live else archived_prices(version, items)
        for room in incomplete:
            if room.id in source:
                prices[room.id] = source[room.id]
            else:
                # No checked tariff can be recovered. Omission keeps the
                # current one as an owner draft when the archive is activated.
                del prices[room.id]
        version.offer_prices = prices
    return prices
