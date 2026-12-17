"""
The growth analytics' part of the worker's periodic jobs: Web Vitals and
the public site's campaign visits kept 90 days, missing product events
derived from the stored records, the founder's daily outreach summary
e-mail. `periodic_jobs.py` places them in the worker's list.
"""

from dependency_injector.providers import Factory

from app.containers.operators.operators_container import OperatorsContainer
from app.gateways.worker.background_worker import PeriodicJobSpec
from app.gateways.worker.periodic.growth_analytics import (
    purge_campaign_visits_job,
    purge_web_vitals_job,
    reconcile_product_events_job,
    send_outreach_summary_job,
)


def growth_analytics_job_specs(
    operators: OperatorsContainer,
) -> tuple[Factory[PeriodicJobSpec], ...]:
    """The growth analytics' daily jobs, each run by its operator."""

    analytics = operators.analytics
    return (
        Factory(purge_web_vitals_job, operator=analytics.purge_web_vitals_operator),
        Factory(
            purge_campaign_visits_job,
            operator=analytics.purge_campaign_visits_operator,
        ),
        Factory(
            reconcile_product_events_job,
            operator=analytics.reconcile_product_events_operator,
        ),
        Factory(
            send_outreach_summary_job,
            operator=analytics.send_outreach_summary_operator,
        ),
    )
