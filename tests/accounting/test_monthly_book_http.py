from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from zipfile import ZipFile

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DocumentReviewState,
)
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.businesses.prefixed_id import BusinessId
from tests.accounting.fixtures import enable_documents
from tests.business_closures.closure_world import open_closure_world


def entry(revision: int = 0) -> dict[str, object]:
    return {
        "expected_revision": revision,
        "action": "add",
        "rows": [
            {
                "date": "2026-10-01",
                "currency": "USD",
                "description": "Counter sale",
                "kind": "income",
                "amount_minor": 1500,
            }
        ],
    }


def test_month_book_requires_owner_and_flag_and_competing_edits_cannot_overwrite() -> (
    None
):
    with open_closure_world() as world:
        workshop = world.workshop
        client = workshop.client
        path = f"/v1/businesses/{world.business_b}/documents/books/2026-10"
        for route, method in ((path, "GET"), (path, "POST"), (path + "/export", "GET")):
            for flag, headers, expected in (
                (False, world.owner_b, 404),
                (True, world.owner_a, 404),
                (True, world.staff_b, 403),
                (True, {}, 401),
            ):
                enable_documents(
                    workshop.container, BusinessId(world.business_b), enabled=flag
                )
                response = client.request(
                    method,
                    route,
                    headers=headers,
                    json=entry() if method == "POST" else None,
                )
                assert response.status_code == expected, response.text

        assert client.get(path, headers=world.owner_b).json()["revision"] == 0
        assert "accounting_books" not in world.rows_of(world.business_b)

        def add() -> int:
            return client.post(path, json=entry(), headers=world.owner_b).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            requests = [pool.submit(add), pool.submit(add)]
            assert sorted(item.result() for item in requests) == [200, 409]
        saved = client.get(path, headers=world.owner_b).json()
        assert saved["revision"] == 1 and len(saved["entries"]) == 1
        assert saved["entries"][0]["amount_minor"] == 1500
        assert (
            client.get(
                path.replace("2026-10", "2026-11"), headers=world.owner_b
            ).json()["entries"]
            == []
        )
        assert world.rows_of(world.business_b)["accounting_books"] == 1
        exported = client.get(path + "/export", headers=world.owner_b)
        assert (
            exported.status_code == 200
            and exported.headers["cache-control"] == "private, no-store"
        )
        with ZipFile(BytesIO(exported.content)) as archive:
            assert any(name.endswith(".csv") for name in archive.namelist())


def test_books_reject_the_whole_month_above_one_thousand_sources_before_writing() -> (
    None
):
    with open_closure_world() as world:
        w = world.workshop
        business = BusinessId(world.business_b)
        enable_documents(w.container, business)
        path = f"/v1/businesses/{business}/documents/books/2026-10"
        month = AccountingMonth("2026-10")

        def source() -> AccountingDocument:
            return AccountingDocument(
                business_id=business,
                month=month,
                kind=AccountingKind.RECEIPT,
                state=DocumentReviewState.UNREADABLE,
                media_type=AccountingMediaType.PNG,
            )

        repo = w.container.repositories.accounting_document_repo()
        scope = w.container.utilities.storage_scope()
        with scope.scoped_to_business(business):
            for _ in range(1000):
                repo.save(source())
        assert w.client.get(path, headers=world.owner_b).status_code == 200
        with scope.scoped_to_business(business):
            repo.save(source())
        for method, route in (("GET", path), ("GET", path + "/export"), ("POST", path)):
            response = w.client.request(
                method,
                route,
                headers=world.owner_b,
                json=entry() if method == "POST" else None,
            )
            assert response.status_code == 409 and "1,000" in response.text
        assert "accounting_books" not in world.rows_of(world.business_b)


def test_deadline_is_visible_and_expired_book_refuses_writes() -> None:
    with open_closure_world() as world:
        w = world.workshop
        base = f"/v1/businesses/{world.business_b}"
        path = f"{base}/documents/books/2026-10"
        tenant = BusinessId(world.business_b)
        enable_documents(w.container, tenant)
        changed = w.client.patch(
            base, json={"recording_retention_days": 1}, headers=world.owner_b
        )
        assert changed.is_success, changed.text
        projected = w.client.get(path, headers=world.owner_b)
        assert projected.is_success, projected.text
        assert projected.json()["purge_after"] == int(world.now()) + 86_400_000_000
        w.clock.advance(7)
        deadline = int(world.now()) + 86_400_000_000
        saved = w.client.post(path, json=entry(), headers=world.owner_b)
        assert saved.status_code == 200 and saved.json()["purge_after"] == deadline
        w.clock.advance(86_400)
        headers = world.sign_in_owner_b()
        on_boundary = w.client.post(path, json=entry(1), headers=headers)
        assert (
            on_boundary.status_code == 200
            and on_boundary.json()["purge_after"] == deadline
        )
        w.clock.advance(1)
        expired = w.client.post(path, json=entry(2), headers=headers)
        assert expired.status_code == 409, expired.text
        snapshot = w.client.get(path, headers=headers).json()
        assert snapshot["purge_after"] == deadline and snapshot["revision"] == 2
        assert len(snapshot["entries"]) == 2
