"""Owner entry points, including errors that would otherwise silently double spend."""

from io import BytesIO
from pathlib import Path

from PIL import Image

from app.containers.app import AppContainer
from app.schemas.typings.businesses.prefixed_id import BusinessId
from scripts.visual_api import replace_provider
from tests.accounting.browser_reader import BrowserDocumentReader
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded
from tests.e2e.harness import Workshop, bearer, start_workshop
from tests.e2e.harness_settings import ADMIN_EMAIL, E2E_ENVIRONMENT, JsonObject
from tests.e2e.journeys import GEORGIAN_OWNER_PHONE, sign_in_and_create_restaurant


def install_reader(container: AppContainer) -> None:
    replace_provider(container.use_cases.accounting_extractor, BrowserDocumentReader())


def upload_fixture(
    w: Workshop,
    url: str,
    headers: dict[str, str],
    size: int,
    *,
    color: str = "white",
    replaces: str | None = None,
) -> JsonObject:
    stream = BytesIO()
    Image.new("RGB", (size, size), color).save(stream, format="PNG")
    response = w.client.post(
        url,
        headers=headers,
        json={
            "media_type": "image/png",
            "data_base64": encoded(stream.getvalue()),
            "replaces_document_id": replaces,
        },
    )
    assert response.status_code == 201, response.text
    return dict(response.json())


def test_exception_queue_decisions_replacements_owner_metrics_and_scoping(
    tmp_path: Path,
) -> None:
    w = start_workshop(
        {**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)},
        prepare=install_reader,
    )
    with w.client:
        token, _, business = sign_in_and_create_restaurant(w)
        enable_documents(w.container, BusinessId(business))
        owner = bearer(token)
        url = f"/v1/businesses/{business}/documents"
        admin = bearer(w.sign_in_with_email(ADMIN_EMAIL)[0])
        metric = "/v1/admin/documents/precision"
        assert w.client.get(metric, headers=owner).status_code == 403
        assert w.client.get(metric, headers=admin).json()["precision"] is None

        auto = upload_fixture(w, url, owner, 48)
        assert auto["state"] == "auto_accepted" and auto["can_undo"]
        assert auto["kind"] == "invoice" and auto["include_in_spend"]
        late = upload_fixture(w, url, owner, 1)
        query = upload_fixture(w, url, owner, 32, replaces=late["id"])
        assert query["question"]["field"] == "total"
        assert [o["value"] for o in query["question"]["options"]] == [
            "142.30",
            "142.80",
        ]
        first = w.client.get(url, headers=owner, params={"limit": 1}).json()
        assert first["items"][0]["id"] == query["id"]
        assert (
            w.client.get(f"{url}/{late['id']}/original", headers=owner).status_code
            == 200
        )
        assert (
            w.client.get(f"{url}/{late['id']}/history", headers=owner).json()["items"][
                0
            ]["action"]
            == "superseded"
        )
        question_url = f"{url}/{query['id']}"
        other = bearer(w.sign_in_with_email("other-workspace@example.test")[0])
        for suffix in ("/crop?choice=first", "/history", "/original"):
            assert w.client.get(question_url + suffix, headers=other).status_code == 404
        image = w.client.get(question_url + "/crop?choice=second", headers=owner)
        assert image.headers["content-type"] == "image/png"
        with Image.open(BytesIO(image.content)) as rendered:
            assert 0 < rendered.width < 32 and 0 < rendered.height < 32
        revision = {"expected_updated_at": query["updated_at"], "choice": "second"}
        answer = w.client.post(question_url + "/answer", headers=owner, json=revision)
        assert answer.status_code == 200, answer.text
        assert answer.json()["fields"]["amount_minor"] == 14280
        assert answer.json()["state"] == "reviewed"
        assert (
            w.client.post(
                question_url + "/answer", headers=owner, json=revision
            ).status_code
            == 409
        )

        # Identical bytes or near-identical business facts both match.
        for color in ("white", "blue"):
            dup = upload_fixture(w, url, owner, 48, color=color)
            assert (
                dup["duplicate_of"] == auto["id"]
                and dup["question"]["field"] == "duplicate"
            )
            declined = w.client.post(
                f"{url}/{dup['id']}/answer",
                headers=owner,
                json={"expected_updated_at": dup["updated_at"], "choice": "same"},
            )
            assert (
                declined.json()["state"] == "duplicate"
                and not declined.json()["include_in_spend"]
            )

        current = f"{url}/{auto['id']}"
        undone = w.client.post(
            current + "/undo",
            headers=owner,
            json={"expected_updated_at": auto["updated_at"]},
        ).json()
        assert undone["state"] == "needs_one_answer" and not undone["include_in_spend"]
        confirmed = w.client.post(
            current + "/answer",
            headers=owner,
            json={"expected_updated_at": undone["updated_at"], "choice": "first"},
        ).json()
        one = w.client.get(metric, headers=admin).json()
        assert one["correct_fields"] == one["audited_fields"] == 1
        edited = w.client.put(
            current,
            headers=owner,
            json={
                "fields": {**confirmed["fields"], "amount_minor": 5200},
                "expected_updated_at": confirmed["updated_at"],
                "include_in_spend": True,
            },
        )
        assert edited.status_code == 200, edited.text
        report = w.client.get(metric, headers=admin).json()
        assert (
            report["accepted_documents"] == 1
            and report["audited_fields"] == report["correct_fields"] + 1
        )
        assert (
            report["precision"] == report["correct_fields"] / report["audited_fields"]
            and report["target"] == 0.99
        )
        counts = w.client.get(url + "/weekly", headers=owner).json()
        assert counts == {
            "verified": 2,
            "processed": 5,
            "questions": 0,
            "unreadable": 0,
            "retryable": 0,
        }
        assert w.client.get(url + "/settings", headers=owner).json()["strict"] is True
        w.clock.advance(29 * 86400)
        owner = bearer(w.sign_in_with_phone(GEORGIAN_OWNER_PHONE)[0])
        assert w.client.get(url + "/settings", headers=owner).json()["strict"] is False
        saved = w.client.put(url + "/settings", headers=owner, json={"strict": True})
        assert saved.json()["strict"] is True and saved.json()["strict_until"] is None


def test_only_verified_email_owners_see_a_configured_relay_address(
    tmp_path: Path,
) -> None:
    w = start_workshop(
        {
            **E2E_ENVIRONMENT,
            "RECORDINGS_DIRECTORY": str(tmp_path),
            "DOCUMENTS_MAIL_DOMAIN": "inbound.example.test",
            "DOCUMENTS_MAIL_SIGNING_KEY": "offline-relay-key-for-test-settings-only",
        }
    )
    with w.client:
        token, user = w.sign_in_with_email("owner@example.test")
        owner = bearer(token)
        response = w.client.post(
            "/v1/businesses",
            json={
                "name": "Paper Store",
                "niche_key": "restaurant",
                "country_code": "US",
            },
            headers=owner,
        )
        assert response.status_code == 201, response.text
        tenant = BusinessId(response.json()["id"])
        enable_documents(w.container, tenant)
        url = f"/v1/businesses/{tenant}/documents/settings"
        address = w.client.get(url, headers=owner).json()["forwarding_email"]
        assert address.endswith("@inbound.example.test") and str(tenant) not in address
        from app.schemas.typings.users.prefixed_id import UserId

        with w.container.utilities.storage_scope().platform_wide():
            users = w.container.repositories.user_repo()
            saved = users.get(UserId(user["user"]["id"]))
            assert saved
            users.save(saved.model_copy(update={"is_verified": False}))
        assert w.client.get(url, headers=owner).json()["forwarding_email"] is None
