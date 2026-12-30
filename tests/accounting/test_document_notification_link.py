"""Open a signed link from the actual document reminder delivered to a test device."""

import json
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import timedelta

import pytest

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DocumentReviewState,
)
from app.schemas.constants.notifications import StaffLinkTarget
from app.schemas.domain.accounting_documents import AccountingDocument, AccountingFields
from app.schemas.dto.jobs import JobTick
from app.schemas.dto.notifications.staff_links import StaffLinkClaims
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.platform.constrained_strings import JobName
from app.utilities.notifications.cabinet_links import link_expiry
from tests.accounting.fixtures import enable_documents
from tests.e2e.harness import Workshop, bearer
from tests.e2e.harness_settings import CABINET_ORIGIN, START
from tests.e2e.journeys import sign_in_and_create_restaurant
from tests.notifications.notification_api_world import (
    browser_subscription,
    start_notifications_workshop,
)
from tests.notifications.web_push_fakes import FakeWebPushClient


@dataclass
class DeliveredLink:
    workshop: Workshop
    owner: dict[str, str]
    business: BusinessId
    token: str

    @property
    def base(self) -> str:
        return f"/v1/businesses/{self.business}"

    @property
    def path(self) -> str:
        return f"{self.base}/notification-links/{self.token}"


@pytest.fixture
def notice() -> Iterator[DeliveredLink]:
    push = FakeWebPushClient()
    w = start_notifications_workshop(push=push)
    with w.client:
        token, _, business = sign_in_and_create_restaurant(w)
        owner = bearer(token)
        tenant = BusinessId(business)
        enable_documents(w.container, tenant)
        subscription = w.client.post(
            f"/v1/businesses/{tenant}/push-subscriptions",
            json=browser_subscription(),
            headers=owner,
        )
        assert subscription.status_code == 201, subscription.text

        root = w.container.use_cases.accounting_root()
        now = w.clock.wall_clock.now_unix()
        due = START.date() + timedelta(days=1)
        row = AccountingDocument(
            business_id=tenant,
            kind=AccountingKind.INVOICE,
            media_type=AccountingMediaType.PNG,
            state=DocumentReviewState.REVIEWED,
            fields=AccountingFields(due_date=due),
            created_at=now,
            updated_at=now,
        )
        with w.container.utilities.storage_scope().scoped_to_business(tenant):
            root.access.repo.save(row)
        root.maintenance.operate(
            JobTick(job_name=JobName("maintain_accounting_documents"), scheduled_at=now)
        )
        w.run_queued_jobs()
        [message] = push.sent
        payload = json.loads(str(message.payload))
        assert payload["tag"] == f"accounting:{row.id}-due-{due.isoformat()}"
        prefix = f"{CABINET_ORIGIN}/n/"
        assert payload["url"].startswith(prefix)
        yield DeliveredLink(w, owner, tenant, payload["url"].removeprefix(prefix))


def test_the_document_owner_can_open_the_enabled_workspace(
    notice: DeliveredLink,
) -> None:
    w = notice.workshop
    opened = w.client.get(notice.path, headers=notice.owner)
    assert opened.status_code == 200, opened.text
    assert opened.json()["business_id"] == str(notice.business)
    assert opened.json()["target"] == "overview"
    assert opened.json()["opens_documents"] is True
    assert opened.json()["is_expired"] is False

    overview_token = w.container.facilitators.staff_link_signer().sign(
        StaffLinkClaims(
            business_id=notice.business,
            target=StaffLinkTarget.OVERVIEW,
            expires_at=link_expiry(w.clock.wall_clock.now_unix()),
        )
    )
    enable_documents(w.container, notice.business, enabled=False)
    disabled = w.client.get(notice.path, headers=notice.owner)
    assert disabled.status_code == 404
    overview = w.client.get(
        f"{notice.base}/notification-links/{overview_token}", headers=notice.owner
    )
    assert overview.status_code == 200
    assert overview.json()["target"] == "overview"
    assert overview.json()["opens_documents"] is False


def test_document_links_require_owner_access_and_match_the_business(
    notice: DeliveredLink,
) -> None:
    w = notice.workshop
    assert w.client.get(notice.path).status_code == 401
    outsider = bearer(w.sign_in_with_email("guest@example.test")[0])
    assert w.client.get(notice.path, headers=outsider).status_code == 404
    staff_phone = "+995555776655"
    invited = w.client.post(
        f"{notice.base}/members",
        json={"phone_number": staff_phone, "role": "staff"},
        headers=notice.owner,
    )
    assert invited.status_code == 201
    staff = bearer(w.sign_in_with_phone(staff_phone)[0])
    assert w.client.get(notice.path, headers=staff).status_code == 403

    # The same owner controls both businesses; the token is valid only in the first.
    second = w.client.post(
        "/v1/businesses",
        json={"name": "Second restaurant", "niche_key": "restaurant"},
        headers=notice.owner,
    )
    assert second.status_code == 201
    other = BusinessId(second.json()["id"])
    enable_documents(w.container)
    assert w.client.get(notice.path, headers=notice.owner).status_code == 200
    different_business = f"/v1/businesses/{other}/notification-links/{notice.token}"
    assert w.client.get(different_business, headers=notice.owner).status_code == 404

    changed = notice.token[:-1] + ("A" if notice.token[-1] != "A" else "B")
    for invalid in (changed, "A" * len(notice.token)):
        rejected = w.client.get(
            f"{notice.base}/notification-links/{invalid}", headers=notice.owner
        )
        assert rejected.status_code == 404


def test_an_expired_document_notification_does_not_open_documents(
    notice: DeliveredLink,
) -> None:
    w = notice.workshop
    w.clock.advance(4 * 86400)
    assert w.client.get(notice.path, headers=notice.owner).status_code == 200
    w.clock.advance(4 * 86400)
    expired = w.client.get(notice.path, headers=notice.owner)
    assert expired.status_code == 200, expired.text
    assert expired.json()["is_expired"] is True
    assert expired.json()["target"] == "overview"
    assert expired.json()["opens_documents"] is False
