from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from typed_time_provider import Microseconds, Seconds

from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.schemas.constants.accounting import DecisionAction, DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.constants.monitoring import PlatformSignal
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.jobs import JobReport, JobTick
from app.schemas.dto.paging import KeysetPosition, KeysetSlice
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.platform.constrained_integers import (
    KeysetReadLimit,
    ProcessedItemCount,
)
from app.schemas.typings.platform.strings import ListItemKey
from app.use_cases.accounting.delete_accounting_document_use_case import erase
from app.use_cases.accounting.document_access import (
    DocumentAccess,
    attempt_expired,
    extraction_unavailable,
)
from app.use_cases.accounting.document_reminders import DocumentReminders
from app.use_cases.accounting.process_extraction import save_unavailable
from app.use_cases.accounting.workspace_summary import WEEK_US, document_summary
from app.use_cases.shared.business_walk import walk_businesses
from app.use_cases.shared.storage_transaction import in_unit_of_work


class MaintainAccountingDocumentsUseCase:
    def __init__(
        self,
        access: DocumentAccess,
        businesses: BusinessRepoContract,
        reminders: DocumentReminders,
    ) -> None:
        self._access = access
        self._businesses = businesses
        self._reminders = reminders

    def run(self, input_data: JobTick) -> JobReport:
        completed = 0
        failed = False
        for business in walk_businesses(self._businesses):
            changed, needs_retry = self._for_business(business)
            completed += changed
            failed |= needs_retry
        if failed:
            raise ExternalServiceError("Some document maintenance must be retried.")
        return JobReport(processed_count=ProcessedItemCount(completed))

    def _for_business(self, business: BusinessDocument) -> tuple[int, bool]:
        size = KeysetReadLimit(100)
        repo = self._access.repo
        with self._access.lock(business.id), in_unit_of_work(self._access.unit):
            if self._access.deletions.find_by_business(business.id) is not None:
                return 0, False
            cutoff = self._access.clock.now_unix_with_delta(
                Seconds(-int(business.recording_retention_days) * 86400)
            )
            changed = int(self._access.books.purge_before(business.id, cutoff))
            if changed:
                self._access.record_book(business.id, AuditAction.RETENTION_PURGE, None)
        page = repo.page_in_write_order(business.id, KeysetSlice(limit=size))
        if not page:
            return changed, False
        enabled = self._access.enabled(business.id)
        needs_retry = False
        while page:
            # Capture the following page before retention deletes the cursor row.
            after = KeysetPosition(
                sort_values=(), item_key=ListItemKey(str(page[-1].id))
            )
            following = (
                repo.page_in_write_order(
                    business.id, KeysetSlice(limit=size, after=after)
                )
                if len(page) == size
                else []
            )
            for snapshot in page:
                with self._access.lock(business.id):
                    if self._access.deletions.find_by_business(business.id) is not None:
                        return changed, needs_retry
                    row = repo.get(business.id, snapshot.id)
                    if row is not None:
                        try:
                            changed += int(
                                self._maintain(business, row, enabled, cutoff)
                            )
                        except ExternalServiceError, OSError:
                            needs_retry = True
            page = following
        if enabled:
            try:
                with self._access.lock(business.id):
                    if self._access.deletions.find_by_business(business.id) is None:
                        changed += int(self._weekly(business))
            except ExternalServiceError, OSError:
                needs_retry = True
        return changed, needs_retry

    def _weekly(self, business: BusinessDocument) -> bool:
        saved = self._access.repo.settings(business.id)
        now = self._access.clock.now_unix()
        if saved is None:
            return False
        period = (int(now) - int(saved.started_at)) // WEEK_US
        end = Microseconds(int(saved.started_at) + period * WEEK_US)
        if period < 1 or (
            saved.weekly_sent_at is not None and end <= saved.weekly_sent_at
        ):
            return False
        # Success moves this exclusive boundary. A late or retried worker still
        # covers the first upload and never counts an arrival at the boundary twice.
        summary = document_summary(self._access, business.id, saved.weekly_sent_at, end)
        if not (
            summary.processed
            or summary.questions
            or summary.unreadable
            or summary.retryable
        ):
            return False
        if not self._reminders.weekly(business, summary, period):
            return False
        self._access.repo.save_settings(
            saved.model_copy(update={"weekly_sent_at": end, "updated_at": now})
        )
        return True

    def _maintain(
        self,
        business: BusinessDocument,
        row: AccountingDocument,
        enabled: bool,
        cutoff: Microseconds,
    ) -> bool:
        clock = self._access.clock
        if row.created_at < cutoff or row.state is DocumentReviewState.DELETING:
            erase(self._access, row, None)
            return True
        if attempt_expired(row, clock.now_unix()):
            # Recover an original committed before an interrupted extraction.
            had_original = row.original_saved or any(
                event.action is DecisionAction.RETRY_STARTED for event in row.history
            )
            if (
                not had_original
                and self._access.vault.read(business.id, row.id) is None
            ):
                erase(self._access, row, None)
            else:
                with in_unit_of_work(self._access.unit):
                    save_unavailable(self._access, row, None)
                self._access.signals.count(
                    PlatformSignal.DOCUMENT_EXTRACTION_UNAVAILABLE
                )
            return True
        if row.state is DocumentReviewState.UNREADABLE and extraction_unavailable(row):
            with in_unit_of_work(self._access.unit):
                save_unavailable(self._access, row, None)
            return True
        if not enabled or row.state not in (
            DocumentReviewState.REVIEWED,
            DocumentReviewState.AUTO_ACCEPTED,
        ):
            return False
        today = (
            datetime.fromtimestamp(int(clock.now_unix()) / 1_000_000, UTC)
            .astimezone(ZoneInfo(str(business.timezone)))
            .date()
        )
        changes: dict[str, object] = {}
        for field, target, previous in (
            ("reminded_due", row.fields.due_date, row.reminded_due),
            ("reminded_expiry", row.fields.expiry_date, row.reminded_expiry),
        ):
            if (
                target
                and target != previous
                and 0 <= (target - today).days <= 7
                and self._reminders.send(
                    business, row, target, expiry=field == "reminded_expiry"
                )
            ):
                changes[field] = target
        if changes:
            self._access.repo.save(row.model_copy(update=changes))
        return bool(changes)
