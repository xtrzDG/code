"""The carrier and the cabinet follow the same selected voice version as calls."""

import pytest

from app.schemas.constants.assistants import AssistantVersionStatus
from app.schemas.constants.billing import PlanKey
from app.schemas.constants.businesses import BusinessStatus
from app.schemas.constants.phone_numbers import PhoneAnswerAction
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.phone_numbers.phone_line import PhoneLineQuery
from app.schemas.typings.assistants.constrained_integers import AssistantVersionNumber
from tests.phone_numbers.phone_world import PhoneWorld
from tests.phone_numbers.phone_world_parts import live_voice_version
from tests.phone_numbers.test_rent_after_switching_off import maintain


@pytest.mark.parametrize("unavailable", ["unselected", "archived", "voice_off"])
def test_leftover_agent_does_not_receive_calls_or_look_ready(unavailable: str) -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    version = live_voice_version(business, world.clock.now(), "agent_obsolete")
    if unavailable == "archived":
        version.status = AssistantVersionStatus.ARCHIVED
    if unavailable == "voice_off":
        version.is_voice_enabled = False
    world.assistant_version_repo.save(version)
    business.status = BusinessStatus.LIVE
    business.plan_key = PlanKey.VOICE_AND_CHAT
    if unavailable != "unselected":
        business.published_assistant_version_id = version.id
    world.business_repo.save(business)

    rented = world.rent_austin_number(owner, business)
    assert not rented.has_answering_agent
    assert world.provisioner.imports[-1].agent_id is None
    assert maintain(world) == 0
    card = world.get_line.run(PhoneLineQuery(user_id=owner.id, business_id=business.id))
    assert card.rented_number is not None
    assert not card.rented_number.has_answering_agent
    assert not card.rented_number.is_attached
    assert card.answer_action is PhoneAnswerAction.PUBLISH


def test_unselected_newer_version_does_not_supplant_the_active_agent() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    active = world.publish_voice_agent(business, "agent_live")
    orphan = live_voice_version(business, world.clock.now(), "agent_other")
    orphan.version_number = AssistantVersionNumber(2)
    world.assistant_version_repo.save(orphan)

    rented = world.rent_austin_number(owner, business)
    assert world.provisioner.imports[-1].agent_id == active.voice_agent_id
    assert rented.is_attached
    assert maintain(world) == 0
    card = world.get_line.run(PhoneLineQuery(user_id=owner.id, business_id=business.id))
    assert card.rented_number == rented

    def switch(stored: BusinessDocument) -> None:
        stored.published_assistant_version_id = orphan.id

    world.business_repo.update(business.id, switch)
    assert maintain(world) == 1
    assert world.rented(business).attached_agent_id == orphan.voice_agent_id
    assert maintain(world) == 0
