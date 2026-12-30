from typed_time_provider import Microseconds, Seconds, WallClock

from app.contracts.repositories.analytics_repositories import (
    CampaignVisitRepoContract,
)
from app.contracts.repositories.compliance_repositories import AuditLogRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.dto.jobs import JobReport, JobTick
from app.schemas.typings.compliance.strings import AuditEntityName
from app.use_cases.telemetry.retention_purge import purge_older_rows

CAMPAIGN_VISIT_RETENTION_SECONDS: int = 90 * 24 * 60 * 60
CAMPAIGN_VISIT_ENTITY: AuditEntityName = AuditEntityName("campaign_visit")


class PurgeCampaignVisitsUseCase(UseCaseContract[JobTick, JobReport]):
    """
    Daily retention job (`purge_campaign_visits`): delete the public site's
    campaign visits older than 90 days (indexed, in small batches), audited
    as RETENTION_PURGE when it removed any. Running it twice is harmless.
    """

    def __init__(
        self,
        campaign_visit_repo: CampaignVisitRepoContract,
        audit_log_repo: AuditLogRepoContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._campaign_visit_repo: CampaignVisitRepoContract = campaign_visit_repo
        self._audit_log_repo: AuditLogRepoContract = audit_log_repo
        self._wall_clock: WallClock[Microseconds] = wall_clock

    def run(self, input_data: JobTick) -> JobReport:
        del input_data
        return purge_older_rows(
            self._campaign_visit_repo.delete_recorded_before,
            self._audit_log_repo,
            self._wall_clock,
            Seconds(CAMPAIGN_VISIT_RETENTION_SECONDS),
            CAMPAIGN_VISIT_ENTITY,
        )
