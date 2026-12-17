"""
POST /v1/site/campaign-visits and GET /v1/admin/outreach over the real
API: the cabinet's proxy reports a public page opened by a campaign link
(no token, no cookie), at most 30 a minute per network; the founder sees
the visits per `ref` code, the newest visits and the new owners with the
code they signed up by; visits leave after 90 days.
"""

import json
from typing import Any

from app.gateways.worker.periodic.growth_analytics import PURGE_CAMPAIGN_VISITS_JOB
from app.schemas.dto.job_queue import QueuedJobPageQuery
from app.schemas.dto.jobs import JobTick
from app.schemas.typings.platform.constrained_integers import PageSize
from app.schemas.typings.platform.constrained_strings import JobName
from tests.analytics.test_admin_metrics_api import admin_headers, sign_up
from tests.e2e.harness import Workshop, bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import GEORGIAN_OWNER_PHONE

VISITS: str = "/v1/site/campaign-visits"
OUTREACH: str = "/v1/admin/outreach"
VISIT: dict[str, Any] = {
    "path": "/en",
    "referral_code": "hotel-tbilisi-7",
    "utm_source": "cold-email",
    "utm_medium": "email",
    "utm_campaign": "december",
    "referrer_host": "mail.google.com",
    "country_code": "GE",
    "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) Safari/605.1.15",
}
DAY_SECONDS: int = 24 * 60 * 60


def test_a_visit_is_kept_and_the_founder_sees_it_with_the_sign_up(
    workshop: Workshop,
) -> None:
    for visit in (
        VISIT,
        {**VISIT, "path": "/en/for/hotel", "country_code": "DE"},
        {**VISIT, "country_code": "GE"},
        {"path": "/ru", "utm_source": "newsletter"},
    ):
        sent = workshop.client.post(VISITS, json=visit)
        assert sent.status_code == 202, sent.text
        assert sent.json()["id"].startswith("campaign_visit")
        workshop.clock.advance(60)
    token, session = sign_up(
        workshop,
        GEORGIAN_OWNER_PHONE,
        {"referral_code": "hotel-tbilisi-7", "utm_source": "cold-email"},
    )
    created = workshop.client.post(
        "/v1/assistants",
        json={"name": "Hotel Rustaveli", "niche_key": "restaurant"},
        headers=bearer(token),
    )
    assert created.status_code == 201, created.text

    owner = workshop.client.get(OUTREACH, headers=bearer(token))
    assert owner.status_code == 403, owner.text
    page = workshop.client.get(OUTREACH, headers=admin_headers(workshop))

    assert page.status_code == 200, page.text
    view: dict[str, Any] = page.json()
    assert view["stripe_mode"] == "not_configured"
    assert [
        (row["referral_code"], row["visits_7_days"], row["visits_30_days"])
        for row in view["referrals"]
    ] == [("hotel-tbilisi-7", 3, 3), (None, 1, 1)]
    assert view["referrals"][0]["countries"] == ["GE", "DE"]
    newest = view["latest"][0]
    assert (newest["path"], newest["utm_source"], newest["referral_code"]) == (
        "/ru",
        "newsletter",
        None,
    )
    assert view["latest"][-1]["referrer_host"] == "mail.google.com"
    (signup,) = [
        row for row in view["owners"] if row["user_id"] == session["user"]["id"]
    ]
    assert signup["referral_code"] == "hotel-tbilisi-7"
    assert signup["utm_source"] == "cold-email"
    assert signup["phone_number"] == "+995555123456"
    assert signup["business_names"] == ["Hotel Rustaveli"]
    assert view["payments"] == []


def test_a_visit_needs_a_campaign_and_valid_values(workshop: Workshop) -> None:
    refused_bodies: list[dict[str, Any]] = [
        {"path": "/en"},
        {**VISIT, "path": "https://evil.example/en"},
        {**VISIT, "referral_code": "has spaces"},
        {**VISIT, "country_code": "ge"},
        {**VISIT, "referrer_host": "https://mail.google.com/x"},
        {**VISIT, "user_agent": "x" * 301},
        {**VISIT, "ip_address": "203.0.113.9"},
    ]
    for body in refused_bodies:
        refused = workshop.client.post(VISITS, json=body)
        assert refused.status_code == 422, (body, refused.text)


def test_thirty_visits_a_minute_per_network_then_429(workshop: Workshop) -> None:
    for _ in range(30):
        assert workshop.client.post(VISITS, json=VISIT).status_code == 202

    refused = workshop.client.post(VISITS, json=VISIT)

    assert refused.status_code == 429, refused.text
    retry_after = int(refused.headers["Retry-After"])
    assert 0 < retry_after <= 120
    workshop.clock.advance(retry_after)
    assert workshop.client.post(VISITS, json=VISIT).status_code == 202


def test_visits_leave_after_ninety_days(workshop: Workshop) -> None:
    assert workshop.client.post(VISITS, json=VISIT).status_code == 202
    workshop.clock.advance(80 * DAY_SECONDS)
    assert workshop.client.post(VISITS, json=VISIT).status_code == 202
    workshop.clock.advance(11 * DAY_SECONDS)
    purge = workshop.container.operators.analytics.purge_campaign_visits_operator()

    report = purge.operate(
        JobTick(
            job_name=PURGE_CAMPAIGN_VISITS_JOB,
            scheduled_at=workshop.clock.wall_clock.now_unix(),
        )
    )

    assert int(report.processed_count) == 1
    page = workshop.client.get(OUTREACH, headers=admin_headers(workshop))
    assert [row["visits_30_days"] for row in page.json()["referrals"]] == [1]


def test_the_team_hears_of_each_new_account() -> None:
    workshop = start_workshop(
        {**E2E_ENVIRONMENT, "PLATFORM_ALERT_EMAILS": "website@getassistantworkshop.com"}
    )
    with workshop.client:
        sign_up(workshop, GEORGIAN_OWNER_PHONE, {"referral_code": "hotel-tbilisi-7"})
        workshop.clock.advance(60)
        sign_up(workshop, GEORGIAN_OWNER_PHONE, None)
        admin_headers(workshop)  # A platform admin's first sign-in is no sign-up.
        storage = workshop.container.utilities.storage_scope()
        with storage.platform_wide():
            jobs = workshop.container.repositories.queued_job_repo().list_page(
                QueuedJobPageQuery(
                    name=JobName("send_platform_alert"), page_size=PageSize(10)
                )
            )

    (job,) = jobs
    delivery = json.loads(str(job.payload))
    assert delivery["address"] == "website@getassistantworkshop.com"
    assert "NEW SIGN-UP" in delivery["text"]
    assert "+995555123456" in delivery["text"]
    assert "Ref: hotel-tbilisi-7" in delivery["text"]


def test_the_page_tells_stripes_mode_never_its_key() -> None:
    key = "sk_test_51OutreachSecretValue0123456789"  # gitleaks:allow
    workshop = start_workshop({**E2E_ENVIRONMENT, "STRIPE_SECRET_KEY": key})
    with workshop.client:
        page = workshop.client.get(OUTREACH, headers=admin_headers(workshop))

    assert page.status_code == 200, page.text
    assert page.json()["stripe_mode"] == "test"
    assert "sk_test" not in page.text
    assert "OutreachSecretValue" not in page.text
