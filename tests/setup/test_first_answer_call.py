"""Private onboarding calls over the real HTTP/DI chain with a fake carrier."""

from collections.abc import Iterator

import httpx
import pytest

from app.clients.elevenlabs.elevenlabs_client import ElevenLabsClient
from app.schemas.domain.platform_pauses import PlatformPauseDocument
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.channels.constrained_strings import PublicBaseUrl
from app.schemas.typings.platform.strings import PlatformSecret
from app.schemas.typings.spend.constrained_strings import PlatformPauseReason
from app.schemas.typings.users.prefixed_id import UserId
from tests.e2e.harness import Workshop, bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.setup.launch_steps import (
    NewAssistant,
    create_assistant,
    invite_staff,
    read_setup,
)

OUTBOUND = "/v1/convai/twilio/outbound-call"
PREVIEW_ENV = {
    **E2E_ENVIRONMENT,
    "ELEVENLABS_PREVIEW_AGENT_ID": "test-preview-agent",
    "ELEVENLABS_PREVIEW_PHONE_NUMBER_ID": "test-preview-line",
}
SERVICE = {"kind": "menu_item", "title": "Window seat session", "price_minor": 4725}


@pytest.fixture
def voice_workshop() -> Iterator[Workshop]:
    workshop = start_workshop(PREVIEW_ENV)
    with workshop.client:
        yield workshop


def save_service(workshop: Workshop, owner: NewAssistant) -> str:
    saved = workshop.client.post(
        owner.base + "/knowledge",
        json=SERVICE,
        headers={**owner.headers, "Idempotency-Key": "save-first-service"},
    )
    assert saved.status_code == 201, saved.text
    return str(saved.json()["id"])


def test_same_item_and_verified_phone_once_without_going_live(
    voice_workshop: Workshop,
) -> None:
    world = voice_workshop
    owner = create_assistant(world, phone="+1 512 555 0132")
    item = save_service(world, owner)
    assert save_service(world, owner) == item
    assert (
        len(
            world.client.get(owner.base + "/knowledge", headers=owner.headers).json()[
                "items"
            ]
        )
        == 1
    )
    path = f"{owner.base}/setup/first-call/{item}"
    assert world.client.get(path, headers=owner.headers).json() == {
        "is_available": True,
        "is_requested": False,
    }
    assert world.elevenlabs.paths() == []
    supplied = world.client.post(
        path, headers=owner.headers, json={"to_number": "+15125550133"}
    )
    assert supplied.status_code == 422 and world.elevenlabs.paths() == []
    headers = {**owner.headers, "Idempotency-Key": "request-first-call"}
    result = world.client.post(path, headers=headers)
    assert result.status_code == 202, result.text
    assert result.json() == {"is_available": True, "is_requested": True}
    replay = world.client.post(path, headers=headers)
    assert replay.status_code == 202 and replay.headers["Idempotent-Replayed"] == "true"
    limited = world.client.post(path, headers=owner.headers)
    assert limited.status_code == 429 and int(limited.headers["Retry-After"]) > 0
    assert world.elevenlabs.bodies(OUTBOUND) == [
        {
            "agent_id": "test-preview-agent",
            "agent_phone_number_id": "test-preview-line",
            "to_number": "+15125550132",
            "call_recording_enabled": False,
            "conversation_initiation_client_data": {
                "dynamic_variables": {
                    "service": SERVICE["title"],
                    "price": "$47.25",
                    "language": "en",
                }
            },
        }
    ]
    setup = read_setup(world, owner)
    assert not setup["is_live"] and setup["trial_ends_at"] is None
    stored = world.container.repositories.business_repo().get(
        BusinessId(owner.business_id)
    )
    assert stored is not None and stored.public_slug is None


def test_no_call_from_another_account_staff_or_cross_business_item(
    voice_workshop: Workshop,
) -> None:
    world = voice_workshop
    owner = create_assistant(world)
    item = save_service(world, owner)
    path = f"{owner.base}/setup/first-call/{item}"
    assert world.client.post(path).status_code == 401
    staff = invite_staff(world, owner)
    assert world.client.post(path, headers=staff).status_code == 403
    other = create_assistant(world, phone="+1 512 555 0132")
    assert world.client.post(path, headers=other.headers).status_code in (403, 404)
    foreign = world.client.post(
        f"{other.base}/setup/first-call/{item}", headers=other.headers
    )
    assert foreign.status_code == 404
    assert world.elevenlabs.paths() == []


def test_email_login_has_no_phone_to_dial(voice_workshop: Workshop) -> None:
    world = voice_workshop
    token, _ = world.sign_in_with_email("owner@example.test")
    headers = bearer(token)
    business = world.client.post(
        "/v1/assistants",
        headers=headers,
        json={
            "name": "Window studio",
            "niche_key": "restaurant",
            "country_code": "US",
        },
    )
    assert business.status_code == 201
    base = "/v1/businesses/" + business.json()["business"]["id"]
    saved = world.client.post(base + "/knowledge", headers=headers, json=SERVICE)
    path = f"{base}/setup/first-call/{saved.json()['id']}"
    assert world.client.get(path, headers=headers).json()["is_available"] is False
    assert world.client.post(path, headers=headers).status_code == 409
    assert world.elevenlabs.paths() == []


def test_disabled_line_and_refused_destination_never_dial(
    workshop: Workshop,
    voice_workshop: Workshop,
) -> None:
    for world, country in ((workshop, "US"), (voice_workshop, "GE")):
        owner = create_assistant(
            world,
            {
                "name": "Window studio",
                "niche_key": "restaurant",
                "country_code": country,
            },
            phone="+1 512 555 0132",
        )
        path = f"{owner.base}/setup/first-call/{save_service(world, owner)}"
        assert (
            world.client.get(path, headers=owner.headers).json()["is_available"]
            is False
        )
        assert world.client.post(path, headers=owner.headers).status_code == 409
        assert world.elevenlabs.paths() == []


def test_platform_pause_stops_the_call_before_the_carrier(
    voice_workshop: Workshop,
) -> None:
    world = voice_workshop
    owner = create_assistant(world)
    path = f"{owner.base}/setup/first-call/{save_service(world, owner)}"
    world.container.repositories.platform_pause_repo().save(
        PlatformPauseDocument(
            is_paused=True,
            reason=PlatformPauseReason("Pause during provider incident"),
            changed_by=UserId(owner.owner_id),
            changed_at=world.clock.wall_clock.now_unix(),
        )
    )
    assert world.client.post(path, headers=owner.headers).status_code == 409
    assert world.elevenlabs.paths() == []


@pytest.mark.parametrize(
    ("status", "body"),
    [(200, {"success": False}), (200, {}), (422, {"detail": "Private destination"})],
)
def test_only_positive_carrier_acceptance_confirms_the_request(
    status: int,
    body: dict[str, object],
) -> None:
    client = ElevenLabsClient(
        PlatformSecret("fixture"),
        PublicBaseUrl("https://preview.test"),
        httpx.MockTransport(lambda _: httpx.Response(status, json=body)),
    )
    with pytest.raises(ExternalServiceError) as error:
        client.request_outbound_call({})
    assert "Private destination" not in str(error.value)
