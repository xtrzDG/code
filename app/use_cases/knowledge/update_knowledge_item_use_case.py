from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.knowledge import KnowledgeItemDocument
from app.schemas.dto.knowledge_admin import (
    KnowledgeItemDetails,
    UpdateKnowledgeItemCommand,
)
from app.schemas.exceptions.application_errors import NotFoundError
from app.use_cases.knowledge.knowledge_item_saves import KnowledgeItemWrites
from app.use_cases.knowledge.performer_links import (
    check_item_performers,
    unlink_left_out_resources,
)
from app.utilities.knowledge.knowledge_item_patches import patch_knowledge_item
from app.utilities.knowledge.knowledge_item_views import to_item_details


class UpdateKnowledgeItemUseCase(
    KnowledgeItemWrites,
    UseCaseContract[UpdateKnowledgeItemCommand, KnowledgeItemDetails],
):
    """
    Change a knowledge item, including switching it on or off (`is_active`).

    Inactive items stay in the cabinet, but the assistant no longer finds or
    quotes them. An item of another business is reported as missing. A new
    performer list is the whole truth: resources left out stop listing the
    item among their services (or as their room type). The team member who
    changes it is kept as `updated_by` and the change is audited; the save
    clears the flag a customer's erasure left on it (PRIV-08).
    """

    def run(self, input_data: UpdateKnowledgeItemCommand) -> KnowledgeItemDetails:
        with self._offer_price_locks.lock_for(input_data.business_id):
            return self._save(input_data)

    def _save(self, input_data: UpdateKnowledgeItemCommand) -> KnowledgeItemDetails:
        business: BusinessDocument = self._business(input_data.business_id)
        resources = self._resource_repo.list_by_business(business.id)
        now = self._wall_clock.now_unix()

        def edit(existing: KnowledgeItemDocument) -> KnowledgeItemDocument:
            updated = patch_knowledge_item(
                business=business,
                template=self._niche_template_registry.get(business.niche_key),
                existing=existing,
                patch=input_data.patch,
                now=now,
            ).model_copy(
                update={
                    "updated_by": input_data.user_id,
                    "erased_customer_flagged_at": None,
                }
            )
            check_item_performers([updated], resources)
            return updated

        updated = self._knowledge_item_repo.update(
            business.id, input_data.item_id, edit
        )
        if updated is None:
            raise NotFoundError(f"Knowledge item {input_data.item_id} was not found.")

        self._after_save(updated, AuditAction.UPDATE)
        if input_data.patch.performer_resource_ids is not None:
            resources = unlink_left_out_resources(
                self._resource_repo, updated, resources, now
            )

        return to_item_details(
            updated,
            business.currency_code,
            input_data.language or business.owner_language,
            resources,
        )
