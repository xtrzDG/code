"""Owner mailbox settings and delivery on separate tenant and platform logins."""

import hmac
import json
import secrets
from pathlib import Path

from app.schemas.typings.businesses.prefixed_id import BusinessId
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import Workshop, bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.storage.postgres_roles import RoleDatabase

OWNER = "bookkeeper@example.test"
OTHER_OWNER = "neighbor@example.test"
STAFF = "employee@example.test"


def create_business(w: Workshop, email: str) -> tuple[dict[str, str], str]:
    auth = bearer(w.sign_in_with_email(email)[0])
    created = w.client.post(
        "/v1/businesses",
        json={"name": "Mailbox", "niche_key": "restaurant", "country_code": "US"},
        headers=auth,
    )
    assert created.status_code == 201, created.text
    business = BusinessId(created.json()["id"])
    return auth, f"/v1/businesses/{business}"


def deliver(w: Workshop, key: str, address: str, sender: str) -> int:
    payload = json.dumps(
        {
            "delivery_id": "postgres_mail_001",
            "recipient": address,
            "verified_sender": sender,
            "media_type": "image/png",
            "data_base64": encoded(photo()),
        }
    ).encode()
    timestamp = int(w.clock.wall_clock.now_unix()) // 1_000_000
    digest = hmac.digest(
        key.encode(), f"documents/v1.{timestamp}.".encode() + payload, "sha256"
    )
    return w.client.post(
        "/v1/documents/mail/webhook",
        content=payload,
        headers={
            "Content-Type": "application/json",
            "X-Documents-Signature": f"{timestamp}.{digest.hex()}",
        },
    ).status_code


def test_only_the_business_owner_can_use_its_mailbox(
    role_urls: RoleDatabase, tmp_path: Path
) -> None:
    signing_key = secrets.token_hex(32)
    w = start_workshop(
        {
            **E2E_ENVIRONMENT,
            **role_urls.environment(),
            "DOCUMENTS_MAIL_DOMAIN": "files.example.test",
            "DOCUMENTS_MAIL_SIGNING_KEY": signing_key,
            "RECORDINGS_DIRECTORY": str(tmp_path),
        }
    )
    with w.client as client:
        pools = w.container.clients.postgres_pools()
        assert pools is not None and not pools.is_single
        owner, business = create_business(w, OWNER)
        neighbor, other_business = create_business(w, OTHER_OWNER)
        member = client.post(
            business + "/members", json={"email": STAFF, "role": "staff"}, headers=owner
        )
        assert member.status_code == 201, member.text
        staff = bearer(w.sign_in_with_email(STAFF)[0])
        enable_documents(w.container)
        documents = business + "/documents"
        other_documents = other_business + "/documents"
        settings = documents + "/settings"
        opened = client.get(settings, headers=owner)
        assert opened.status_code == 200, opened.text
        address = opened.json()["forwarding_email"]
        assert address.endswith("@files.example.test")
        assert opened.json()["strict"] is True
        saved = client.put(settings, json={"strict": False}, headers=owner)
        assert saved.status_code == 200, saved.text
        assert saved.json()["forwarding_email"] == address
        assert saved.json()["strict"] is False
        assert client.get(settings, headers=staff).status_code == 403
        assert client.get(settings, headers=neighbor).status_code == 404
        for actor, expected in ((staff, 403), (neighbor, 404)):
            refused = client.put(settings, json={"strict": True}, headers=actor)
            assert refused.status_code == expected, refused.text
        assert client.get(settings, headers=owner).json() == saved.json()

        assert deliver(w, signing_key, address, OTHER_OWNER) == 403
        assert deliver(w, signing_key, address, STAFF) == 403
        assert client.get(documents, headers=owner).json()["items"] == []
        assert deliver(w, signing_key, address, OWNER) == 204
        assert deliver(w, signing_key, address, OWNER) == 204
        (received,) = client.get(documents, headers=owner).json()["items"]
        original = "/" + received["id"] + "/original"
        assert client.get(documents + original, headers=owner).content == photo()
        assert client.get(other_documents, headers=neighbor).json()["items"] == []
        assert (
            client.get(other_documents + original, headers=neighbor).status_code == 404
        )
