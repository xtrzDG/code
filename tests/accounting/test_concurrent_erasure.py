"""An upload admitted before deletion cannot put its object after the file sweep."""

from collections.abc import Generator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from threading import Event

import pytest

from app.contracts.locks import AdvisoryLockAdapterContract
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.businesses.deletion import business_file_erasure
from app.utilities.accounting.workspace_lock import accounting_workspace_lock
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.business_closures.closure_world import open_closure_world
from tests.e2e.harness_settings import E2E_ENVIRONMENT


def test_account_erasure_waits_for_the_original_and_refuses_late_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with open_closure_world(
        {**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)}
    ) as world:
        w = world.workshop
        tenant = BusinessId(world.business_b)
        enable_documents(w.container, tenant)
        vault = w.container.adapters.accounting_vault()
        original_put = vault.put
        uploading, sweeping, resume = Event(), Event(), Event()
        ids: list[AccountingDocumentId] = []

        def slow_put(
            business: BusinessId, document: AccountingDocumentId, data: bytes
        ) -> None:
            ids.append(document)
            uploading.set()
            assert resume.wait(15)
            original_put(business, document, data)

        @contextmanager
        def observe_sweep(
            locks: AdvisoryLockAdapterContract, business: BusinessId
        ) -> Generator[None]:
            sweeping.set()
            with accounting_workspace_lock(locks, business):
                yield

        monkeypatch.setattr(vault, "put", slow_put)
        monkeypatch.setattr(
            business_file_erasure, "accounting_workspace_lock", observe_sweep
        )
        with ThreadPoolExecutor(max_workers=2) as pool:
            pending = pool.submit(
                w.client.post,
                f"/v1/businesses/{tenant}/documents",
                headers=world.owner_b,
                json={"media_type": "image/png", "data_base64": encoded(photo())},
            )
            try:
                assert uploading.wait(15)
                world.close_b()
                w.clock.advance(31 * 86400)
                world.tick("queue_business_deletions")
                erasing = pool.submit(w.run_queued_jobs)
                assert sweeping.wait(15)
            finally:
                resume.set()
            answer = pending.result(timeout=15)
            assert answer.status_code == 409, answer.text
            erasing.result(timeout=15)
        assert len(ids) == 1 and vault.read(tenant, ids[0]) is None
        assert "accounting_documents" not in world.rows_of(world.business_b)
