from typed_time_provider import Microseconds, WallClock

from app.contracts.operations import BusinessLockRegistryContract
from app.contracts.registries import NicheTemplateRegistryContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.repositories.knowledge_repositories import (
    KnowledgeItemRepoContract,
    ResourceRepoContract,
)
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.knowledge import KnowledgeItemDocument
from app.schemas.domain.resources import ResourceDocument
from app.schemas.dto.knowledge_admin import (
    KnowledgeItemList,
    UpsertKnowledgeItemsCommand,
)
from app.schemas.exceptions.application_errors import NotFoundError
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.use_cases.knowledge.performer_links import check_item_performers
from app.use_cases.shared.offer_price_edits import save_prepared_offer
from app.utilities.knowledge.knowledge_item_views import to_item_details
from app.utilities.knowledge.knowledge_items import upsert_knowledge_items


class UpsertKnowledgeItemsUseCase(
    UseCaseContract[UpsertKnowledgeItemsCommand, KnowledgeItemList]
):
    """
    Create or update many knowledge items at once (menu import, wizard offer).

    Items match by id, or by kind and title, so repeating the same batch does
    not create duplicates. The whole batch is validated first: one invalid
    item leaves the knowledge base unchanged.
    """

    def __init__(
        self,
        offer_price_locks: BusinessLockRegistryContract,
        business_repo: BusinessRepoContract,
        knowledge_item_repo: KnowledgeItemRepoContract,
        resource_repo: ResourceRepoContract,
        niche_template_registry: NicheTemplateRegistryContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._offer_price_locks = offer_price_locks
        self._business_repo: BusinessRepoContract = business_repo
        self._knowledge_item_repo: KnowledgeItemRepoContract = knowledge_item_repo
        self._resource_repo: ResourceRepoContract = resource_repo
        self._niche_template_registry: NicheTemplateRegistryContract = (
            niche_template_registry
        )
        self._wall_clock: WallClock[Microseconds] = wall_clock

    def run(self, input_data: UpsertKnowledgeItemsCommand) -> KnowledgeItemList:
        with self._offer_price_locks.lock_for(input_data.business_id):
            return self._save(input_data)

    def _save(self, input_data: UpsertKnowledgeItemsCommand) -> KnowledgeItemList:
        business: BusinessDocument | None = self._business_repo.get(
            input_data.business_id
        )
        if business is None:
            raise NotFoundError(f"Business {input_data.business_id} was not found.")

        existing = self._knowledge_item_repo.list_by_business(business.id)
        existing_ids = {item.id for item in existing}
        saved_items: list[KnowledgeItemDocument] = upsert_knowledge_items(
            business=business,
            template=self._niche_template_registry.get(business.niche_key),
            existing_items=existing,
            item_inputs=input_data.items,
            source=input_data.source,
            now=self._wall_clock.now_unix(),
        )
        resources: list[ResourceDocument] = self._resource_repo.list_by_business(
            business.id
        )
        check_item_performers(saved_items, resources)
        saved_items = [
            save_prepared_offer(
                self._knowledge_item_repo,
                item,
                stage_existing=business.published_assistant_version_id is not None
                and item.id in existing_ids,
            )
            for item in saved_items
        ]

        language: LanguageTag = input_data.language or business.owner_language
        return KnowledgeItemList(
            items=[
                to_item_details(item, business.currency_code, language, resources)
                for item in saved_items
            ]
        )
