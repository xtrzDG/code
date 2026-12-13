"""A timed-out provider attempt cannot finish a later retry on the same original."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import Mock

from app.containers.app import AppContainer
from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from scripts.visual_api import replace_provider
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import sign_in_and_create_restaurant


def test_late_provider_cannot_finish_another_attempt(tmp_path: Path) -> None:
    old_started, new_started, release_old, release_new = (Event() for _ in range(4))
    calls = 0

    def extract(
        _media: AccountingMediaType, content: bytes, *, verifying: bool
    ) -> Reading:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise ExternalServiceError("Unavailable")
        if calls == 2:
            old_started.set()
            if not release_old.wait(15):
                raise TimeoutError
            raise TimeoutError
        if calls == 3:
            new_started.set()
            if not release_new.wait(15):
                raise TimeoutError
        return Reading(fields=AccountingFields())

    def prepare(container: AppContainer) -> None:
        reader = Mock()
        reader.extract.side_effect = extract
        replace_provider(container.use_cases.accounting_extractor, reader)

    w = start_workshop(
        {**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)}, prepare=prepare
    )
    with w.client:
        token, _, biz = sign_in_and_create_restaurant(w)
        headers = bearer(token)
        tenant = BusinessId(biz)
        enable_documents(w.container, tenant)
        url = f"/v1/businesses/{biz}/documents"
        doc = w.client.post(
            url,
            headers=headers,
            json={"media_type": "image/png", "data_base64": encoded(photo())},
        ).json()
        revision = {"expected_updated_at": doc["updated_at"]}
        retry = f"{url}/{doc['id']}/retry"
        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(
                w.client.post, retry, headers=headers, json=revision
            )
            try:
                assert old_started.wait(5)
                assert (
                    w.client.post(retry, headers=headers, json=revision).status_code
                    == 409
                )
                w.clock.advance(3602)
                [ready] = w.client.get(url, headers=headers).json()["items"]
                assert ready["state"] == "extraction_unavailable" and ready["can_retry"]
                second = executor.submit(
                    w.client.post,
                    retry,
                    headers=headers,
                    json={"expected_updated_at": ready["updated_at"]},
                )
                assert new_started.wait(5)
                release_old.set()
                assert first.result(5).json()["state"] == "uploading"
                release_new.set()
                assert second.result(5).json()["state"] == "unreadable"
            finally:
                release_old.set()
                release_new.set()
        assert calls == 4
        assert (
            w.client.get(f"{url}/{doc['id']}/original", headers=headers).content
            == photo()
        )
