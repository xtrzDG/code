from uuid import uuid4

import pytest

from app.schemas.constants.billing import PlanKey
from app.schemas.constants.businesses import BusinessStatus
from app.schemas.typings.businesses.prefixed_id import BusinessId
from tests.billing.billing_registries import disable_phone_in_legacy_chat
from tests.e2e.harness import Workshop
from tests.phone_numbers.phone_line_api import open_business, search_austin
from tests.phone_numbers.phone_world_parts import live_voice_version
from tests.phone_numbers.provisioner_fakes import (
    AUSTIN_NUMBERS,
    FakePhoneNumberProvisioner,
)


@pytest.mark.parametrize("needs_agent", [False, True])
def test_enabling_existing_number_attaches_the_current_agent_once(
    workshop: Workshop,
    carrier: FakePhoneNumberProvisioner,
    needs_agent: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    base, headers = open_business(workshop)
    assert (
        workshop.client.post(f"{base}/phone-line/answer", headers=headers).status_code
        == 409
    )
    found = search_austin(workshop, base, headers)
    taken = workshop.client.post(
        f"{base}/phone-line/number",
        headers=headers,
        json={
            "phone_number": AUSTIN_NUMBERS[0],
            "number_type": "local",
            "offer_token": found["offers"][0]["offer_token"],
            "monthly_price": found["monthly_price"]["money"],
        },
    )
    assert taken.status_code == 201, taken.text
    repo = workshop.container.repositories.business_repo()
    business = repo.get(BusinessId(base.split("/")[-1]))
    assert business is not None
    business.plan_key = PlanKey.VOICE_AND_CHAT
    business.status = BusinessStatus.LIVE
    version = live_voice_version(
        business, workshop.clock.wall_clock.now_unix(), "agent_current"
    )
    if needs_agent:
        version.voice_agent_id = None
    with workshop.container.utilities.storage_scope().scoped_to_business(business.id):
        workshop.container.repositories.assistant_version_repo().save(version)
    business.published_assistant_version_id = version.id
    repo.save(business)
    assert (
        workshop.client.get(f"{base}/phone-line", headers=headers).json()[
            "answer_action"
        ]
        == "enable"
    )

    carrier.is_assign_failing = True
    failure = workshop.client.post(f"{base}/phone-line/answer", headers=headers)
    assert failure.status_code == 502, failure.text
    carrier.is_assign_failing = False
    for _ in range(2):
        enabled = workshop.client.post(f"{base}/phone-line/answer", headers=headers)
        assert enabled.status_code == 200, enabled.text
        assert enabled.json()["answer_action"] is None
        assert enabled.json()["rented_number"]["is_attached"] is True
    keyed = {**headers, "Idempotency-Key": str(uuid4())}
    first = workshop.client.post(f"{base}/phone-line/answer", headers=keyed)
    replay = workshop.client.post(f"{base}/phone-line/answer", headers=keyed)
    assert first.status_code == replay.status_code == 200
    assert replay.headers["idempotent-replayed"] == "true"
    assert replay.json() == first.json()
    assert list(carrier.assignments.values()) == [
        "agent_e2e" if needs_agent else "agent_current"
    ]
    assert len(carrier.bought) == 1
    business.plan_key = PlanKey.CHAT
    repo.save(business)
    # Small retains the old chat key, but now includes calls.
    assert (
        workshop.client.get(f"{base}/phone-line", headers=headers).json()[
            "answer_action"
        ]
        is None
    )
    assert (
        workshop.client.post(f"{base}/phone-line/answer", headers=headers).status_code
        == 200
    )
    assert len(carrier.bought) == 1
    disable_phone_in_legacy_chat(monkeypatch)
    assert (
        workshop.client.get(f"{base}/phone-line", headers=headers).json()[
            "answer_action"
        ]
        == "billing"
    )
    assert (
        workshop.client.post(f"{base}/phone-line/answer", headers=headers).status_code
        == 409
    )
