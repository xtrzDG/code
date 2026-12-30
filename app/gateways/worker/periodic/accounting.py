from app.contracts.jobs import PeriodicJobOperator
from app.gateways.worker.background_worker import PeriodicJobSpec
from app.schemas.typings.platform.constrained_integers import JobIntervalSeconds
from app.schemas.typings.platform.constrained_strings import JobName

MAINTAIN_DOCUMENTS_JOB: JobName = JobName("maintain_accounting_documents")
MAINTAIN_DOCUMENTS_INTERVAL: JobIntervalSeconds = JobIntervalSeconds(86_400)


def maintain_documents_job(operator: PeriodicJobOperator) -> PeriodicJobSpec:
    return PeriodicJobSpec(
        name=MAINTAIN_DOCUMENTS_JOB,
        interval_seconds=MAINTAIN_DOCUMENTS_INTERVAL,
        operator=operator,
    )
