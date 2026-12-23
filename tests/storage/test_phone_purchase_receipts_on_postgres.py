"""A failed tenant transaction leaves a separately committed carrier receipt."""

from unittest.mock import patch

from app.containers.app import AppContainer
from app.schemas.dto.phone_numbers.provisioning import (
    PhoneNumberPurchase,
    ProvisionedPhoneNumber,
)
from app.schemas.exceptions.application_errors import ExternalServiceError
from tests.e2e.harness import start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.workshop_container import replace_provider
from tests.phone_numbers.phone_line_api import open_business, search_austin
from tests.phone_numbers.provisioner_fakes import FakePhoneNumberProvisioner
from tests.phone_numbers.test_phone_line_over_the_api import (
    KEY,
    maintain,
)
from tests.storage.postgres_roles import RoleDatabase
from tests.storage.postgres_server import ThrowawayPostgresServer


def test_receipt_commits_before_purchase_and_survives_channel_rollback(
    role_urls: RoleDatabase,
    postgres_server: ThrowawayPostgresServer,
    database_name: str,
) -> None:
    carrier = FakePhoneNumberProvisioner()

    def use_fake(container: AppContainer) -> None:
        replace_provider(container.adapters.calls.phone_number_provisioner, carrier)

    environment = {**E2E_ENVIRONMENT, **role_urls.environment()}
    workshop = start_workshop(environment, prepare=use_fake)
    buy = carrier.buy_number

    def verify_committed_receipt(
        purchase: PhoneNumberPurchase,
    ) -> ProvisionedPhoneNumber:
        with postgres_server.admin_connection(database_name) as independent:
            assert independent.execute(
                "select document_key, document->>'phone_number' "
                "from workshop.phone_number_purchase_intents"
            ).fetchall() == [(str(purchase.label), str(purchase.phone_number))]
        return buy(purchase)

    with workshop.client as client:
        base, headers = open_business(workshop)
        offers = search_austin(workshop, base, headers)
        [offer, *_] = offers["offers"]
        with (
            patch.object(carrier, "buy_number", side_effect=verify_committed_receipt),
            patch.object(
                workshop.container.repositories.channel_repo(),
                "save",
                side_effect=ExternalServiceError("write failed"),
            ),
        ):
            response = client.post(
                f"{base}/phone-line/number",
                headers={**headers, "Idempotency-Key": KEY},
                json={
                    "phone_number": offer["phone_number"],
                    "number_type": "local",
                    "offer_token": offer["offer_token"],
                    "monthly_price": offers["monthly_price"]["money"],
                },
            )
        assert response.status_code >= 500
        assert len(carrier.inventory) == 1
        with postgres_server.admin_connection(database_name) as independent:
            assert independent.execute(
                "select count(*) from workshop.phone_numbers"
            ).fetchone() == (0,)

    # A newly composed worker with fresh pools, the same database and carrier account.
    recovered = start_workshop(environment, prepare=use_fake)
    with recovered.client:
        maintain(recovered)
        maintain(recovered)

    [returned] = carrier.releases
    assert returned.provider_number_id == carrier.bought[0].provider_number_id
    assert carrier.inventory == {}
    with postgres_server.admin_connection(database_name) as independent:
        assert independent.execute(
            "select count(*) from workshop.phone_number_purchase_intents"
        ).fetchone() == (0,)
