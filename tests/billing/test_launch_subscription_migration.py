"""Historical charges keep their original amounts and effective entitlements."""

import json

import pytest
from typed_time_provider import Microseconds

from app.adapters.storage.persisted_document_codec import PersistedDocumentCodec
from app.registries.billing.plan_registry import PlanRegistry
from app.schemas.constants.billing import InvoiceKind, InvoiceStatus, PlanKey, UsageKind
from app.schemas.domain.billing import InvoiceDocument, SubscriptionDocument
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.billing.strings import InvoiceDescription
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.storage.constrained_strings import DocumentCollectionName
from app.use_cases.shared.subscription_pricing import price_overage_per_minute
from app.utilities.billing.billing_periods import add_calendar_months
from app.utilities.billing.voice_packages import effective_plan, voice_package_history
from tests.billing.billing_settings import ITALY
from tests.billing.billing_testbed import BillingTestbed
from tests.billing.exchange_rate_fixtures import rate_registry
from tests.billing.usage_steps import start_trial

# A pre-launch service period still running when the new price book goes live.
START = Microseconds(1_795_737_600_000_000)
RENEWAL = Microseconds(1_798_329_600_000_000)


def old_document(**fields: object) -> SubscriptionDocument:
    testbed = BillingTestbed()
    _, business = start_trial(testbed, ITALY)
    raw = testbed.subscription(business.id).model_dump(mode="json")
    raw.pop("launch_pricing_at")
    raw.update(
        schema_version="6",
        voice_package_history=[],
        updated_at=START,
        period_start=START,
        period_end=RENEWAL,
        price_minor=17500,
    )
    raw.update(fields)
    codec = PersistedDocumentCodec(
        SubscriptionDocument, DocumentCollectionName("subscriptions")
    )
    decoded = codec.decode(json.dumps(raw))
    assert codec.decode(codec.encode(decoded)) == decoded
    return decoded


@pytest.mark.parametrize(
    ("old", "new", "period"),
    [
        (17500, 36900, "monthly"),
        (12500, 33900, "monthly"),
        (178500, 376380, "annual"),
        (127500, 345780, "annual"),
        (12345, 12345, "monthly"),
    ],
)
def test_migration_only_reprices_recognised_catalogue_amounts(
    old: int, new: int, period: str
) -> None:
    row = old_document(price_minor=old, billing_period=period)
    assert row.plan_key is PlanKey.VOICE_AND_CHAT
    assert row.price_minor == new
    assert row.is_setup_fee_waived is (period == "annual")


def test_further_kazakh_locations_move_from_their_archived_regional_price() -> None:
    assert (
        old_document(currency_code="KZT", price_minor=6_990_000).price_minor
        == 18_490_000
    )
    assert (
        old_document(currency_code="KZT", price_minor=6_890_000).price_minor
        == 6_890_000
    )


def test_provider_agreements_and_cancelled_records_keep_their_price() -> None:
    assert (
        old_document(provider_reference="authorised-recurring-id").price_minor == 17500
    )
    assert old_document(status="cancelled").price_minor == 17500


def test_voice_terms_and_rate_switch_only_at_renewal() -> None:
    plans = PlanRegistry()
    row = old_document()
    assert row.launch_pricing_at == RENEWAL
    history = voice_package_history(row, plans)
    assert [(term.effective_at, term.included_voice_minutes) for term in history] == [
        (START, 400),
        (RENEWAL, 2600),
    ]
    old = effective_plan(row, plans, Microseconds(int(RENEWAL) - 1))
    new = effective_plan(row, plans, RENEWAL)
    assert (old.included_voice_minutes, old.included_dialogs) == (400, 1500)
    assert (new.included_voice_minutes, new.included_dialogs) == (2600, 2500)
    rates = rate_registry()
    currency = CurrencyCode("GEL")
    rate, estimated = price_overage_per_minute(old, currency, rates, plans, legacy=True)
    assert (rate.amount_minor, estimated) == (44, True)
    rate, estimated = price_overage_per_minute(new, currency, rates, plans)
    assert (rate.amount_minor, estimated) == (95, False)


def test_past_due_legacy_period_cannot_reprice_a_closed_pre_launch_month() -> None:
    expired = Microseconds(1_790_000_000_000_000)
    row = old_document(
        period_end=expired, period_start=int(expired) - 1, updated_at=expired
    )
    assert row.launch_pricing_at is not None and row.launch_pricing_at > expired
    assert effective_plan(row, PlanRegistry(), expired).included_voice_minutes == 400


def test_late_usage_preserves_the_rate_and_paid_invoice_of_each_period() -> None:
    testbed = BillingTestbed()
    owner = testbed.add_user(email="owner@example.test")
    business = testbed.add_business(owner, ITALY)
    row = old_document(business_id=str(business.id), status="active")
    testbed.subscription_repo.save(row)
    end = add_calendar_months(RENEWAL, 1, business.timezone)
    paid: list[InvoiceDocument] = []
    for start, until, name, price, minutes in (
        (START, RENEWAL, "Voice + chat", 17500, 401),
        (RENEWAL, end, "Medium", 36900, 2601),
    ):
        invoice = InvoiceDocument(
            business_id=business.id,
            subscription_id=row.id,
            kind=InvoiceKind.SERVICE_PERIOD,
            status=InvoiceStatus.PAID,
            description=InvoiceDescription(name),
            amount_minor=MoneyAmountMinor(price),
            currency_code=CurrencyCode("EUR"),
            period_start=start,
            period_end=until,
            paid_at=start,
        )
        testbed.invoice_repo.save(invoice)
        paid.append(invoice)
        testbed.record_usage(
            business.id, UsageKind.VOICE_SECONDS, minutes * 60, occurred_at=start
        )
    testbed.clock.move_to(end)
    assert testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 2
    assert testbed.run_job(testbed.invoice_usage_overage, "invoice_usage_overage") == 0
    extras = {
        i.period_start: i.amount_minor
        for i in testbed.invoices(business.id)
        if i.kind is InvoiceKind.USAGE_OVERAGE
    }
    assert extras == {START: 15, RENEWAL: 35}
    assert all(
        testbed.invoice_repo.get(business.id, invoice.id) == invoice for invoice in paid
    )
