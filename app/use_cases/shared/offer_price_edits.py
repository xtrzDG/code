"""Preserve published offer prices across concurrent cabinet and answer corrections."""

from functools import partial

from app.contracts.repositories.knowledge_repositories import KnowledgeItemRepoContract
from app.schemas.domain.knowledge import KnowledgeItemDocument
from app.schemas.exceptions.application_errors import NotFoundError
from app.utilities.knowledge.offer_prices import drafted_item, stage_price


def save_prepared_offer(
    repository: KnowledgeItemRepoContract,
    item: KnowledgeItemDocument,
    *,
    stage_existing: bool,
) -> KnowledgeItemDocument:
    """A publication between the batch read and this write keeps its customer price."""
    if stage_existing:
        saved = repository.update(
            item.business_id, item.id, partial(stage_price, drafted_item(item))
        )
        if saved is None:
            raise NotFoundError(f"Knowledge item {item.id} was not found.")
        return saved
    repository.save(item)
    return item
