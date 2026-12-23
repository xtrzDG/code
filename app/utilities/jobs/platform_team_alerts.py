"""
Queuing a message to the platform team: one `send_platform_alert` job per
recipient of PLATFORM_ALERT_TELEGRAM_CHAT_IDS and PLATFORM_ALERT_EMAILS
(or of PLATFORM_ALERT_EMAILS only), in the alerts' lane, one recipient's
messages in order.
"""

import hashlib
import logging

from app.contracts.jobs import JobQueueFacilitatorContract
from app.schemas.configurations.platform_alert_settings import PlatformAlertSettings
from app.schemas.constants.handoffs import ManagerContactChannel
from app.schemas.dto.platform_alerts import PlatformAlertDelivery
from app.schemas.exceptions.base_exception import ApplicationError
from app.schemas.typings.handoffs.strings import ManagerContactAddress
from app.schemas.typings.monitoring.strings import PlatformAlertMessage
from app.schemas.typings.platform.constrained_integers import ProcessedItemCount
from app.schemas.typings.platform.constrained_strings import JobName, JobSerialKey
from app.schemas.typings.platform.strings import JobPayloadJson
from app.utilities.jobs.platform_alert_lane import platform_alert_lane

logger: logging.Logger = logging.getLogger(__name__)
# The platform alerts' job (`SendPlatformAlertUseCase`): one message to
# one recipient of the team, retried with backoff by the job queue.
SEND_PLATFORM_ALERT_JOB: JobName = JobName("send_platform_alert")


def queue_team_message(
    job_queue: JobQueueFacilitatorContract,
    alert_settings: PlatformAlertSettings,
    message: PlatformAlertMessage,
) -> None:
    """
    Queue the message for every team recipient. Never raises: a recipient
    whose job could not be queued is logged (by channel only) and the
    others still get it.
    """

    queue_to_recipients(job_queue, team_recipients(alert_settings), message)


def queue_team_emails(
    job_queue: JobQueueFacilitatorContract,
    alert_settings: PlatformAlertSettings,
    message: PlatformAlertMessage,
) -> ProcessedItemCount:
    """
    Queue the message for the team's e-mail recipients only (never raises);
    how many were queued (0 without PLATFORM_ALERT_EMAILS).
    """

    return queue_to_recipients(
        job_queue,
        [(ManagerContactChannel.EMAIL, str(email)) for email in alert_settings.emails],
        message,
    )


def queue_to_recipients(
    job_queue: JobQueueFacilitatorContract,
    recipients: list[tuple[ManagerContactChannel, str]],
    message: PlatformAlertMessage,
) -> ProcessedItemCount:
    """Queue the message for each recipient; how many were queued."""

    queued: int = 0
    for channel, address in recipients:
        try:
            job_queue.enqueue(
                SEND_PLATFORM_ALERT_JOB,
                JobPayloadJson(
                    PlatformAlertDelivery(
                        channel=channel,
                        address=ManagerContactAddress(address),
                        text=message,
                    ).model_dump_json()
                ),
                None,
                lane=platform_alert_lane(),
                serial_key=team_serial_key(channel, address),
            )
        except ApplicationError:
            logger.exception("A team message by %s was not queued.", channel.value)
        else:
            queued += 1

    return ProcessedItemCount(queued)


def team_recipients(
    alert_settings: PlatformAlertSettings,
) -> list[tuple[ManagerContactChannel, str]]:
    return [
        (ManagerContactChannel.TELEGRAM, str(chat_id))
        for chat_id in alert_settings.telegram_chat_ids
    ] + [(ManagerContactChannel.EMAIL, str(email)) for email in alert_settings.emails]


def team_serial_key(channel: ManagerContactChannel, address: str) -> JobSerialKey:
    """
    The same serial key as the platform alerts' (a digest of the address,
    not it), so one recipient's alerts and notices go out in order.
    """

    digest: str = hashlib.sha256(f"{channel.value}:{address}".encode()).hexdigest()
    return JobSerialKey(f"platform_alert:{digest[:16]}")
