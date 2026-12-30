from typed_time_provider import Microseconds, Seconds, WallClock

from app.contracts.repositories.analytics_repositories import (
    WebVitalSampleRepoContract,
)
from app.contracts.repositories.compliance_repositories import AuditLogRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.dto.jobs import JobReport, JobTick
from app.schemas.typings.compliance.strings import AuditEntityName
from app.use_cases.telemetry.retention_purge import purge_older_rows

WEB_VITAL_RETENTION_SECONDS: int = 90 * 24 * 60 * 60
WEB_VITAL_ENTITY: AuditEntityName = AuditEntityName("web_vital_sample")


class PurgeWebVitalsUseCase(UseCaseContract[JobTick, JobReport]):
    """
    Daily retention job: delete the cabinet's Web Vital samples older than
    90 days (indexed, in small batches). A purge that removed samples is
    audited as RETENTION_PURGE without an actor or business (the samples
    name the person who reported them). Running it twice is harmless.
    """

    def __init__(
        self,
        web_vital_sample_repo: WebVitalSampleRepoContract,
        audit_log_repo: AuditLogRepoContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._web_vital_sample_repo: WebVitalSampleRepoContract = web_vital_sample_repo
        self._audit_log_repo: AuditLogRepoContract = audit_log_repo
        self._wall_clock: WallClock[Microseconds] = wall_clock

    def run(self, input_data: JobTick) -> JobReport:
        del input_data
        return purge_older_rows(
            self._web_vital_sample_repo.delete_recorded_before,
            self._audit_log_repo,
            self._wall_clock,
            Seconds(WEB_VITAL_RETENTION_SECONDS),
            WEB_VITAL_ENTITY,
        )
