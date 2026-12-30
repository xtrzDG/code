"""An imported price on a live business must be published before guests can get it."""

from app.schemas.dto.knowledge import PriceLookupQuery
from app.use_cases.assistants.publish_offer_prices import publish_offer_prices
from app.use_cases.knowledge.get_price_use_case import GetPriceUseCase
from app.utilities.knowledge.offer_prices import drafted_item, price_snapshot
from tests.brain.brain_world import build_world
from tests.brain.cabinet_http import bearer, build_cabinet_client
from tests.brain.scripted_turns import scripted
from tests.brain.test_menu_import_drafts import FakeMenuExtractor, extracted, items_of
from tests.foundation.brand_repositories import in_memory_brand_knowledge_repo


def test_confirming_a_menu_price_on_a_live_business_waits_for_its_publication() -> None:
    world = build_world(scripted())
    world.business.published_assistant_version_id = world.version.id
    world.save_business(world.business)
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
    assert imported.status_code == 201, imported.text
    [draft] = items_of(world)
    confirmed = client.post(
        f"{url}/confirm", json={"item_ids": [str(draft.id)]}, headers=bearer("owner")
    )
    assert confirmed.status_code == 200
    assert confirmed.json()["activated_items"][0]["price_minor"] == 300
    [stored] = items_of(world)
    assert stored.is_active
    reader = GetPriceUseCase(
        world.business_repo, world.knowledge_item_repo, in_memory_brand_knowledge_repo()
    )
    query = PriceLookupQuery(
        business_id=world.business.id,
        item_name=draft.title,
        language=world.business.owner_language,
    )
    assert reader.run(query).matches == []
    assert stored.price_minor is None and stored.draft_price is not None
    assert stored.draft_price.amount_minor == 300
    publication = world.version.model_copy(deep=True)
    publication.offer_prices = price_snapshot([drafted_item(stored)])
    publish_offer_prices(world.knowledge_item_repo, publication, [world.version])
    assert reader.run(query).matches[0].price_minor == 300
