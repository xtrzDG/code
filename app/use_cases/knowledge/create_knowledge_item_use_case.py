from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.knowledge import KnowledgeItemDocument
from app.schemas.domain.resources import ResourceDocument
from app.schemas.dto.knowledge_admin import (
    CreateKnowledgeItemCommand,
    KnowledgeItemDetails,
)
from app.use_cases.knowledge.knowledge_item_saves import KnowledgeItemWrites
from app.utilities.knowledge.knowledge_item_views import to_item_details
from app.utilities.knowledge.knowledge_items import build_knowledge_item
from app.utilities.knowledge.offer_prices import stage_price


class CreateKnowledgeItemUseCase(
    KnowledgeItemWrites,
    UseCaseContract[CreateKnowledgeItemCommand, KnowledgeItemDetails],
):
    """
    Add a fact to the knowledge base (dish, service, room type, FAQ, rule).

    The kind must be one the niche uses, and a price must be in the business
    currency; the assistant can quote it after the next assembly. Its
    performers must be resources of the business. The team member who adds
    it is its author (`created_by`, `updated_by`) and the addition is
    audited.
    """

    def run(self, input_data: CreateKnowledgeItemCommand) -> KnowledgeItemDetails:
        with self._offer_price_locks.lock_for(input_data.business_id):
            return self._save(input_data)

    def _save(self, input_data: CreateKnowledgeItemCommand) -> KnowledgeItemDetails:
        business: BusinessDocument = self._business(input_data.business_id)
        item: KnowledgeItemDocument = build_knowledge_item(
            business=business,
            template=self._niche_template_registry.get(business.niche_key),
            item_input=input_data.item,
            source=input_data.source,
            now=self._wall_clock.now_unix(),
        ).model_copy(
            update={"created_by": input_data.user_id, "updated_by": input_data.user_id}
        )
        if business.published_assistant_version_id is not None:
            item = stage_price(item, None)
        resources: list[ResourceDocument] = self._save_checked(item, AuditAction.CREATE)
        return to_item_details(
            item,
            business.currency_code,
            input_data.language or business.owner_language,
            resources,
        )
