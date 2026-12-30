"""The daily purge of the platform's analytics rows past their retention."""

import logging
from collections.abc import Callable

from typed_time_provider import Microseconds, Seconds, WallClock

from app.contracts.repositories.compliance_repositories import AuditLogRepoContract
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.compliance import AuditLogEntryDocument
from app.schemas.dto.jobs import JobReport
from app.schemas.typings.compliance.strings import AuditEntityName
from app.schemas.typings.platform.constrained_integers import ProcessedItemCount
from app.schemas.typings.storage.constrained_integers import DocumentCount

LOGGER: logging.Logger = logging.getLogger(__name__)
SECONDS_PER_DAY: int = 24 * 60 * 60


def purge_older_rows(
    delete_recorded_before: Callable[[Microseconds], DocumentCount],
    audit_log_repo: AuditLogRepoContract,
    wall_clock: WallClock[Microseconds],
    retention: Seconds,
    entity: AuditEntityName,
) -> JobReport:
    """
    Delete the rows recorded more than `retention` ago (indexed, in
    small batches); a purge that removed rows is audited as RETENTION_PURGE
    of `entity`, without an actor or business. Running it twice is harmless.
    """

    now: Microseconds = wall_clock.now_unix()
    purged: DocumentCount = delete_recorded_before(
        wall_clock.now_unix_with_delta(Seconds(-int(retention)))
    )
    LOGGER.info(
        "Purged %d %s rows older than %d days",
        int(purged),
        entity,
        int(retention) // SECONDS_PER_DAY,
    )
    if int(purged) > 0:
        audit_log_repo.append(
            AuditLogEntryDocument(
                action=AuditAction.RETENTION_PURGE,
                entity=entity,
                created_at=now,
                updated_at=now,
            )
        )

    return JobReport(processed_count=ProcessedItemCount(int(purged)))
