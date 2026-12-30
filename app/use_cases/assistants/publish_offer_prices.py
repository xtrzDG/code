"""Apply only prices checked with this version, retaining any later edits."""

from collections.abc import Sequence
from functools import partial

from typed_time_provider import Microseconds

from app.contracts.repositories.knowledge_repositories import KnowledgeItemRepoContract
from app.schemas.constants.assistants import AssistantVersionStatus
from app.schemas.domain.assistants import AssistantVersionDocument
from app.schemas.domain.knowledge import KnowledgeItemDocument, OfferPrice
from app.utilities.assembly.legacy_offer_prices import snapshot_legacy_prices
from app.utilities.knowledge.offer_prices import (
    current_price,
    drafted_item,
    empty_price,
    with_price,
)


def publish_offer_prices(
    repository: KnowledgeItemRepoContract,
    version: AssistantVersionDocument,
    versions: Sequence[AssistantVersionDocument],
) -> None:
    items = repository.list_by_business(version.business_id)
    live = [
        previous
        for previous in versions
        if previous.status is AssistantVersionStatus.PUBLISHED
    ]
    for previous in live:
        snapshot_legacy_prices(previous, items, is_live=True)
    prices = snapshot_legacy_prices(version, items, is_live=False)
    for item in items:
        if not item.is_active:
            continue
        price = prices.get(item.id, empty_price(item))
        if item.draft_price is None and current_price(item) == price:
            continue
        repository.update(
            version.business_id,
            item.id,
            partial(
                promoted,
                checked=price,
                # Before the first publication the editable row itself was the
                # draft. Keep a change made after assembly even if the storage
                # clock recorded the same microsecond for both operations.
                keep_unchecked=not live or item.id not in prices,
                built_at=version.created_at
                if version.status is not AssistantVersionStatus.ARCHIVED
                else None,
            ),
        )


def promoted(
    current: KnowledgeItemDocument,
    *,
    checked: OfferPrice,
    keep_unchecked: bool,
    built_at: Microseconds | None,
) -> KnowledgeItemDocument:
    # If the owner edited it again while the checks ran, the newer draft
    # remains visible in Services and awaits its own publication.
    remaining = (
        current_price(drafted_item(current))
        if current.draft_price is not None
        else None
    )
    if remaining is None and (
        keep_unchecked or (built_at is not None and current.updated_at > built_at)
    ):
        remaining = current_price(current)
    return with_price(current, checked).model_copy(
        update={"draft_price": None if remaining == checked else remaining}
    )
