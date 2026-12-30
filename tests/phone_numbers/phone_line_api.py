from typing import Any

from app.schemas.constants.payments import PaymentProvider
from app.schemas.domain.payment_methods import PaymentMethodSummary
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.shared.billing_records import find_current_subscription
from tests.e2e.harness import Workshop, bearer
from tests.e2e.journeys import sign_in_and_create_restaurant

type JsonObject = dict[str, Any]


def open_business(workshop: Workshop) -> tuple[str, dict[str, str]]:
    """A restaurant in its free trial, with a card on file (a number needs one)."""

    token, _, business_id = sign_in_and_create_restaurant(workshop)
    base, headers = f"/v1/businesses/{business_id}", bearer(token)
    trial = workshop.client.post(f"{base}/billing/trial", json={}, headers=headers)
    assert trial.status_code == 201, trial.text
    save_card(workshop, BusinessId(business_id))
    return base, headers


def save_card(workshop: Workshop, business_id: BusinessId) -> None:
    """The card the owner saved, as the payment provider reported it."""

    container = workshop.container
    repo = container.repositories.subscription_repo()
    now = container.time_provider.microsecond_wall_clock().now_unix()
    with container.utilities.storage_scope().platform_wide():
        subscription = find_current_subscription(repo, business_id)
        assert subscription is not None
        subscription.payment_method_summary = PaymentMethodSummary(
            provider=PaymentProvider.FLITT, saved_at=now
        )
        repo.save(subscription)


def search_austin(workshop: Workshop, base: str, headers: dict[str, str]) -> JsonObject:
    found = workshop.client.get(
        f"{base}/phone-line/offers",
        params={"country": "us", "number_type": "local", "city": " Austin "},
        headers=headers,
    )
    assert found.status_code == 200, found.text
    offers: JsonObject = found.json()
    return offers
