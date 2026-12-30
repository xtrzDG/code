from dependency_injector.providers import Singleton

from app.containers.config import ConfigContainer
from app.containers.facilitators import FacilitatorsContainer
from app.facilitators.outreach.outreach_notice_facilitator import (
    OutreachNoticeFacilitator,
)


def outreach_notice_singleton(
    config: ConfigContainer, facilitators: FacilitatorsContainer
) -> Singleton[OutreachNoticeFacilitator]:
    """
    The team's notices of new sign-ups (the payments context builds its own
    for payments, `PaymentUseCaseFactories.outreach_notices`), queued to the
    platform alert recipients.
    """

    return Singleton(
        OutreachNoticeFacilitator,
        job_queue=facilitators.job_queue_facilitator,
        alert_settings=config.app_settings.provided.platform_alerts,
        cabinet_base_url=config.app_settings.provided.cabinet_base_url,
    )
