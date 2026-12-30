"""The invitation credit belongs to each recipient's actual monthly agreement."""

from app.schemas.constants.billing import BillingPeriod
from app.schemas.dto.billing_cabinet import (
    ChangePlanCommand,
    ChangePlanRequest,
    StartTrialCommand,
    StartTrialRequest,
)
from tests.billing.billing_settings import USA
from tests.billing.paid_world import build_trial, checkout, pay
from tests.billing.test_custom_volume import BASE, choose
from tests.referrals.referral_billing_world import refer_by_invitation


def test_each_owner_earns_their_own_negotiated_month_in_their_currency() -> None:
    referred = build_trial()
    bed = referred.testbed
    inviter = bed.add_user(email="inviter@example.test")
    referring = bed.add_business(inviter, USA)
    refer_by_invitation(bed, referred.business.id, referring)
    bed.start_trial.run(
        StartTrialCommand(
            user_id=inviter.id,
            business_id=referring.id,
            request=StartTrialRequest(plan_key=BASE, custom_volume=choose(80, 10)),
        )
    )
    bed.change_plan.run(
        ChangePlanCommand(
            user_id=referred.owner.id,
            business_id=referred.business.id,
            request=ChangePlanRequest(
                plan_key=BASE,
                billing_period=BillingPeriod.MONTHLY,
                custom_volume=choose(450, 300, "GEL"),
            ),
        )
    )

    pay(referred, checkout(referred))

    [first] = bed.billing_credit_repo.list_by_business(referred.business.id)
    [second] = bed.billing_credit_repo.list_by_business(referring.id)
    assert [
        (first.currency_code, first.amount_minor),
        (second.currency_code, second.amount_minor),
    ] == [("GEL", 31_892), ("USD", 4_900)]
