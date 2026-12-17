"""
The daily outreach summary over the real worker operator: the campaign
visits and sign-ups of the 24 hours up to 08:00 in New York reach the
PLATFORM_ALERT_EMAILS address as one `send_platform_alert` job, with
Stripe's mode and never its key, a visitor's browser or a visit after
08:00 (that one waits for tomorrow's summary).
"""

import json
from datetime import timedelta
from typing import Any

from typed_time_provider import Microseconds

from app.gateways.worker.periodic.growth_analytics import SEND_OUTREACH_SUMMARY_JOB
from app.schemas.dto.job_queue import QueuedJobPageQuery
from app.schemas.dto.jobs import JobTick
from app.schemas.typings.platform.constrained_integers import PageSize
from app.schemas.typings.platform.constrained_strings import JobName
from app.utilities.jobs.periodic_runs import daily_start_day, daily_start_moment
from app.utilities.outreach.outreach_summary_schedule import OUTREACH_SUMMARY_START
from tests.analytics.test_admin_metrics_api import sign_up
from tests.analytics.test_campaign_visits_api import VISIT, VISITS
from tests.e2e.harness import Workshop, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import GEORGIAN_OWNER_PHONE

FOUNDER: str = "website@getassistantworkshop.com"
STRIPE_KEY: str = "sk_test_51SummarySecretValue0123456789"  # gitleaks:allow


def next_summary_time(workshop: Workshop) -> Microseconds:
    """One minute past the next 08:00 in New York."""

    now = workshop.clock.wall_clock.now_unix()
    day = daily_start_day(OUTREACH_SUMMARY_START, now) + timedelta(days=1)
    return Microseconds(
        int(daily_start_moment(OUTREACH_SUMMARY_START, day)) + 60_000_000
    )


def queued_summaries(workshop: Workshop) -> list[dict[str, Any]]:
    storage = workshop.container.utilities.storage_scope()
    with storage.platform_wide():
        jobs = workshop.container.repositories.queued_job_repo().list_page(
            QueuedJobPageQuery(
                name=JobName("send_platform_alert"), page_size=PageSize(20)
            )
        )
    deliveries = [json.loads(str(job.payload)) for job in jobs]
    return [d for d in deliveries if d["text"].startswith("Assistant Workshop:")]


def test_the_founder_gets_the_days_outreach_by_email() -> None:
    workshop = start_workshop(
        {
            **E2E_ENVIRONMENT,
            "PLATFORM_ALERT_EMAILS": FOUNDER,
            "STRIPE_SECRET_KEY": STRIPE_KEY,
        }
    )
    with workshop.client:
        for visit in (VISIT, VISIT, {"path": "/ru", "utm_source": "newsletter"}):
            assert workshop.client.post(VISITS, json=visit).status_code == 202
            workshop.clock.advance(60)
        sign_up(workshop, GEORGIAN_OWNER_PHONE, {"referral_code": "hotel-tbilisi-7"})
        tick = next_summary_time(workshop)
        workshop.clock.advance(
            (int(tick) - int(workshop.clock.wall_clock.now_unix())) // 1_000_000
        )
        # After 08:00: tomorrow's summary.
        late = {**VISIT, "referral_code": "after-eight"}
        assert workshop.client.post(VISITS, json=late).status_code == 202
        operator = (
            workshop.container.operators.analytics.send_outreach_summary_operator()
        )

        report = operator.operate(
            JobTick(job_name=SEND_OUTREACH_SUMMARY_JOB, scheduled_at=tick)
        )
        (summary,) = queued_summaries(workshop)

    assert int(report.processed_count) == 1
    assert (summary["channel"], summary["address"]) == ("email", FOUNDER)
    text: str = summary["text"]
    assert text.startswith("Assistant Workshop: сводка за 2026-10-05\n")
    assert "Период: 2026-10-04 08:00 – 2026-10-05 08:00 (America/New_York)" in text
    assert "Stripe сейчас: TEST" in text
    assert "Визиты по ссылкам: 3" in text
    assert "  hotel-tbilisi-7: 2" in text
    assert "  без ref (только utm): 1" in text
    assert "after-eight" not in text
    assert "Регистрации: 1" in text
    assert "+995555123456 — ref hotel-tbilisi-7" in text
    assert "Оплаты: 0" in text
    for private in ("sk_test", "SummarySecretValue", "Mozilla", "mail.google.com"):
        assert private not in text


def test_without_alert_emails_the_run_reports_nothing_sent() -> None:
    workshop = start_workshop(E2E_ENVIRONMENT)
    with workshop.client:
        assert workshop.client.post(VISITS, json=VISIT).status_code == 202
        operator = (
            workshop.container.operators.analytics.send_outreach_summary_operator()
        )

        report = operator.operate(
            JobTick(
                job_name=SEND_OUTREACH_SUMMARY_JOB,
                scheduled_at=next_summary_time(workshop),
            )
        )

        assert queued_summaries(workshop) == []
    assert int(report.processed_count) == 0
