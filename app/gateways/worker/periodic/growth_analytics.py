"""
The growth analytics' daily jobs of the background worker: the purges of
Web Vital samples (`PurgeWebVitalsUseCase`) and of the public site's
campaign visits (`PurgeCampaignVisitsUseCase`) older than 90 days, and the
reconciliation of product events with the stored records
(`ReconcileProductEventsUseCase`), each once a day across workers; and the
founder's outreach summary e-mail (`SendOutreachSummaryUseCase`), once a
day from 08:00 in New York.
"""

from app.contracts.jobs import PeriodicJobOperator
from app.gateways.worker.background_worker import PeriodicJobSpec
from app.schemas.typings.platform.constrained_integers import JobIntervalSeconds
from app.schemas.typings.platform.constrained_strings import JobName
from app.utilities.outreach.outreach_summary_schedule import OUTREACH_SUMMARY_START

PURGE_WEB_VITALS_JOB: JobName = JobName("purge_web_vitals")
PURGE_CAMPAIGN_VISITS_JOB: JobName = JobName("purge_campaign_visits")
RECONCILE_PRODUCT_EVENTS_JOB: JobName = JobName("reconcile_product_events")
SEND_OUTREACH_SUMMARY_JOB: JobName = JobName("send_outreach_summary")
GROWTH_ANALYTICS_INTERVAL: JobIntervalSeconds = JobIntervalSeconds(24 * 60 * 60)


def purge_web_vitals_job(operator: PeriodicJobOperator) -> PeriodicJobSpec:
    """The periodic job spec that runs the Web Vitals purge once a day."""

    return PeriodicJobSpec(
        name=PURGE_WEB_VITALS_JOB,
        interval_seconds=GROWTH_ANALYTICS_INTERVAL,
        operator=operator,
    )


def purge_campaign_visits_job(operator: PeriodicJobOperator) -> PeriodicJobSpec:
    """The periodic job spec that runs the campaign visits' purge once a day."""

    return PeriodicJobSpec(
        name=PURGE_CAMPAIGN_VISITS_JOB,
        interval_seconds=GROWTH_ANALYTICS_INTERVAL,
        operator=operator,
    )


def reconcile_product_events_job(operator: PeriodicJobOperator) -> PeriodicJobSpec:
    """The periodic job spec that reconciles the product events once a day."""

    return PeriodicJobSpec(
        name=RECONCILE_PRODUCT_EVENTS_JOB,
        interval_seconds=GROWTH_ANALYTICS_INTERVAL,
        operator=operator,
    )


def send_outreach_summary_job(operator: PeriodicJobOperator) -> PeriodicJobSpec:
    """
    The periodic job spec of the daily outreach summary: due each day from
    08:00 in New York (as soon as a worker is up after it), once across
    workers.
    """

    return PeriodicJobSpec(
        name=SEND_OUTREACH_SUMMARY_JOB,
        interval_seconds=GROWTH_ANALYTICS_INTERVAL,
        operator=operator,
        daily_start=OUTREACH_SUMMARY_START,
    )
