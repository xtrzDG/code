"""
The platform team's notices of the founder's outreach: one per new account
(its sign-in e-mail or phone and the link it came by) and one per paid
payment (business, amount, live or test), queued to every alert recipient
in the alerts' lane, never failing the sign-up or payment; and which mode
the configured payment credentials are in.
"""

import json
from typing import Any

import pytest
from typed_time_provider import Microseconds

from app.facilitators.outreach.outreach_notice_facilitator import (
    OutreachNoticeFacilitator,
)
from app.schemas.configurations.platform_alert_settings import PlatformAlertSettings
from app.schemas.constants.jobs import JobLane
from app.schemas.constants.payments import PaymentProvider, PaymentProviderMode
from app.schemas.constants.users import LoginMethod
from app.schemas.domain.signup_attribution import SignupAttribution
from app.schemas.domain.users import UserDocument
from app.schemas.dto.billing import Money
from app.schemas.dto.outreach_notices import PaymentNotice
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.analytics.constrained_strings import (
    ReferralCode,
    UtmCampaign,
    UtmSource,
)
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.businesses.strings import BusinessName
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.schemas.typings.monitoring.constrained_strings import AlertChatId
from app.schemas.typings.platform.constrained_strings import (
    CabinetBaseUrl,
    JobName,
    JobSerialKey,
)
from app.schemas.typings.platform.prefixed_id import QueuedJobId
from app.schemas.typings.platform.strings import JobPayloadJson
from app.schemas.typings.users.constrained_strings import EmailAddress
from app.utilities.config_helpers.app_settings.app_settings_assembler import (
    assemble_app_settings,
)
from app.utilities.config_helpers.payment_modes import (
    flitt_live_mode,
    payment_live_modes,
    stripe_live_mode,
)
from tests.billing.payment_job_queue import RecordingJobQueue
from tests.users.accounts_testbed import build_accounts_testbed

SETTINGS = PlatformAlertSettings(
    telegram_chat_ids=[AlertChatId("-1001234567890")],
    emails=[EmailAddress("website@getassistantworkshop.com")],
)
CABINET = CabinetBaseUrl("https://cabinet.example.com")
OWNER = UserDocument(
    login_method=LoginMethod.EMAIL,
    email=EmailAddress("owner@hotel.example"),
    locale=LanguageTag("en"),
    signup_attribution=SignupAttribution(
        referral_code=ReferralCode("hotel-tbilisi-7"),
        utm_source=UtmSource("cold-email"),
        utm_campaign=UtmCampaign("december"),
    ),
    created_at=Microseconds(1_790_000_000_000_000),
)
PAYMENT = PaymentNotice(
    business_id=BusinessId(),
    business_name=BusinessName("Hotel Rustaveli"),
    amount=Money(
        amount_minor=MoneyAmountMinor(4900), currency_code=CurrencyCode("EUR")
    ),
    provider=PaymentProvider.STRIPE,
    is_live_mode=True,
)


class RefusingJobQueue(RecordingJobQueue):
    def enqueue(
        self,
        job_name: JobName,
        payload: JobPayloadJson,
        business_id: BusinessId | None,
        run_at: Microseconds | None = None,
        lane: JobLane = JobLane.DEFAULT,
        serial_key: JobSerialKey | None = None,
    ) -> QueuedJobId:
        raise ExternalServiceError("The queue is down.")


def queued_texts(queue: RecordingJobQueue) -> list[dict[str, Any]]:
    assert {job.name for job in queue.jobs} == {"send_platform_alert"}
    return [json.loads(str(job.payload)) for job in queue.jobs]


def test_a_sign_up_is_told_to_every_recipient_with_its_link() -> None:
    queue = RecordingJobQueue()

    OutreachNoticeFacilitator(queue, SETTINGS, CABINET).announce_signup(OWNER)

    deliveries = queued_texts(queue)
    assert [d["channel"] for d in deliveries] == ["telegram", "email"]
    assert deliveries[1]["address"] == "website@getassistantworkshop.com"
    text: str = deliveries[1]["text"]
    assert text.startswith("NEW SIGN-UP")
    assert "Account: owner@hotel.example" in text
    assert "Ref: hotel-tbilisi-7" in text
    assert "Source: cold-email / - / december" in text
    assert "https://cabinet.example.com/admin/outreach" in text
    assert len({job.serial_key for job in queue.jobs}) == 2


def test_a_payment_names_the_business_amount_and_mode() -> None:
    queue = RecordingJobQueue()
    facilitator = OutreachNoticeFacilitator(queue, SETTINGS, None)

    facilitator.announce_payment(PAYMENT)
    facilitator.announce_payment(PAYMENT.model_copy(update={"is_live_mode": False}))
    facilitator.announce_payment(
        PAYMENT.model_copy(update={"is_live_mode": None, "amount": None})
    )

    texts: list[str] = [d["text"] for d in queued_texts(queue)][1::2]
    assert texts[0].startswith("PAYMENT RECEIVED")
    assert "Business: Hotel Rustaveli" in texts[0]
    assert "Amount: €49.00" in texts[0]
    assert "Provider: stripe, LIVE" in texts[0]
    assert "TEST mode" in texts[1]
    assert "Amount: -" in texts[2] and "mode unknown" in texts[2]
    assert all("/admin/outreach" not in text for text in texts)


def test_without_recipients_or_a_queue_nothing_fails() -> None:
    quiet = RecordingJobQueue()
    OutreachNoticeFacilitator(quiet, PlatformAlertSettings(), CABINET).announce_signup(
        OWNER
    )
    assert quiet.jobs == []

    refusing = OutreachNoticeFacilitator(RefusingJobQueue(), SETTINGS, CABINET)
    refusing.announce_signup(OWNER)
    refusing.announce_payment(PAYMENT)


def test_a_new_account_is_announced_once() -> None:
    testbed = build_accounts_testbed()

    testbed.sign_in_with_phone("+995 555 12 34 56")
    testbed.clock.advance(60)
    testbed.sign_in_with_phone("+995 555 12 34 56")

    (announced,) = testbed.outreach_notices.signups
    assert str(announced.phone_number) == "+995555123456"


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("sk_live_51abc", True),
        ("rk_live_51abc", True),
        ("sk_test_51abc", False),
        ("rk_test_51abc", False),
        ("", None),
        ("pk_live_51abc", None),
    ],
)
def test_stripe_mode_follows_its_key(key: str, expected: bool | None) -> None:
    assert stripe_live_mode(key) is expected


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("sk_live_51abc", PaymentProviderMode.LIVE),
        ("rk_live_51abc", PaymentProviderMode.LIVE),
        ("sk_test_51abc", PaymentProviderMode.TEST),
        ("rk_test_51abc", PaymentProviderMode.TEST),
        (None, PaymentProviderMode.NOT_CONFIGURED),
        ("pk_live_51abc", PaymentProviderMode.NOT_CONFIGURED),
        ("whsec_51abc", PaymentProviderMode.NOT_CONFIGURED),
    ],
)
def test_the_configured_stripe_key_gives_stripes_mode(
    key: str | None, expected: PaymentProviderMode
) -> None:
    environment: dict[str, str] = {"APP_ENV": "test"}
    if key is not None:
        environment["STRIPE_SECRET_KEY"] = key

    modes = payment_live_modes(assemble_app_settings(environment))

    assert modes.stripe_mode() is expected
    assert key is None or key not in modes.model_dump_json()


def test_flitt_mode_follows_its_merchant() -> None:
    assert flitt_live_mode("1549901") is False
    assert flitt_live_mode("1700000") is True
    assert flitt_live_mode(" ") is None
