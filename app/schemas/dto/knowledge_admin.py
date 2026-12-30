"""Owner-side management of the knowledge base (cabinet page /knowledge).

Prices are integers in minor units of the business currency (tetri, cents,
yen). A price in another currency is rejected, so the assistant can never
quote an amount the business did not set in its own currency.
"""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.knowledge import (
    MAX_ALIASES_PER_ITEM,
    KnowledgeItemKind,
    KnowledgeItemSource,
)
from app.schemas.domain.knowledge import (
    KnowledgeAlias,
    KnowledgeAttribute,
    SeasonalNightlyRate,
)
from app.schemas.dto.paging import PageRequest
from app.schemas.dto.pending_offer_price import PendingOfferPriceView
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.bookings.prefixed_id import ResourceId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.knowledge.booleans import (
    IsKnowledgeItemActive,
)
from app.schemas.typings.knowledge.constrained_integers import (
    BufferMinutes,
    KnowledgeSearchLimit,
    ServiceDurationMinutes,
)
from app.schemas.typings.knowledge.constrained_strings import (
    KnowledgeShareKey,
    KnowledgeTag,
)
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId
from app.schemas.typings.knowledge.strings import (
    KnowledgeBody,
    KnowledgeSearchQuery,
    KnowledgeTitle,
)
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.schemas.typings.localization.strings import FormattedMoneyText
from app.schemas.typings.maintenance.booleans import IsListIndexing
from app.schemas.typings.platform.constrained_strings import PageCursor
from app.schemas.typings.users.prefixed_id import UserId


class KnowledgeItemInput(ImmutableDTO):
    """
    A new knowledge item (menu dish, service, room type, package, FAQ, rule).

    `currency_code` may be omitted: prices are always in the business
    currency, and a different code is rejected.

    Services and packages may have a `buffer_minutes` their performer stays
    blocked afterwards; services, packages and room types name the
    resources that perform or provide them (`performer_resource_ids`, of
    this business); room types may have `seasonal_rates` per night (seasons
    may not overlap; `price_minor` is the rate outside them).

    `aliases` name the item in the business's other languages (at most
    three per language): an owner's alias is APPROVED, a model's
    suggestion the owner has not reviewed yet SUGGESTED.
    """

    kind: KnowledgeItemKind
    title: KnowledgeTitle
    body: KnowledgeBody | None = None
    price_minor: MoneyAmountMinor | None = None
    currency_code: CurrencyCode | None = None
    duration_minutes: ServiceDurationMinutes | None = None
    buffer_minutes: BufferMinutes | None = None
    performer_resource_ids: list[ResourceId] = Field(default_factory=list[ResourceId])
    seasonal_rates: list[SeasonalNightlyRate] = Field(
        default_factory=list[SeasonalNightlyRate]
    )
    tags: list[KnowledgeTag] = Field(default_factory=list[KnowledgeTag])
    attributes: list[KnowledgeAttribute] = Field(
        default_factory=list[KnowledgeAttribute]
    )
    languages: list[LanguageTag] = Field(default_factory=list[LanguageTag])
    aliases: list[KnowledgeAlias] = Field(
        default_factory=list[KnowledgeAlias], max_length=MAX_ALIASES_PER_ITEM
    )
    is_active: IsKnowledgeItemActive = True


class KnowledgeItemUpsertInput(KnowledgeItemInput):
    """
    A knowledge item to create or update in a bulk upsert.

    An item with `id` updates that item; without `id` it updates the item of
    the same kind and title (ignoring case and accents) or creates a new one,
    so saving the same wizard step twice does not duplicate items.
    """

    id: KnowledgeItemId | None = None


class KnowledgeItemPatch(ImmutableDTO):
    """
    Partial update of a knowledge item.

    Only fields present in the request change; an explicit null clears an
    optional field (body, price, duration, buffer). `is_active` switches the
    item on or off for the assistant without deleting it. A new
    `performer_resource_ids` list is who performs the item from now on: a
    resource left out no longer lists it among its services either. A new
    `aliases` list is the item's whole set of aliases from now on; without
    it a new title keeps only the owner's approved aliases (the model's
    suggestions translated the old title).
    """

    kind: KnowledgeItemKind | None = None
    title: KnowledgeTitle | None = None
    body: KnowledgeBody | None = None
    price_minor: MoneyAmountMinor | None = None
    currency_code: CurrencyCode | None = None
    duration_minutes: ServiceDurationMinutes | None = None
    buffer_minutes: BufferMinutes | None = None
    performer_resource_ids: list[ResourceId] | None = None
    seasonal_rates: list[SeasonalNightlyRate] | None = None
    tags: list[KnowledgeTag] | None = None
    attributes: list[KnowledgeAttribute] | None = None
    languages: list[LanguageTag] | None = None
    aliases: list[KnowledgeAlias] | None = Field(
        default=None, max_length=MAX_ALIASES_PER_ITEM
    )
    is_active: IsKnowledgeItemActive | None = None


class CreateKnowledgeItemCommand(ImmutableDTO):
    """
    Add one item; `language` formats the returned price (owner language).
    `user_id` is the team member who adds it (its author, audited); None
    when the platform adds it.
    """

    business_id: BusinessId
    item: KnowledgeItemInput
    source: KnowledgeItemSource = KnowledgeItemSource.OWNER
    language: LanguageTag | None = None
    user_id: UserId | None = None


class UpdateKnowledgeItemCommand(ImmutableDTO):
    """Change one item of the business; `user_id` as in the create command."""

    business_id: BusinessId
    item_id: KnowledgeItemId
    patch: KnowledgeItemPatch
    language: LanguageTag | None = None
    user_id: UserId | None = None


class DeleteKnowledgeItemCommand(ImmutableDTO):
    """Delete one item of the business; `user_id` as in the create command."""

    business_id: BusinessId
    item_id: KnowledgeItemId
    user_id: UserId | None = None


class UpsertKnowledgeItemsCommand(ImmutableDTO):
    """Create or update many items at once (wizard offer and FAQ steps)."""

    business_id: BusinessId
    items: list[KnowledgeItemUpsertInput]
    source: KnowledgeItemSource = KnowledgeItemSource.PROFILE
    language: LanguageTag | None = None


class KnowledgeItemQuery(ImmutableDTO):
    """Read one item of the business."""

    business_id: BusinessId
    item_id: KnowledgeItemId
    language: LanguageTag | None = None


class KnowledgeItemListQuery(ImmutableDTO):
    """
    List items of the business, optionally filtered, one page at a time.

    `is_active` None lists active and inactive items.
    """

    business_id: BusinessId
    kind: KnowledgeItemKind | None = None
    is_active: IsKnowledgeItemActive | None = None
    language: LanguageTag | None = None
    page: PageRequest = Field(default_factory=PageRequest)


class KnowledgeSearchInput(ImmutableDTO):
    """
    Search request from the cabinet; the business comes from the URL.

    `language` defaults to the owner's language.
    """

    query: KnowledgeSearchQuery
    language: LanguageTag | None = None
    limit: KnowledgeSearchLimit = KnowledgeSearchLimit(5)


class KnowledgeItemDetails(ImmutableDTO):
    """
    A knowledge item as the owner sees it, with the price formatted. Its
    `performer_resource_ids` are every resource linked to it, from either
    side (the item names them, or they list the item as a service or as
    their room type). `shared_key`: the brand's shared fact this item
    replaces in this location (None: an item of the location's own).
    `aliases`: the item in the business's other languages, the owner's
    (APPROVED) and the model's suggestions waiting for review (SUGGESTED).
    `erased_customer_flagged_at`: a customer the item names was erased then
    (PRIV-08); the owner removes their details, and saving clears it.
    """

    id: KnowledgeItemId
    business_id: BusinessId
    kind: KnowledgeItemKind
    title: KnowledgeTitle
    body: KnowledgeBody | None = None
    price_minor: MoneyAmountMinor | None = None
    pending_price: PendingOfferPriceView | None = None
    currency_code: CurrencyCode | None = None
    formatted_price: FormattedMoneyText | None = None
    duration_minutes: ServiceDurationMinutes | None = None
    buffer_minutes: BufferMinutes | None = None
    performer_resource_ids: list[ResourceId] = Field(default_factory=list[ResourceId])
    seasonal_rates: list[SeasonalNightlyRate] = Field(
        default_factory=list[SeasonalNightlyRate]
    )
    tags: list[KnowledgeTag] = Field(default_factory=list[KnowledgeTag])
    attributes: list[KnowledgeAttribute] = Field(
        default_factory=list[KnowledgeAttribute]
    )
    languages: list[LanguageTag] = Field(default_factory=list[LanguageTag])
    aliases: list[KnowledgeAlias] = Field(
        default_factory=list[KnowledgeAlias], max_length=MAX_ALIASES_PER_ITEM
    )
    source: KnowledgeItemSource
    is_active: IsKnowledgeItemActive
    created_at: Microseconds
    updated_at: Microseconds
    shared_key: KnowledgeShareKey | None = None
    erased_customer_flagged_at: Microseconds | None = None


class KnowledgeItemList(ImmutableDTO):
    """Items of one business, grouped by kind and ordered by title."""

    items: list[KnowledgeItemDetails] = Field(
        default_factory=list[KnowledgeItemDetails]
    )


class KnowledgeItemPage(ImmutableDTO):
    """
    One page of the knowledge base, the last changed first (by the time of
    the latest change, ties in the order the items were written);
    `next_cursor` asks for the next page and is None on the last one.
    `is_indexing`: a post-deploy data task that fills what the list pages
    by is not done yet, so items written before the release may be
    missing for a while.
    """

    items: list[KnowledgeItemDetails] = Field(
        default_factory=list[KnowledgeItemDetails]
    )
    next_cursor: PageCursor | None = None
    is_indexing: IsListIndexing = False


class KnowledgeItemDeletion(ImmutableDTO):
    """Identifier of the deleted item."""

    id: KnowledgeItemId
