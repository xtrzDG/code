import json
from io import BytesIO
from zipfile import ZipFile

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DocumentReviewState,
)
from app.schemas.domain.accounting_books import AccountingBookDocument, BookEntry
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.businesses.prefixed_id import BusinessId
from tests.accounting.fixtures import enable_documents
from tests.accounting.test_document_journey import maintenance
from tests.accounting.test_monthly_book_http import entry
from tests.business_closures.closure_world import open_closure_world


def test_original_erasure_drops_links_even_after_its_month_was_corrected() -> None:
    with open_closure_world() as world:
        w = world.workshop
        tenant = BusinessId(world.business_b)
        enable_documents(w.container, tenant)
        now = world.now()
        old_month, new_month = AccountingMonth("2026-08"), AccountingMonth("2026-09")
        source = AccountingDocument(
            business_id=tenant,
            month=new_month,
            kind=AccountingKind.RECEIPT,
            state=DocumentReviewState.REVIEWED,
            media_type=AccountingMediaType.PNG,
            created_at=now,
            updated_at=now,
        )
        linked = BookEntry.model_validate_json(
            json.dumps(
                {
                    "date": "2026-08-01",
                    "kind": "expense",
                    "description": "Vendor card payment",
                    "currency": "USD",
                    "amount_minor": 10,
                    "document_id": str(source.id),
                    "source": "statement",
                }
            )
        )
        repo = w.container.repositories.accounting_book_repo()
        scope = w.container.utilities.storage_scope()
        with scope.scoped_to_business(tenant):
            w.container.repositories.accounting_document_repo().save(source)
            repo.save(
                AccountingBookDocument(
                    business_id=tenant,
                    month=old_month,
                    entries=[linked],
                    created_at=now,
                    updated_at=now,
                )
            )
        response = w.client.delete(
            f"/v1/businesses/{tenant}/documents/{source.id}", headers=world.owner_b
        )
        assert response.status_code == 204, response.text
        with scope.scoped_to_business(tenant):
            book = repo.get(tenant, old_month)
        assert (
            book is not None
            and book.version == 1
            and str(source.id) not in book.model_dump_json()
        )
        assert (
            book.entries[0].amount_minor == 10 and book.entries[0].document_id is None
        )


def test_book_only_retention_and_closure_work_even_after_pilot_is_disabled() -> None:
    with open_closure_world() as world:
        w = world.workshop
        a, b = BusinessId(world.business_a), BusinessId(world.business_b)
        month = AccountingMonth("2026-10")
        path = f"/v1/businesses/{b}/documents/books/{month}"
        enable_documents(w.container, b)
        assert (
            w.client.post(path, json=entry(), headers=world.owner_b).status_code == 200
        )
        enable_documents(w.container, enabled=False)
        w.clock.advance(3660 * 86400)
        assert maintenance(w) >= 1
        assert "accounting_books" not in world.rows_of(world.business_b)
        scope = w.container.utilities.storage_scope()
        repo = w.container.repositories.accounting_book_repo()
        for tenant in (a, b):
            with scope.scoped_to_business(tenant):
                repo.save(
                    AccountingBookDocument(
                        business_id=tenant,
                        month=month,
                        created_at=world.now(),
                        updated_at=world.now(),
                    )
                )
        # Owner's authenticated session must still be fresh when requesting closure.
        w.clock.advance(1)
        closed = w.client.post(
            world.closure_path,
            json={"confirmation_name": "Mtsvane Ezo"},
            headers=world.sign_in_owner_b(),
        )
        assert closed.status_code == 200, closed.text
        w.clock.advance(31 * 86400)
        world.tick("queue_business_deletions")
        w.run_queued_jobs()
        assert "accounting_books" not in world.rows_of(world.business_b)
        assert world.rows_of(world.business_a)["accounting_books"] == 1


def test_full_privacy_export_includes_only_the_owners_books_when_pilot_is_off() -> None:
    with open_closure_world() as world:
        w = world.workshop
        base = f"/v1/businesses/{world.business_b}"
        enable_documents(w.container, enabled=True)
        for tenant, headers, month in (
            (world.business_b, world.owner_b, "2026-10"),
            (world.business_a, world.owner_a, "2026-11"),
        ):
            balanced = w.client.post(
                f"/v1/businesses/{tenant}/documents/books/{month}",
                json={
                    "action": "balance",
                    "expected_revision": 0,
                    "currency": "USD",
                    "opening_minor": 0,
                    "closing_minor": 0,
                },
                headers=headers,
            )
            assert balanced.status_code == 200, balanced.text
        enable_documents(w.container, enabled=False)
        asked = w.client.post(
            base + "/business-exports", json={}, headers=world.owner_b
        )
        assert asked.is_success, asked.text
        w.run_queued_jobs()
        link = w.client.post(
            f"{base}/business-exports/{asked.json()['id']}/download-link",
            json={},
            headers=world.owner_b,
        )
        assert link.is_success, link.text
        downloaded = w.client.get(link.json()["download_path"], headers=world.owner_b)
        with ZipFile(BytesIO(downloaded.content)) as archive:
            assert b"Archive format 3." in archive.read("README.txt")
            books = json.loads(archive.read("accounting_books.json"))
            assert [(book["business_id"], book["month"]) for book in books] == [
                (world.business_b, "2026-10")
            ]
            assert books[0]["balances"][0]["currency"] == "USD"
