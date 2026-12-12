from base_pydantic_schemas import BaseDocument, PersistentDocument, SchemaVersion
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.knowledge import (
    KnowledgeAliasStatus,
    KnowledgeItemKind,
    KnowledgeItemSource,
)
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.bookings.prefixed_id import ResourceId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.conversations.prefixed_id import MessageId
from app.schemas.typings.knowledge.booleans import IsKnowledgeItemActive
from app.schemas.typings.knowledge.constrained_integers import (
    BufferMinutes,
    NightlyRateMinor,
    ServiceDurationMinutes,
)
from app.schemas.typings.knowledge.constrained_strings import (
    KnowledgeAliasText,
    KnowledgeAttributeKey,
    KnowledgeShareKey,
    KnowledgeTag,
    SeasonDay,
)
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId
from app.schemas.typings.knowledge.strings import (
    KnowledgeAttributeValue,
    KnowledgeBody,
    KnowledgeTitle,
    SeasonName,
)
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.schemas.typings.menu_import.prefixed_id import MenuImportBatchId
from app.schemas.typings.users.prefixed_id import UserId


class KnowledgeAttribute(PersistentDocument):
    """Structured attribute of a knowledge item ("season": "summer")."""

    key: KnowledgeAttributeKey
    value: KnowledgeAttributeValue


class KnowledgeAlias(PersistentDocument):
    """
    The item's title in one more language of the business, or a synonym
    customers use. Search matches it like the title; an APPROVED alias in
    a visitor's language is a starter question of the website chat.
    """

    language: LanguageTag
    text: KnowledgeAliasText
    status: KnowledgeAliasStatus = KnowledgeAliasStatus.APPROVED


class KnowledgeAliasRequest(PersistentDocument):
    """
    What the alias model was last asked about an item: the title it was
    given and the languages it was asked to name it in. A language asked
    for under the same title (ignoring case, accents and spacing) is not
    asked again by the indexing job, whether the model left it out or the
    owner removed its suggestion; a new title asks afresh.
    """

    title: KnowledgeTitle
    languages: list[LanguageTag] = Field(default_factory=list[LanguageTag])


class SeasonalNightlyRate(PersistentDocument):
    """
    The nightly rate of a room type from `starts_on` to `ends_on` (both
    included, every year; a season may run over New Year, "12-20" to
    "01-10"). Nights outside every season cost the item's `price_minor`.
    """

    starts_on: SeasonDay
    ends_on: SeasonDay
    nightly_rate_minor: NightlyRateMinor
    name: SeasonName | None = None


class OfferPrice(PersistentDocument):
    """Checked base and seasonal prices. Older snapshots stored only the base."""

    amount_minor: MoneyAmountMinor | None = None
    currency_code: CurrencyCode | None = None
    seasonal_rates: list[SeasonalNightlyRate] | None = None


class KnowledgeItemDocument(BaseDocument):
    """
    One fact the assistant may use (concept table `knowledge_items`).

    Prices are integers in minor units of the business currency, so the
    assistant can name a price only if it is stored here. A menu import
    draft carries the `import_batch_id` of its import until the owner
    confirms it, so a whole import can be discarded at once.

    Bookable offers (services, packages, room types) say what a booking of
    them takes: `duration_minutes` plus `buffer_minutes` the performer
    stays blocked after it, the resources that perform or provide it
    (`performer_resource_ids`, together with the resources that list the
    item in their `serves_item_ids` or as their `room_type_item_id`), and
    for room types the `seasonal_rates` of a night (`price_minor` is the
    nightly rate outside every season).

    `aliases` hold the title in the business's other languages (and
    synonyms): suggested by one model call when a version is assembled or
    an import is confirmed, reviewed by the owner in the editor.
    """

    # 2: `buffer_minutes`, `performer_resource_ids` and `seasonal_rates`
    # (optional); `duration_minutes` is 5 to 720 minutes, longer or shorter
    # ones of version 1 move to an attribute (upcaster).
    # 3: `correction_of`, the assistant answer an owner corrected with this
    # item ("Fix this answer"; optional, None for every other item).
    # 4: `shared_key`, the brand's shared item this location item replaces
    # (R17-BRANDS; optional, None for every older item).
    # 5: `aliases`, the title in other languages of the business, and
    # `alias_request`, what the alias model was last asked about the item
    # (R17-CROSS-LANG-SEARCH; optional, empty and None for every older item).
    # 6: `created_by` and `updated_by`, the team member who added the item
    # and who changed it last in the cabinet (AI-11; optional, None for
    # items the platform wrote and every older item). Each such change also
    # has its entry in the business's audit log (`knowledge_item`).
    # 7: `erased_customer_flagged_at`, when the erasure of a customer the
    # item names (by name or number) flagged it for the owner's review
    # (PRIV-08; optional, None for every older item); an owner's save of
    # the item clears it. The erasure never changes the owner's text.
    # 8: an owner may save a draft price while customers still get the published one.
    # 9: room price drafts include their complete seasonal schedule.
    schema_version: SchemaVersion = SchemaVersion("9")
    id: KnowledgeItemId = Field(default_factory=KnowledgeItemId)
    business_id: BusinessId
    kind: KnowledgeItemKind
    title: KnowledgeTitle
    body: KnowledgeBody | None = None
    draft_price: OfferPrice | None = None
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
    aliases: list[KnowledgeAlias] = Field(default_factory=list[KnowledgeAlias])
    alias_request: KnowledgeAliasRequest | None = None
    source: KnowledgeItemSource = KnowledgeItemSource.OWNER
    is_active: IsKnowledgeItemActive = True
    import_batch_id: MenuImportBatchId | None = None
    correction_of: MessageId | None = None
    shared_key: KnowledgeShareKey | None = None
    created_by: UserId | None = None
    updated_by: UserId | None = None
    erased_customer_flagged_at: Microseconds | None = None
