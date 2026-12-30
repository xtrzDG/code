"""A knowledge item as the language model and as the owner see it."""

from collections.abc import Sequence

from app.schemas.constants.knowledge import KnowledgeItemSource
from app.schemas.domain.knowledge import KnowledgeItemDocument
from app.schemas.domain.resources import ResourceDocument
from app.schemas.dto.knowledge import KnowledgeItemView
from app.schemas.dto.knowledge_admin import KnowledgeItemDetails
from app.schemas.dto.pending_offer_price import PendingOfferPriceView
from app.schemas.typings.knowledge.strings import KnowledgeBody, KnowledgeTitle
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.schemas.typings.localization.strings import FormattedMoneyText
from app.utilities.bookings.offer_links import linked_performer_ids
from app.utilities.conversations.untrusted_text import wrap_untrusted
from app.utilities.knowledge.money_formatting import format_money_minor
from app.utilities.knowledge.offer_prices import drafted_item


def format_item_price(
    item: KnowledgeItemDocument,
    fallback_currency_code: CurrencyCode,
    language: LanguageTag,
) -> FormattedMoneyText | None:
    """The price in the item's currency, formatted for `language`."""

    if item.price_minor is None:
        return None

    currency_code: CurrencyCode = (
        item.currency_code if item.currency_code is not None else fallback_currency_code
    )
    return format_money_minor(item.price_minor, currency_code, language)


def to_item_view(
    item: KnowledgeItemDocument,
    fallback_currency_code: CurrencyCode,
    language: LanguageTag,
) -> KnowledgeItemView:
    """
    The item as the language model sees it (search_knowledge, get_price):
    imported text, its title too, as an untrusted block.
    """

    return KnowledgeItemView(
        id=item.id,
        kind=item.kind,
        title=model_title(item),
        body=model_body(item),
        price_minor=item.price_minor,
        currency_code=(
            None
            if item.price_minor is None
            else item.currency_code or fallback_currency_code
        ),
        formatted_price=format_item_price(item, fallback_currency_code, language),
        duration_minutes=item.duration_minutes,
        buffer_minutes=item.buffer_minutes,
        seasonal_rates=list(item.seasonal_rates),
        tags=list(item.tags),
    )


def model_title(item: KnowledgeItemDocument) -> KnowledgeTitle:
    """
    The item's title as the model reads it: a title imported from a website
    or a menu file comes as an untrusted block, like its text.
    """

    if item.source is not KnowledgeItemSource.MENU_IMPORT:
        return item.title

    return KnowledgeTitle(wrap_untrusted(str(item.title)))


def model_body(item: KnowledgeItemDocument) -> KnowledgeBody | None:
    """
    The item's text as the model reads it: text imported from a website or
    a menu file comes as an untrusted block.
    """

    if item.body is None or item.source is not KnowledgeItemSource.MENU_IMPORT:
        return item.body

    return KnowledgeBody(wrap_untrusted(str(item.body)))


def to_item_details(
    item: KnowledgeItemDocument,
    fallback_currency_code: CurrencyCode,
    language: LanguageTag,
    resources: Sequence[ResourceDocument] = (),
) -> KnowledgeItemDetails:
    """
    The item as the owner sees it in the cabinet, with every resource that
    performs it (linked from either side) when the resources are given.
    """

    pending_price = None
    draft = drafted_item(item)
    if item.draft_price is not None:
        customer_price = format_item_price(item, fallback_currency_code, language)
        pending_price = PendingOfferPriceView(
            customer_price=customer_price,
            customer_currency_code=item.currency_code or fallback_currency_code,
            customer_seasonal_rates=item.seasonal_rates
            if draft.seasonal_rates != item.seasonal_rates
            or (
                item.seasonal_rates
                and (item.currency_code or fallback_currency_code)
                != (draft.currency_code or fallback_currency_code)
            )
            else None,
        )
    item = draft
    return KnowledgeItemDetails(
        pending_price=pending_price,
        id=item.id,
        business_id=item.business_id,
        kind=item.kind,
        title=item.title,
        body=item.body,
        price_minor=item.price_minor,
        currency_code=item.currency_code,
        formatted_price=format_item_price(item, fallback_currency_code, language),
        duration_minutes=item.duration_minutes,
        buffer_minutes=item.buffer_minutes,
        performer_resource_ids=linked_performer_ids(item, resources),
        seasonal_rates=list(item.seasonal_rates),
        tags=list(item.tags),
        attributes=list(item.attributes),
        languages=list(item.languages),
        aliases=list(item.aliases),
        source=item.source,
        is_active=item.is_active,
        created_at=item.created_at,
        updated_at=item.updated_at,
        shared_key=item.shared_key,
        erased_customer_flagged_at=item.erased_customer_flagged_at,
    )
