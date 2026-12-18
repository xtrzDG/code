"""A price edit straddling the first launch never changes the checked live price."""

from collections.abc import Generator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event, local
from unittest.mock import patch

import pytest

from app.schemas.dto.knowledge import PriceLookupQuery
from app.schemas.dto.knowledge_admin import (
    KnowledgeItemPatch,
    KnowledgeItemUpsertInput,
    UpdateKnowledgeItemCommand,
    UpsertKnowledgeItemsCommand,
)
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.knowledge.get_price_use_case import GetPriceUseCase
from app.use_cases.knowledge.update_knowledge_item_use_case import (
    UpdateKnowledgeItemUseCase,
)
from app.use_cases.knowledge.upsert_knowledge_items_use_case import (
    UpsertKnowledgeItemsUseCase,
)
from tests.assembly.international_business_seeds import seed_online_shop
from tests.assembly.publish_helpers import ready_version
from tests.assembly.testbed import AssemblyTestbed
from tests.foundation.brand_repositories import in_memory_brand_knowledge_repo


@pytest.mark.parametrize("bulk", [False, True])
@pytest.mark.parametrize("edit_first", [True, False])
def test_launch_and_owner_edit_keep_the_approved_price_and_pending_change(
    edit_first: bool,
    bulk: bool,
) -> None:
    bed = AssemblyTestbed()
    business = seed_online_shop(bed)
    [item] = bed.knowledge_repo.list_by_business(business.id)
    version = ready_version(bed, business)
    original = item.price_minor
    proposed = MoneyAmountMinor(9999)
    change = UpdateKnowledgeItemUseCase(
        business_repo=bed.business_repo,
        knowledge_item_repo=bed.knowledge_repo,
        resource_repo=bed.resource_repo,
        niche_template_registry=bed.niche_registry,
        offer_price_locks=bed.offer_price_locks,
        wall_clock=bed.wall_clock,
        job_queue=bed.knowledge_index_jobs,
        audit_log_repo=bed.audit_repo,
    )
    waiting = Event()
    acquired = Event()
    continuation = Event()
    thread = local()
    real_lock = bed.offer_price_locks.lock_for

    @contextmanager
    def observe_lock(key: BusinessId) -> Generator[None]:
        if not thread.is_first:
            waiting.set()
        with real_lock(key):
            if thread.is_first:
                acquired.set()
                assert continuation.wait(5)
            yield

    def edit() -> None:
        thread.is_first = edit_first
        if bulk:
            UpsertKnowledgeItemsUseCase(
                offer_price_locks=bed.offer_price_locks,
                business_repo=bed.business_repo,
                knowledge_item_repo=bed.knowledge_repo,
                resource_repo=bed.resource_repo,
                niche_template_registry=bed.niche_registry,
                wall_clock=bed.wall_clock,
            ).run(
                UpsertKnowledgeItemsCommand(
                    business_id=business.id,
                    items=[
                        KnowledgeItemUpsertInput(
                            id=item.id,
                            title=item.title,
                            kind=item.kind,
                            price_minor=proposed,
                        )
                    ],
                )
            )
            return
        change.run(
            UpdateKnowledgeItemCommand(
                business_id=business.id,
                item_id=item.id,
                patch=KnowledgeItemPatch(price_minor=proposed),
            )
        )

    def publish() -> None:
        thread.is_first = not edit_first
        bed.publish(business.id, version.id)

    # Pause the first writer inside the real tenant lock and let the other
    # reach it. No time-based assumption decides which transaction commits.
    with (
        patch.object(bed.offer_price_locks, "lock_for", side_effect=observe_lock),
        ThreadPoolExecutor(max_workers=2) as pool,
    ):
        first, second = (edit, publish) if edit_first else (publish, edit)
        a = pool.submit(first)
        try:
            assert acquired.wait(5)
            b = pool.submit(second)
            assert waiting.wait(5)
        finally:
            continuation.set()
        a.result()
        b.result()

    current = bed.knowledge_repo.get(business.id, item.id)
    assert current is not None and current.draft_price is not None
    assert current.draft_price.amount_minor == proposed
    answer = GetPriceUseCase(
        bed.business_repo, bed.knowledge_repo, in_memory_brand_knowledge_repo()
    ).run(
        PriceLookupQuery(
            business_id=business.id,
            item_name=item.title,
            language=business.owner_language,
        )
    )
    assert answer.matches[0].price_minor == original
