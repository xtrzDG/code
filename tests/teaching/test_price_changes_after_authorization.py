"""An owner's pending price stays out of a launch committed after access was checked."""

from collections.abc import Generator
from contextlib import contextmanager
from unittest.mock import patch

from app.schemas.constants.knowledge import AnswerCorrectionScope
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.access import BusinessAccessRequest
from tests.brain.brain_world import BrainWorld, build_world
from tests.brain.cabinet_http import bearer, build_cabinet_client
from tests.brain.scripted_turns import say, scripted
from tests.brain.test_menu_import_drafts import FakeMenuExtractor, extracted, items_of
from tests.teaching.correction_helpers import fix
from tests.teaching.teaching_world import build_teaching_world


@contextmanager
def first_launch_after_authorization(world: BrainWorld) -> Generator[None]:
    world.business.published_assistant_version_id = None
    world.save_business(world.business)
    authorize = world.authorize.run

    def authorize_then_publish(request: BusinessAccessRequest) -> BusinessDocument:
        authorized = authorize(request)
        assert authorized.published_assistant_version_id is None
        world.save_business(
            authorized.model_copy(
                update={"published_assistant_version_id": world.version.id}
            )
        )
        return authorized

    with patch.object(world.authorize, "run", side_effect=authorize_then_publish):
        yield


def test_first_launch_keeps_a_later_answer_correction_pending() -> None:
    teaching = build_teaching_world(say("Ask the owner."))
    world = teaching.brain
    answer = teaching.answer_of(world.send("How much is tea?"))
    with first_launch_after_authorization(world):
        result = fix(
            teaching,
            answer,
            AnswerCorrectionScope.PRICE,
            question="Tea",
            price_minor=300,
        )

    stored = world.knowledge_item_repo.get(
        world.business.id, result.item.knowledge_item_id
    )
    assert stored is not None and stored.price_minor is None
    assert stored.draft_price is not None and stored.draft_price.amount_minor == 300


def test_first_launch_keeps_a_later_import_confirmation_pending() -> None:
    world = build_world(scripted())
    client = build_cabinet_client(
        world,
        FakeMenuExtractor([extracted("Tea", "3", "GEL")]),
        {"owner": world.owner_id},
    )
    url = f"/v1/businesses/{world.business.id}/knowledge/import"
    imported = client.post(
        url,
        json={"media_type": "text/plain", "data_base64": "VGVh"},
        headers=bearer("owner"),
    )
    assert imported.status_code == 201
    [draft] = items_of(world)
    with first_launch_after_authorization(world):
        response = client.post(
            f"{url}/confirm",
            json={"item_ids": [str(draft.id)]},
            headers=bearer("owner"),
        )

    assert response.status_code == 200
    [stored] = items_of(world)
    assert stored.is_active and stored.price_minor is None
    assert stored.draft_price is not None and stored.draft_price.amount_minor == 300
