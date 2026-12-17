"""
The founder's daily outreach summary: due once a day from 08:00 in New
York (its period is that local day, whatever the clocks do), covering the
24 hours up to that 08:00, written as one e-mail whose subject is easy to
search ("Assistant Workshop: сводка за <date>") and queued to the
PLATFORM_ALERT_EMAILS addresses only, never to the Telegram chats.
"""

import json
from datetime import UTC, date, datetime

import pytest
from typed_time_provider import Microseconds

from app.facilitators.outreach.outreach_notice_facilitator import (
    OutreachNoticeFacilitator,
)
from app.gateways.worker.periodic.growth_analytics import (
    SEND_OUTREACH_SUMMARY_JOB,
    send_outreach_summary_job,
)
from app.schemas.configurations.platform_alert_settings import PlatformAlertSettings
from app.schemas.constants.billing import InvoiceStatus
from app.schemas.constants.payments import PaymentProviderMode
from app.schemas.dto.analytics.campaign_visit_counts import CampaignVisitTally
from app.schemas.dto.analytics.outreach_view import (
    OutreachPaymentView,
    OutreachSignupView,
)
from app.schemas.dto.billing import Money
from app.schemas.dto.jobs import JobReport, JobTick
from app.schemas.dto.outreach_notices import OutreachDailySummary
from app.schemas.typings.analytics.constrained_integers import CampaignVisitCount
from app.schemas.typings.analytics.constrained_strings import (
    ReferralCode,
    UtmSource,
)
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.billing.prefixed_id import InvoiceId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.businesses.strings import BusinessName
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.monitoring.constrained_strings import AlertChatId
from app.schemas.typings.platform.constrained_strings import CabinetBaseUrl
from app.schemas.typings.users.constrained_strings import EmailAddress
from app.schemas.typings.users.prefixed_id import UserId
from app.utilities.jobs.periodic_runs import daily_start_period_key
from app.utilities.outreach.outreach_summary_schedule import (
    OUTREACH_SUMMARY_START,
    summary_window,
)
from app.utilities.outreach.outreach_summary_texts import compose_daily_summary
from tests.billing.payment_job_queue import RecordingJobQueue

HOUR: int = 60 * 60 * 1_000_000


def utc(year: int, month: int, day: int, hour: int, minute: int = 0) -> Microseconds:
    moment = datetime(year, month, day, hour, minute, tzinfo=UTC)
    return Microseconds(int(moment.timestamp()) * 1_000_000)


class NoOperator:
    def operate(self, input_data: JobTick) -> JobReport:
        return JobReport()


def test_the_summary_is_due_from_eight_in_new_york() -> None:
    spec = send_outreach_summary_job(NoOperator())

    # 2026-12-17: New York is UTC-5, so 08:00 there is 13:00 UTC.
    assert str(spec.period_key(utc(2026, 12, 17, 12, 59))) == "2026-12-16"
    assert str(spec.period_key(utc(2026, 12, 17, 13, 0))) == "2026-12-17"
    assert str(spec.period_key(utc(2026, 12, 18, 4, 0))) == "2026-12-17"
    # In summer New York is UTC-4: 08:00 there is 12:00 UTC.
    assert str(spec.period_key(utc(2026, 7, 1, 11, 59))) == "2026-06-30"
    assert str(spec.period_key(utc(2026, 7, 1, 12, 0))) == "2026-07-01"
    assert spec.name == SEND_OUTREACH_SUMMARY_JOB


def test_the_summary_covers_the_day_up_to_eight() -> None:
    start, end = summary_window(utc(2026, 12, 17, 20, 30))

    assert (start, end) == (utc(2026, 12, 16, 13, 0), utc(2026, 12, 17, 13, 0))
    # A late run (the workers were down) still covers the same day.
    assert summary_window(utc(2026, 12, 18, 12, 59)) == (start, end)
    # The night the clocks spring forward (2026-03-08) the day has 23 hours.
    spring_start, spring_end = summary_window(utc(2026, 3, 8, 12, 0))
    assert int(spring_end) - int(spring_start) == 23 * HOUR
    assert daily_start_period_key(OUTREACH_SUMMARY_START, spring_end) == "2026-03-08"


def summary() -> OutreachDailySummary:
    start, end = summary_window(utc(2026, 12, 17, 13, 5))
    return OutreachDailySummary(
        time_zone=OUTREACH_SUMMARY_START.time_zone,
        window_start=start,
        window_end=end,
        stripe_mode=PaymentProviderMode.TEST,
        visits=[
            CampaignVisitTally(count=CampaignVisitCount(1)),
            CampaignVisitTally(
                referral_code=ReferralCode("hotel-tbilisi-7"),
                count=CampaignVisitCount(3),
            ),
        ],
        signups=[
            OutreachSignupView(
                user_id=UserId(),
                signed_up_at=start,
                email=EmailAddress("owner@hotel.example"),
                business_names=[BusinessName("Hotel Rustaveli")],
                referral_code=ReferralCode("hotel-tbilisi-7"),
                utm_source=UtmSource("cold-email"),
            ),
            OutreachSignupView(user_id=UserId(), signed_up_at=start),
        ],
        payments=[
            OutreachPaymentView(
                invoice_id=InvoiceId(),
                business_id=BusinessId(),
                business_name=BusinessName("Hotel Rustaveli"),
                paid_at=start,
                amount=Money(
                    amount_minor=MoneyAmountMinor(4900),
                    currency_code=CurrencyCode("USD"),
                ),
                status=InvoiceStatus.PAID,
                is_live_mode=False,
            )
        ],
    )


def test_the_summary_reads_as_one_searchable_email() -> None:
    text = str(
        compose_daily_summary(summary(), CabinetBaseUrl("https://cabinet.example.com/"))
    )
    lines = text.split("\n")

    assert lines[0] == "Assistant Workshop: сводка за 2026-12-17"
    assert lines[1] == (
        "Период: 2026-12-16 08:00 – 2026-12-17 08:00 (America/New_York)"
    )
    assert "Stripe сейчас: TEST (тестовый режим, без реальных денег)" in lines
    visits = lines.index("Визиты по ссылкам: 4")
    assert lines[visits + 1 : visits + 3] == [
        "  hotel-tbilisi-7: 3",
        "  без ref (только utm): 1",
    ]
    assert "Регистрации: 2" in lines
    assert (
        "  owner@hotel.example — ref hotel-tbilisi-7 (utm: cold-email / -)"
        " — бизнес: Hotel Rustaveli"
    ) in lines
    assert "  - — без ref" in lines
    assert "Оплаты: 1" in lines
    assert any(
        line.startswith("  Hotel Rustaveli — ") and line.endswith(" — TEST")
        for line in lines
    )
    assert lines[-1] == "Страница: https://cabinet.example.com/admin/outreach"


def test_an_empty_day_still_says_so() -> None:
    empty = summary().model_copy(update={"visits": [], "signups": [], "payments": []})

    text = str(compose_daily_summary(empty, None))

    assert "Визиты по ссылкам: 0" in text
    assert "Регистрации: 0" in text
    assert "Оплаты: 0" in text
    assert "Страница:" not in text


def test_the_summary_goes_to_the_alert_emails_only(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("INFO")
    queue = RecordingJobQueue()
    settings = PlatformAlertSettings(
        telegram_chat_ids=[AlertChatId("-1001234567890")],
        emails=[
            EmailAddress("website@getassistantworkshop.com"),
            EmailAddress("founder@getassistantworkshop.com"),
        ],
    )

    queued = OutreachNoticeFacilitator(queue, settings, None).send_daily_summary(
        summary()
    )

    assert int(queued) == 2
    assert "queued for 2 of 2 e-mail recipients" in caplog.text
    assert "@" not in caplog.text
    deliveries = [json.loads(str(job.payload)) for job in queue.jobs]
    assert [(d["channel"], d["address"]) for d in deliveries] == [
        ("email", "website@getassistantworkshop.com"),
        ("email", "founder@getassistantworkshop.com"),
    ]
    assert {job.name for job in queue.jobs} == {"send_platform_alert"}
    assert all(d["text"].startswith("Assistant Workshop: сводка") for d in deliveries)


def test_without_alert_emails_nothing_is_queued_and_the_log_says_so(
    caplog: pytest.LogCaptureFixture,
) -> None:
    queue = RecordingJobQueue()
    settings = PlatformAlertSettings(telegram_chat_ids=[AlertChatId("-100123")])

    queued = OutreachNoticeFacilitator(queue, settings, None).send_daily_summary(
        summary()
    )

    assert int(queued) == 0
    assert queue.jobs == []
    assert "not sent: PLATFORM_ALERT_EMAILS is empty" in caplog.text


def test_a_day_is_a_local_new_york_day() -> None:
    assert date.fromisoformat(
        str(daily_start_period_key(OUTREACH_SUMMARY_START, utc(2027, 1, 1, 13, 0)))
    ) == date(2027, 1, 1)
