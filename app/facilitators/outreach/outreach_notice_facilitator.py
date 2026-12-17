import logging

from app.contracts.analytics import OutreachNoticeFacilitatorContract
from app.contracts.jobs import JobQueueFacilitatorContract
from app.schemas.configurations.platform_alert_settings import PlatformAlertSettings
from app.schemas.domain.users import UserDocument
from app.schemas.dto.outreach_notices import OutreachDailySummary, PaymentNotice
from app.schemas.exceptions.base_exception import ApplicationError
from app.schemas.typings.monitoring.strings import PlatformAlertMessage
from app.schemas.typings.platform.constrained_integers import ProcessedItemCount
from app.schemas.typings.platform.constrained_strings import CabinetBaseUrl
from app.utilities.jobs.platform_team_alerts import (
    queue_team_emails,
    queue_team_message,
)
from app.utilities.outreach.outreach_notice_texts import (
    compose_payment_notice,
    compose_signup_notice,
)
from app.utilities.outreach.outreach_summary_texts import compose_daily_summary

logger: logging.Logger = logging.getLogger(__name__)


class OutreachNoticeFacilitator(OutreachNoticeFacilitatorContract):
    """
    Tells the platform team of every new account and every payment a
    provider settled, as `send_platform_alert` jobs to the platform alert
    recipients (PLATFORM_ALERT_EMAILS and PLATFORM_ALERT_TELEGRAM_CHAT_IDS),
    in the alerts' lane: one notice per sign-up or payment, with no
    episodes or cooldown (those belong to the platform alerts' checks).
    Without recipients nothing is queued. Never raises: a notice that
    could not be composed or queued is logged and the sign-up or payment
    goes on. The daily outreach summary goes to the e-mail recipients only.
    """

    def __init__(
        self,
        job_queue: JobQueueFacilitatorContract,
        alert_settings: PlatformAlertSettings,
        cabinet_base_url: CabinetBaseUrl | None,
    ) -> None:
        self._job_queue: JobQueueFacilitatorContract = job_queue
        self._alert_settings: PlatformAlertSettings = alert_settings
        self._cabinet_base_url: CabinetBaseUrl | None = cabinet_base_url

    def announce_signup(self, user: UserDocument) -> None:
        try:
            self._queue(compose_signup_notice(user, self._cabinet_base_url))
        except ApplicationError:
            logger.exception("The sign-up notice of %s was not queued.", user.id)

    def announce_payment(self, notice: PaymentNotice) -> None:
        try:
            self._queue(compose_payment_notice(notice, self._cabinet_base_url))
        except ApplicationError:
            logger.exception(
                "The payment notice of %s was not queued.", notice.business_id
            )

    def send_daily_summary(self, summary: OutreachDailySummary) -> ProcessedItemCount:
        recipients: int = len(self._alert_settings.emails)
        if recipients == 0:
            logger.warning(
                "The daily outreach summary was not sent: PLATFORM_ALERT_EMAILS"
                " is empty."
            )
            return ProcessedItemCount(0)

        try:
            queued = queue_team_emails(
                self._job_queue,
                self._alert_settings,
                compose_daily_summary(summary, self._cabinet_base_url),
            )
        except ApplicationError:
            logger.exception("The daily outreach summary was not queued.")
            return ProcessedItemCount(0)

        logger.info(
            "The daily outreach summary was queued for %d of %d e-mail"
            " recipients (send_platform_alert).",
            int(queued),
            recipients,
        )
        return queued

    def _queue(self, message: PlatformAlertMessage) -> None:
        queue_team_message(self._job_queue, self._alert_settings, message)
