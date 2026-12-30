"""A renewal of the price book must respect both prices an owner saw."""

from decimal import Decimal

import pytest

from app.schemas.dto.billing_cabinet import (
    BillingOverviewQuery,
    SubscribeCommand,
    SubscribeRequest,
)
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.use_cases.shared import custom_volume
from tests.billing.billing_settings import USA
from tests.billing.billing_testbed import BillingTestbed
from tests.billing.test_custom_volume import BASE, choose


def test_an_overage_increase_requires_a_fresh_quote_even_at_the_monthly_minimum(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bed = BillingTestbed()
    owner = bed.add_user(email="quoted@example.test")
    business = bed.add_business(owner, USA)
    quote = choose(1, 1)
    command = SubscribeCommand(
        user_id=owner.id,
        business_id=business.id,
        request=SubscribeRequest(plan_key=BASE, custom_volume=quote),
    )
    monkeypatch.setattr(custom_volume, "VOICE_USD_PER_MINUTE", Decimal("0.10"))
    fresh = choose(1, 1)
    assert fresh.expected_price == quote.expected_price
    assert (quote.expected_overage_minor, fresh.expected_overage_minor) == (23, 24)

    with pytest.raises(ValidationFailedError, match="quote has changed"):
        bed.subscribe.execute(command)

    assert not bed.subscription_repo.list_by_business(business.id)
    assert not bed.invoices(business.id)
    assert not bed.stripe.checkout_sessions
    bed.subscribe.execute(
        command.model_copy(
            update={"request": SubscribeRequest(plan_key=BASE, custom_volume=fresh)}
        )
    )
    monkeypatch.setattr(custom_volume, "VOICE_USD_PER_MINUTE", Decimal("0.11"))
    result = bed.get_overview.run(
        BillingOverviewQuery(user_id=owner.id, business_id=business.id)
    )
    assert result.volume_rules is not None and result.volume_rules.overage_minor == 26
    assert (
        result.subscription is not None and result.subscription.custom_volume == fresh
    )
