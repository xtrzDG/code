"""
A provider's approved payment, once the worker applied it, marks the
invoices it paid with the provider's mode and tells the platform team once
(the founder's outreach); a declined or repeated one tells nobody.
"""

import json

from app.schemas.constants.billing import InvoiceStatus
from app.schemas.constants.payments import PaymentProvider
from app.schemas.domain.payments import PaymentOrderDocument
from tests.billing.billing_settings import sign_flitt_callback
from tests.billing.route_world import RouteWorld

WEBHOOK_PATH: str = "/v1/payments/flitt/webhook"


def deliver(world: RouteWorld, order: PaymentOrderDocument, status: str) -> None:
    body: str = json.dumps(
        sign_flitt_callback(world.testbed.callback_parameters(order, status))
    )
    sent = world.client.post(
        WEBHOOK_PATH, content=body, headers={"Content-Type": "application/json"}
    )
    assert sent.status_code == 200, sent.text


def test_an_applied_payment_marks_its_invoices_and_tells_the_team_once() -> None:
    world = RouteWorld()
    world.start_trial()
    order = world.checkout()

    deliver(world, order, "approved")
    deliver(world, order, "approved")
    applied = world.run_payment_jobs()

    assert [receipt.outcome.value for receipt in applied] == ["applied", "duplicate"]
    (notice,) = world.testbed.payment_jobs.outreach_notices.payments
    assert notice.business_id == world.business.id
    assert notice.business_name == world.business.name
    assert notice.provider is PaymentProvider.FLITT
    # The test merchant's credentials (PaymentRecords' modes): test mode.
    assert notice.is_live_mode is False
    assert notice.amount is not None
    assert int(notice.amount.amount_minor) == int(order.amount_minor)
    paid = [
        invoice
        for invoice in world.testbed.invoice_repo.list_by_business(world.business.id)
        if invoice.status is InvoiceStatus.PAID
    ]
    assert paid
    assert {invoice.is_live_mode for invoice in paid} == {False}


def test_a_declined_payment_tells_nobody() -> None:
    world = RouteWorld()
    world.start_trial()
    order = world.checkout()

    deliver(world, order, "declined")

    assert [r.outcome.value for r in world.run_payment_jobs()] == ["applied"]
    assert world.testbed.payment_jobs.outreach_notices.payments == []
    assert all(
        invoice.is_live_mode is None
        for invoice in world.testbed.invoice_repo.list_by_business(world.business.id)
    )
