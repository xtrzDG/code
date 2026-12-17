from app.contracts.facilitators import ManagerNotificationFacilitatorContract
from app.contracts.jobs import JobQueueFacilitatorContract
from app.contracts.localization_utilities import LocalizedTextResolverContract
from app.contracts.spend_guard import SpendLimitNoticeFacilitatorContract
from app.schemas.configurations.platform_alert_settings import PlatformAlertSettings
from app.schemas.domain.businesses import ManagerContact
from app.schemas.dto.deliveries import StaffNotification
from app.schemas.dto.spend_guard import SpendLimitPassing
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.monitoring.strings import PlatformAlertMessage
from app.utilities.jobs.platform_team_alerts import queue_team_message
from app.utilities.spend.spend_notice_texts import (
    MONTHLY_HARD_LIMIT_OWNER_NOTICE,
    MONTHLY_HARD_LIMIT_TEAM_NOTICE,
    OWNER_NOTICES,
    TEAM_NOTICES,
    fill_notice,
)


class SpendLimitNoticeFacilitator(SpendLimitNoticeFacilitatorContract):
    """
    Tells a business's owners and the platform team, once, that it passed a
    daily spend limit: each owner through the staff outbox (their sign-in
    e-mail or phone, in their language), the team as `send_platform_alert`
    jobs to the platform alert recipients (PLATFORM_ALERT_*), in the
    alerts' lane. Queuing never raises: a failure is logged and the turn
    goes on.
    """

    def __init__(
        self,
        manager_notifier: ManagerNotificationFacilitatorContract,
        job_queue: JobQueueFacilitatorContract,
        localized_text_resolver: LocalizedTextResolverContract,
        alert_settings: PlatformAlertSettings,
    ) -> None:
        self._manager_notifier: ManagerNotificationFacilitatorContract = (
            manager_notifier
        )
        self._job_queue: JobQueueFacilitatorContract = job_queue
        self._resolver: LocalizedTextResolverContract = localized_text_resolver
        self._alert_settings: PlatformAlertSettings = alert_settings

    def announce(
        self, passing: SpendLimitPassing, owners: list[ManagerContact]
    ) -> None:
        owner_notice = (
            MONTHLY_HARD_LIMIT_OWNER_NOTICE
            if passing.is_monthly
            else OWNER_NOTICES.get(passing.level)
        )
        if owner_notice is not None:
            for owner in owners:
                text = MessageText(
                    fill_notice(
                        str(self._resolver.resolve(owner_notice, owner.language)),
                        passing,
                    )
                )
                self._manager_notifier.notify(
                    StaffNotification(
                        business_id=passing.business.id, contact=owner, text=text
                    )
                )

        team_notice = (
            MONTHLY_HARD_LIMIT_TEAM_NOTICE
            if passing.is_monthly
            else TEAM_NOTICES.get(passing.level)
        )
        if team_notice is None:
            return

        queue_team_message(
            self._job_queue,
            self._alert_settings,
            PlatformAlertMessage(fill_notice(team_notice, passing)),
        )
