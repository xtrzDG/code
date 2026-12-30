"""The price a customer sees and the one the owner is preparing to publish."""

from collections.abc import Sequence

from app.schemas.constants.knowledge import KnowledgeItemKind
from app.schemas.domain.knowledge import KnowledgeItemDocument, OfferPrice
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId


def current_price(item: KnowledgeItemDocument) -> OfferPrice:
    return OfferPrice(
        amount_minor=item.price_minor,
        currency_code=item.currency_code,
        seasonal_rates=list(item.seasonal_rates)
        if item.kind is KnowledgeItemKind.ROOM_TYPE
        else None,
    )


def empty_price(item: KnowledgeItemDocument) -> OfferPrice:
    """An item missing from a checked snapshot has no published tariff."""
    return OfferPrice(
        seasonal_rates=[] if item.kind is KnowledgeItemKind.ROOM_TYPE else None
    )


def with_price(item: KnowledgeItemDocument, price: OfferPrice) -> KnowledgeItemDocument:
    return item.model_copy(
        update={
            "price_minor": price.amount_minor,
            "currency_code": price.currency_code,
            "seasonal_rates": list(price.seasonal_rates or []),
        }
    )


def drafted_item(item: KnowledgeItemDocument) -> KnowledgeItemDocument:
    """The owner, assembly and practice chats see the saved draft."""
    draft = item.draft_price
    if draft is None:
        return item
    # A v8 draft changed only the base; its seasons were always live on the row.
    if draft.seasonal_rates is None and item.kind is KnowledgeItemKind.ROOM_TYPE:
        draft = draft.model_copy(update={"seasonal_rates": item.seasonal_rates})
    return with_price(item, draft)


def stage_price(
    edited: KnowledgeItemDocument, previous: KnowledgeItemDocument | None
) -> KnowledgeItemDocument:
    """Store an edit without changing the price already shown to customers."""
    proposed: OfferPrice = current_price(edited)
    live: OfferPrice = (
        current_price(previous)
        if previous is not None and previous.is_active
        else empty_price(edited)
    )
    return with_price(edited, live).model_copy(
        update={"draft_price": None if proposed == live else proposed}
    )


def price_snapshot(
    items: Sequence[KnowledgeItemDocument],
) -> dict[KnowledgeItemId, OfferPrice]:
    return {item.id: current_price(item) for item in items}


def checked_item(
    item: KnowledgeItemDocument, prices: dict[KnowledgeItemId, OfferPrice] | None
) -> KnowledgeItemDocument:
    """A rehearsal quotes its own immutable price list, even during another edit."""
    if prices is None:
        return item
    checked = prices.get(item.id)
    # A base-only legacy rehearsal cannot attest what a summer night cost;
    # publishing/rollback restores its full tariff from its own archived facts.
    if checked is None or (
        item.kind is KnowledgeItemKind.ROOM_TYPE and checked.seasonal_rates is None
    ):
        checked = empty_price(item)
    return with_price(item, checked)
