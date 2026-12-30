"""Each rental month of a number: billed, on the platform, or the number goes back."""

from typed_time_provider import Microseconds

from app.schemas.constants.billing import InvoiceKind, InvoiceStatus, UsageKind
from app.schemas.constants.phone_numbers import (
    PhoneNumberReleaseReason,
    PhoneNumberStatus,
)
from app.schemas.domain.billing import InvoiceDocument, UsageEventDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.users import UserDocument
from app.schemas.dto.billing_cabinet import (
    BillingOverviewQuery,
    StartTrialCommand,
    StartTrialRequest,
)
from app.schemas.typings.billing.prefixed_id import InvoiceId
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.use_cases.billing.billing_overview_invoices import (
    MAX_RECENT_INVOICES,
    overview_invoices,
)
from app.utilities.storage.release_gates import PHONE_NUMBER_RENTAL_GATE, is_gate_open
from tests.billing.grace_steps import end_trial, pay_open_invoices
from tests.phone_numbers.phone_world import PhoneWorld

TRIAL_DAYS: int = 14
MONTH_DAYS: int = 31


def paying_business(world: PhoneWorld) -> tuple[UserDocument, BusinessDocument]:
    """A monthly subscription paid after the trial, charges automatic."""

    owner, business = world.owner_and_business(card_on_file=False)
    world.start_trial.run(
        StartTrialCommand(
            user_id=owner.id, business_id=business.id, request=StartTrialRequest()
        )
    )
    pay_open_invoices(world, owner, business)
    world.clock.advance(days=TRIAL_DAYS, hours=1)
    end_trial(world)
    return owner, business


def bill(world: PhoneWorld) -> int:
    return world.run_job(world.bill_rentals, "bill_phone_number_rentals")


def rental_invoices(
    world: PhoneWorld, business: BusinessDocument
) -> list[InvoiceDocument]:
    return [
        invoice
        for invoice in world.invoices(business.id)
        if invoice.kind is InvoiceKind.NUMBER_RENTAL
    ]


def rental_usage(
    world: PhoneWorld, business: BusinessDocument
) -> list[UsageEventDocument]:
    return [
        event
        for event in world.usage_event_repo.list_by_business_between(
            business.id, Microseconds(0), Microseconds(world.clock.now() + 1)
        )
        if event.kind is UsageKind.NUMBER_RENTAL
    ]


def test_a_paying_customer_gets_a_bill_each_month() -> None:
    world = PhoneWorld()
    owner, business = paying_business(world)
    world.rent_austin_number(owner, business)
    rented_at = world.rented(business).rented_at

    assert bill(world) == 1
    assert bill(world) == 0

    [invoice] = rental_invoices(world, business)
    assert int(invoice.amount_minor) == 500
    assert str(invoice.currency_code) == "GEL"
    assert invoice.period_start == rented_at
    assert "+1 512-555-0142" in str(invoice.description)
    [usage] = rental_usage(world, business)
    assert int(usage.cost_micro_usd) == 1_150_000
    number = world.rented(business)
    assert number.billed_until == invoice.period_end
    assert any("5,00" in text or "5.00" in text for text in world.notifier.texts())

    world.clock.advance(days=MONTH_DAYS)
    assert bill(world) == 1
    assert len(rental_invoices(world, business)) == 2
    assert len(rental_usage(world, business)) == 2


def test_a_month_in_the_trial_is_on_the_platform() -> None:
    world = PhoneWorld()
    # In the trial, with the card the owner saved.
    owner, business = world.owner_and_business()
    world.rent_austin_number(owner, business)

    assert bill(world) == 1

    assert rental_invoices(world, business) == []
    query = BillingOverviewQuery(user_id=owner.id, business_id=business.id)
    assert world.get_overview.run(query).next_number_rental is None
    assert len(rental_usage(world, business)) == 1
    assert world.rented(business).status is PhoneNumberStatus.ACTIVE


def test_nobody_paying_gives_the_number_back_after_its_first_month() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    world.rent_austin_number(owner, business)

    # The first month of a number taken before any payment: on the platform.
    assert bill(world) == 1
    assert rental_invoices(world, business) == []
    world.clock.advance(days=MONTH_DAYS)

    assert bill(world) == 1

    number = world.rented(business)
    assert number.status is PhoneNumberStatus.RELEASING
    assert number.release_reason is PhoneNumberReleaseReason.UNPAID
    assert len(rental_usage(world, business)) == 1
    assert world.notifier.texts() != []


def test_months_missed_while_the_job_was_down_are_billed_one_by_one() -> None:
    world = PhoneWorld()
    owner, business = paying_business(world)
    world.rent_austin_number(owner, business)
    world.clock.advance(days=2 * MONTH_DAYS + 1)

    assert bill(world) == 3

    invoices = rental_invoices(world, business)
    assert len(invoices) == 3
    assert [invoice.period_end for invoice in invoices[:-1]] == [
        invoice.period_start for invoice in invoices[1:]
    ]
    assert world.rented(business).billed_until > world.clock.now()


def test_with_the_rental_gate_open_the_first_month_is_billed_and_recorded() -> None:
    world = PhoneWorld()
    owner, business = paying_business(world)
    world.rent_austin_number(owner, business)
    rented_at = world.rented(business).rented_at

    assert is_gate_open(PHONE_NUMBER_RENTAL_GATE) is True
    assert bill(world) == 1

    [invoice] = rental_invoices(world, business)
    assert invoice.period_start == rented_at
    assert len(rental_usage(world, business)) == 1
    assert world.rented(business).billed_until == invoice.period_end


def test_rental_estimate_matches_the_invoice_after_an_interruption() -> None:
    world = PhoneWorld()
    owner, business = paying_business(world)
    world.rent_austin_number(owner, business)
    number = world.rented(business)
    query = BillingOverviewQuery(user_id=owner.id, business_id=business.id)
    upcoming = world.get_overview.run(query).next_number_rental
    assert upcoming is not None and upcoming.amount is not None
    assert upcoming.starts_at == number.rented_at
    assert bill(world) == 1
    [invoice] = rental_invoices(world, business)
    assert upcoming.amount.money.amount_minor == invoice.amount_minor
    assert upcoming.amount.money.currency_code == invoice.currency_code
    assert upcoming.starts_at == invoice.period_start

    # The invoice was saved; the interrupted worker has not moved the rental cursor.
    world.phone_number_repo.save(number)
    next_month = world.get_overview.run(query).next_number_rental
    assert next_month is not None and next_month.starts_at == invoice.period_end


def test_number_rental_with_no_exchange_rate_keeps_its_date_and_no_amount() -> None:
    world = PhoneWorld()
    owner, business = paying_business(world)
    world.rent_austin_number(owner, business)
    number = world.rented(business)
    number.currency_code = CurrencyCode("JPY")
    world.phone_number_repo.save(number)
    query = BillingOverviewQuery(user_id=owner.id, business_id=business.id)
    forecast = world.get_overview.run(query).next_number_rental
    assert forecast is not None
    assert forecast.starts_at == number.rented_at
    assert forecast.amount is None
    assert bill(world) == 0


def test_an_old_unpaid_rental_is_still_visible_beyond_recent_invoice_history() -> None:
    world = PhoneWorld()
    owner, business = paying_business(world)
    world.rent_austin_number(owner, business)
    bill(world)
    [old_rental] = rental_invoices(world, business)
    paid = [
        old_rental.model_copy(update={"id": InvoiceId(), "status": InvoiceStatus.PAID})
        for _ in range(MAX_RECENT_INVOICES + 1)
    ]
    older_void = old_rental.model_copy(
        update={"id": InvoiceId(), "status": InvoiceStatus.VOID}
    )
    visible = overview_invoices([*paid, old_rental, older_void], LanguageTag("en"))
    assert len(visible) == MAX_RECENT_INVOICES + 1
    assert visible[-1].id == old_rental.id
    assert all(row.id != older_void.id for row in visible)
