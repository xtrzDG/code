"""
Which lifecycle steps make a payment page's charges stale
(`is_changed_by_owner_since`): the owner's pause, call-off, early end or
cancellation after the page opened, of the page's own subscription. The
pause job's end of a pause on time moves nothing.
"""

import pytest
from typed_time_provider import Microseconds

from app.schemas.constants.subscription_lifecycle import SubscriptionEventKind
from app.schemas.domain.billing import SubscriptionDocument
from app.schemas.domain.subscription_events import SubscriptionEventDocument
from app.schemas.typings.billing.prefixed_id import SubscriptionId
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.billing.payment_webhook.payment_page_fit import (
    is_changed_by_owner_since,
)
from tests.billing.paid_world import build_trial

OPENED: Microseconds = Microseconds(1_000_000)
LATER: Microseconds = Microseconds(2_000_000)


def step(
    subscription: SubscriptionDocument,
    kind: SubscriptionEventKind,
    *,
    occurred_at: Microseconds = LATER,
    actor_id: UserId | None = None,
    subscription_id: SubscriptionId | None = None,
) -> SubscriptionEventDocument:
    return SubscriptionEventDocument(
        business_id=subscription.business_id,
        subscription_id=subscription_id or subscription.id,
        kind=kind,
        occurred_at=occurred_at,
        actor_id=actor_id,
        created_at=occurred_at,
        updated_at=occurred_at,
    )


@pytest.mark.parametrize(
    ("kind", "is_owner", "expected"),
    [
        (SubscriptionEventKind.PAUSE_SCHEDULED, True, True),
        # The owner calls a pause off or ends it early.
        (SubscriptionEventKind.RESUMED, True, True),
        # The pause job ends a pause on time: the page set its charges then.
        (SubscriptionEventKind.RESUMED, False, False),
        (SubscriptionEventKind.CANCELLED, True, True),
        (SubscriptionEventKind.PAUSE_STARTED, False, False),
        (SubscriptionEventKind.WIN_BACK_SENT, False, False),
    ],
)
def test_only_the_owner_s_changes_after_the_page_opened_count(
    kind: SubscriptionEventKind, is_owner: bool, expected: bool
) -> None:
    world = build_trial()
    subscription = world.testbed.subscription(world.business.id)
    actor = world.owner.id if is_owner else None

    events = [step(subscription, kind, actor_id=actor)]

    assert is_changed_by_owner_since(events, subscription, OPENED) is expected


def test_a_change_before_the_page_or_of_another_subscription_does_not_count() -> None:
    world = build_trial()
    subscription = world.testbed.subscription(world.business.id)
    owner = world.owner.id

    events = [
        step(
            subscription,
            SubscriptionEventKind.CANCELLED,
            occurred_at=Microseconds(500_000),
            actor_id=owner,
        ),
        step(
            subscription,
            SubscriptionEventKind.PAUSE_SCHEDULED,
            actor_id=owner,
            subscription_id=SubscriptionId(),
        ),
    ]

    assert not is_changed_by_owner_since(events, subscription, OPENED)
