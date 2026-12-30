"""Verified mailbox -> signed relay -> owner upload. All identities synthetic."""

import hmac
import json
import secrets
from pathlib import Path

import pytest

from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.users.constrained_strings import EmailAddress
from app.utilities.accounting_mail import (
    destination_business,
    get_business_forwarding_address,
)
from app.utilities.config_helpers.app_settings.app_settings_assembler import (
    assemble_app_settings,
)
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT

DOMAIN = "files.example.test"
OWNER = "mail-owner@example.test"
PATH = "/v1/documents/mail/webhook"


def environment(key: str) -> dict[str, str]:
    return {"DOCUMENTS_MAIL_DOMAIN": DOMAIN, "DOCUMENTS_MAIL_SIGNING_KEY": key}


def test_destination_is_scoped_to_relay_and_disabled_by_default() -> None:
    business = BusinessId()
    assert get_business_forwarding_address(business, assemble_app_settings({})) is None
    first = assemble_app_settings(environment(secrets.token_hex(32)))
    address = get_business_forwarding_address(business, first)
    assert address and str(business) not in address
    assert destination_business(address, first) == business
    assert (
        destination_business(EmailAddress("docs-" + "0" * 52 + "@" + DOMAIN), first)
        is None
    )
    assert destination_business(EmailAddress("docs@example.test"), first) is None
    assert (
        destination_business(
            address, assemble_app_settings(environment(secrets.token_hex(32)))
        )
        is None
    )
    assert address != get_business_forwarding_address(BusinessId(), first)
    for invalid in ({"DOCUMENTS_MAIL_DOMAIN": DOMAIN}, environment("x")):
        with pytest.raises(ValidationFailedError):
            assemble_app_settings(invalid)


def test_forward_requires_signature_verified_owner_and_flag(tmp_path: Path) -> None:
    key = secrets.token_hex(32)
    w = start_workshop(
        {**E2E_ENVIRONMENT, **environment(key), "RECORDINGS_DIRECTORY": str(tmp_path)}
    )
    with w.client as client:
        token, _ = w.sign_in_with_email(OWNER)
        auth = bearer(token)
        created = client.post(
            "/v1/businesses",
            json={"name": "Mailbox", "niche_key": "restaurant", "country_code": "US"},
            headers=auth,
        )
        assert created.status_code == 201, created.text
        business = BusinessId(created.json()["id"])
        path = f"/v1/businesses/{business}/documents"
        address = get_business_forwarding_address(
            business, w.container.config.app_settings()
        )
        assert address is not None
        attachment = {
            "delivery_id": "attachment_0001",
            "recipient": str(address),
            "verified_sender": OWNER,
            "media_type": "image/png",
            "data_base64": encoded(photo()),
        }

        def deliver(*, offset: int = 0, altered: bool = False, **changes: str) -> int:
            raw = json.dumps({**attachment, **changes}).encode()
            when = int(w.clock.wall_clock.now_unix()) // 1_000_000 + offset
            mac = hmac.digest(
                key.encode(), f"documents/v1.{when}.".encode() + raw, "sha256"
            )
            return client.post(
                PATH,
                content=raw + (b" " if altered else b""),
                headers={
                    "Content-Type": "application/json",
                    "X-Documents-Signature": f"{when}.{mac.hex()}",
                },
            ).status_code

        assert client.post(PATH, content=b"bad").status_code == 401
        assert deliver(offset=-301) == 401
        assert deliver(offset=301) == 401
        assert deliver(altered=True) == 401
        assert deliver() == 404
        enable_documents(w.container, business)
        assert deliver(recipient="unknown@example.test") == 403
        w.sign_in_with_email("other-owner@example.test")
        assert deliver(verified_sender="other-owner@example.test") == 403
        assert deliver(verified_sender="absent@example.test") == 403
        assert deliver(data_base64="AAAA") == 422
        assert deliver() == 204
        assert deliver() == 204
        assert deliver(data_base64="AAAA") == 409
        items = client.get(path, headers=auth).json()["items"]
        assert len(items) == 1
        target = path + "/" + items[0]["id"]
        assert client.get(target + "/original", headers=auth).content == photo()
        assert client.delete(target, headers=auth).status_code == 204
        assert deliver() == 204
        assert client.get(path, headers=auth).json()["items"] == []
