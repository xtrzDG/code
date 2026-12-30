"""A provider outage preserves an owner's original and can be retried in place."""

from pathlib import Path
from unittest.mock import Mock

from app.containers.app import AppContainer
from app.schemas.constants.accounting import AccountingMediaType
from app.schemas.constants.monitoring import PlatformAlertCode
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.admin.alerts.alert_rules import PLATFORM_ALERT_RULES
from scripts.visual_api import replace_provider
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import sign_in_and_create_restaurant


def test_incomplete_pair_retries_original_and_distinguishes_unreadable_content(
    tmp_path: Path,
) -> None:
    reader = Mock()
    blank = Reading(fields=AccountingFields())
    reader.extract.side_effect = [
        blank,
        ExternalServiceError("provider refused"),
        ExternalServiceError("provider still unavailable"),
        blank,
        blank,
    ]

    def prepare(container: AppContainer) -> None:
        replace_provider(container.use_cases.accounting_extractor, reader)

    w = start_workshop(
        {**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)}, prepare=prepare
    )
    with w.client:
        token, _, biz = sign_in_and_create_restaurant(w)
        owner = bearer(token)
        tenant = BusinessId(biz)
        enable_documents(w.container, tenant)
        url = f"/v1/businesses/{biz}/documents"
        content = photo()
        response = w.client.post(
            url,
            headers=owner,
            json={"media_type": "image/png", "data_base64": encoded(content)},
        )
        assert response.status_code == 201
        doc = response.json()
        assert doc["state"] == "extraction_unavailable" and doc["can_retry"]
        code = PlatformAlertCode.DOCUMENT_EXTRACTION_UNAVAILABLE
        checks = w.container.use_cases.platform_ops.platform_alert_checks()
        [alert] = checks.run(
            {code: PLATFORM_ALERT_RULES[code]}, w.clock.wall_clock.now_unix()
        )
        assert alert.is_firing and int(alert.figure) == 1
        assert "provider refused" not in str(alert.detail)
        doc_url = f"{url}/{doc['id']}"
        assert w.client.get(doc_url + "/original", headers=owner).content == content
        revision = {"expected_updated_at": doc["updated_at"]}
        retry = doc_url + "/retry"
        outsider, _ = w.sign_in_with_email("other-owner@example.test")
        assert (
            w.client.post(retry, headers=bearer(outsider), json=revision).status_code
            == 404
        )
        enable_documents(w.container, tenant, enabled=False)
        assert w.client.post(retry, headers=owner, json=revision).status_code == 404
        enable_documents(w.container, tenant)
        weekly = w.client.get(url + "/weekly", headers=owner).json()
        assert weekly["retryable"] == 1 and weekly["unreadable"] == 0
        assert weekly["processed"] == 0
        failed = w.client.post(retry, headers=owner, json=revision)
        assert failed.status_code == 200 and failed.json()["can_retry"]
        assert w.client.post(retry, headers=owner, json=revision).status_code == 409
        done = w.client.post(
            retry,
            headers=owner,
            json={"expected_updated_at": failed.json()["updated_at"]},
        )
        assert done.status_code == 200
        recovered = done.json()
        assert recovered["id"] == doc["id"] and recovered["state"] == "unreadable"
        assert not recovered["can_retry"]
        assert len(w.client.get(url, headers=owner).json()["items"]) == 1
        assert w.client.get(doc_url + "/original", headers=owner).content == content
        history = w.client.get(doc_url + "/history", headers=owner).json()["items"]
        assert [item["action"] for item in reversed(history)] == [
            "uploaded",
            "extraction_unavailable",
            "retry_started",
            "extraction_unavailable",
            "retry_started",
            "unreadable",
        ]
        assert [call.kwargs["verifying"] for call in reader.extract.call_args_list] == [
            False,
            True,
            False,
            False,
            True,
        ]
        assert all(
            call.args == (AccountingMediaType.PNG, content)
            for call in reader.extract.call_args_list
        )
        assert (
            w.client.post(
                retry,
                headers=owner,
                json={"expected_updated_at": recovered["updated_at"]},
            ).status_code
            == 409
        )
        assert w.client.delete(doc_url, headers=owner).status_code == 204
        assert w.client.post(retry, headers=owner, json=revision).status_code == 404
