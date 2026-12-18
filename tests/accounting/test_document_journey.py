import csv
import io
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from app.schemas.dto.jobs import JobTick
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.platform.constrained_strings import JobName
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import Workshop, bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import sign_in_and_create_restaurant

type Headers = dict[str, str]
type DocumentData = dict[str, Any]


@pytest.fixture
def cabinet(tmp_path: Path) -> Iterator[tuple[Workshop, Headers, str]]:
    workshop = start_workshop(
        {**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)}
    )
    with workshop.client:
        token, _, business = sign_in_and_create_restaurant(workshop)
        yield workshop, bearer(token), business


def upload(
    w: Workshop, path: str, headers: Headers, kind: str = "receipt"
) -> DocumentData:
    response = w.client.post(
        path,
        json={"data_base64": encoded(photo()), "media_type": "image/png", "kind": kind},
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return dict(response.json())


def maintenance(w: Workshop) -> int:
    job = w.container.use_cases.accounting_root().maintenance
    tick = JobTick(
        job_name=JobName("maintain_accounting_documents"),
        scheduled_at=w.clock.wall_clock.now_unix(),
    )
    return int(job.operate(tick).processed_count)


def test_owner_can_correct_every_field_export_and_delete(
    cabinet: tuple[Workshop, Headers, str],
) -> None:
    w, headers, business = cabinet
    path = f"/v1/businesses/{business}/documents"
    client = w.client
    assert client.get(path + "/availability", headers=headers).json() == {
        "enabled": False
    }
    assert client.get(path, headers=headers).status_code == 404
    enable_documents(w.container, BusinessId(business))
    doc = upload(w, path, headers)
    assert doc["state"] == "extraction_unavailable" and doc["can_retry"]
    assert all(value is None for value in doc["fields"].values())
    original = client.get(f"{path}/{doc['id']}/original", headers=headers)
    assert original.content == photo()
    assert original.headers["content-disposition"].startswith("attachment")
    assert original.headers["x-content-type-options"] == "nosniff"
    stored = w.container.config.app_settings().recordings_directory
    encrypted = [
        file.read_bytes() for file in Path(str(stored)).rglob("*") if file.is_file()
    ]
    assert encrypted and all(photo() not in contents for contents in encrypted)

    another, _ = w.sign_in_with_email("other-owner@example.test")
    for route in (path, f"{path}/{doc['id']}/original", f"{path}/exports/zip"):
        assert client.get(route, headers=bearer(another)).status_code == 404
    fields = {
        "document_date": "2026-10-02",
        "vendor": "=Example vendor",
        "category": "supplies",
        "currency": "EUR",
        "amount_minor": 1234,
        "subtotal_minor": 1200,
        "tax_minor": 34,
        "tax_id": "DE123456789",
        "due_date": "2026-10-09",
        "expiry_date": "2027-01-01",
    }
    review = {
        "fields": fields,
        "include_in_spend": True,
        "expected_updated_at": doc["updated_at"],
    }
    response = client.put(f"{path}/{doc['id']}", json=review, headers=headers)
    assert response.status_code == 200, response.text
    assert (
        response.json()["fields"] == fields and response.json()["state"] == "reviewed"
    )
    assert (
        client.put(f"{path}/{doc['id']}", json=review, headers=headers).status_code
        == 409
    )
    second = upload(w, path, headers, "invoice")
    assert (
        client.put(
            f"{path}/{second['id']}",
            json={
                **review,
                "include_in_spend": False,
                "expected_updated_at": second["updated_at"],
            },
            headers=headers,
        ).status_code
        == 200
    )
    month = client.get(f"{path}/months/2026-10", headers=headers).json()
    assert month["spend"] == [
        {"currency": "EUR", "amount_minor": 1234, "category": "supplies"}
    ]
    assert (month["included"], month["excluded"]) == (1, 1)
    first = client.get(path, params={"limit": "1"}, headers=headers).json()
    last = client.get(
        path, params={"limit": "1", "cursor": first["next_cursor"]}, headers=headers
    ).json()
    assert (
        first["items"][0]["id"] != last["items"][0]["id"]
        and last["next_cursor"] is None
    )
    table = client.get(
        f"{path}/exports/csv", params={"month": "2026-10"}, headers=headers
    ).content
    rows = list(csv.DictReader(io.StringIO(table.decode("utf-8-sig"))))
    assert (
        len(rows) == 2
        and rows[0]["vendor"] == "'=Example vendor"
        and rows[0]["amount"] == "12.34"
    )
    archive = client.get(f"{path}/exports/zip", headers=headers)
    assert archive.status_code == 200
    with zipfile.ZipFile(io.BytesIO(archive.content)) as zipped:
        assert zipped.read("documents.csv") == table
        assert zipped.read(doc["id"] + ".png") == photo()
    assert client.delete(f"{path}/{doc['id']}", headers=headers).status_code == 204
    assert (
        client.get(f"{path}/{doc['id']}/original", headers=headers).status_code == 404
    )
    assert client.get(f"{path}/months/2026-10", headers=headers).json()["spend"] == []
    # Retention removes the other document even after the rollout is turned off.
    enable_documents(w.container, BusinessId(business), enabled=False)
    w.clock.advance(400 * 86400)
    assert maintenance(w) == 1
    assert not any(file.is_file() for file in Path(str(stored)).rglob("*"))


def test_body_and_types_refused_before_storage(
    cabinet: tuple[Workshop, Headers, str],
) -> None:
    w, headers, business = cabinet
    enable_documents(w.container, BusinessId(business))
    path = f"/v1/businesses/{business}/documents"
    for media, data in (
        ("text/html", encoded(b"hello")),
        ("image/png", encoded(b"<html></html>")),
        ("application/pdf", encoded(photo())),
    ):
        response = w.client.post(
            path,
            headers=headers,
            json={"kind": "contract", "media_type": media, "data_base64": data},
        )
        assert response.status_code == 422
    assert (
        w.client.post(
            path,
            headers={**headers, "Content-Type": "application/json"},
            content=b" " * (7 * 1024**2 + 1),
        ).status_code
        == 413
    )
    assert w.client.get(path, headers=headers).json()["items"] == []
