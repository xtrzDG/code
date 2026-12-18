from pathlib import Path

from app.schemas.typings.businesses.prefixed_id import BusinessId
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import sign_in_and_create_restaurant


def test_same_key_rechecks_owner_and_flag_without_replaying_deleted_data(
    tmp_path: Path,
) -> None:
    w = start_workshop({**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)})
    with w.client:
        token, _, business = sign_in_and_create_restaurant(w)
        tenant = BusinessId(business)
        enable_documents(w.container, tenant)
        path = f"/v1/businesses/{business}/documents"
        body = {
            "kind": "receipt",
            "media_type": "image/png",
            "data_base64": encoded(photo()),
        }
        headers = {**bearer(token), "Idempotency-Key": "one-receipt"}
        first = w.client.post(path, json=body, headers=headers)
        assert first.status_code == 201, first.text
        same = w.client.post(path, json=body, headers=headers)
        assert same.status_code == 201 and same.json() == first.json()
        assert len(w.client.get(path, headers=headers).json()["items"]) == 1
        assert (
            w.client.post(
                path, json={**body, "kind": "contract"}, headers=headers
            ).status_code
            == 409
        )
        enable_documents(w.container, tenant, enabled=False)
        assert w.client.post(path, json=body, headers=headers).status_code == 404
