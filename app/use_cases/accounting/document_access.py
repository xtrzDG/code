from collections.abc import Generator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass

from typed_time_provider import Microseconds, WallClock

from app.contracts.accounting import (
    AccountingExtractionContract,
    AccountingRepoContract,
    AccountingVaultContract,
)
from app.contracts.accounting_books import AccountingBookRepoContract
from app.contracts.feature_flags import FeatureFlagGateContract
from app.contracts.locks import AdvisoryLockAdapterContract
from app.contracts.monitoring import SignalCounterAdapterContract
from app.contracts.repositories.business_closure_repositories import (
    BusinessDeletionRepoContract,
)
from app.contracts.repositories.compliance_repositories import AuditLogRepoContract
from app.contracts.storage import StorageUnitOfWorkContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.access import BusinessAccessMode
from app.schemas.constants.accounting import DisputedField, DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.constants.feature_flags import FeatureFlagDecision
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.accounting_decisions import DocumentQuestion
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.compliance import AuditLogEntryDocument
from app.schemas.dto.access import BusinessAccessRequest
from app.schemas.dto.accounting import AccountingDocumentView, AccountingRequest
from app.schemas.dto.spend_guard import OwnerActionAdmission
from app.schemas.exceptions.application_errors import ConflictError, NotFoundError
from app.schemas.typings.accounting.constrained_strings import AccountingMonth
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.compliance.strings import AuditEntityName, AuditEntityReference
from app.schemas.typings.users.prefixed_id import UserId
from app.utilities.accounting.decision import choice, money_evidence
from app.utilities.accounting.normalization import MONEY_FIELDS
from app.utilities.accounting.workspace_lock import accounting_workspace_lock
from app.utilities.feature_flags.feature_flag_catalog import ACCOUNTING_DOCUMENTS


@dataclass(frozen=True, slots=True)
class DocumentAccess:
    authorize: UseCaseContract[BusinessAccessRequest, BusinessDocument]
    flags: FeatureFlagGateContract
    repo: AccountingRepoContract
    books: AccountingBookRepoContract
    vault: AccountingVaultContract
    admit: UseCaseContract[OwnerActionAdmission, None]
    extractor: AccountingExtractionContract
    signals: SignalCounterAdapterContract
    audit: AuditLogRepoContract
    unit: StorageUnitOfWorkContract | None
    deletions: BusinessDeletionRepoContract
    locks: AdvisoryLockAdapterContract
    clock: WallClock[Microseconds]

    def enabled(self, business_id: BusinessId) -> bool:
        return self.flags.decide(ACCOUNTING_DOCUMENTS, business_id) in (
            FeatureFlagDecision.INCLUDED,
            FeatureFlagDecision.IN_ROLLOUT,
        )

    def authorized_business(
        self, request: AccountingRequest, *, exporting: bool = False
    ) -> BusinessDocument:
        return self.authorize.run(
            BusinessAccessRequest(
                user_id=request.user_id,
                business_id=request.business_id,
                required_role=BusinessMemberRole.OWNER,
                access_mode=BusinessAccessMode.WRITE if exporting else None,
            )
        )

    def owner(
        self, request: AccountingRequest, *, exporting: bool = False
    ) -> BusinessDocument:
        business = self.authorized_business(request, exporting=exporting)
        if not self.enabled(business.id):
            raise NotFoundError("Documents are unavailable.")
        return business

    def lock(self, business_id: BusinessId) -> AbstractContextManager[object]:
        return accounting_workspace_lock(self.locks, business_id)

    @contextmanager
    def write(self, business_id: BusinessId) -> Generator[None]:
        with self.lock(business_id):
            if self.deletions.find_by_business(business_id) is not None:
                raise ConflictError(
                    "Documents of a business being erased cannot be changed."
                )
            yield

    def get(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> AccountingDocument:
        row = self.repo.get(business_id, document_id)
        if row is None:
            raise NotFoundError("Document not found.")
        return row

    def record(
        self,
        business_id: BusinessId,
        action: AuditAction,
        actor: UserId | None,
        document_id: AccountingDocumentId | None = None,
    ) -> None:
        self._record_entity(
            business_id,
            action,
            actor,
            AuditEntityName("accounting_document"),
            AuditEntityReference(str(document_id)) if document_id is not None else None,
        )

    def record_book(
        self,
        business_id: BusinessId,
        action: AuditAction,
        actor: UserId | None,
        month: AccountingMonth | None = None,
    ) -> None:
        self._record_entity(
            business_id,
            action,
            actor,
            AuditEntityName("accounting_book"),
            AuditEntityReference(str(month)) if month is not None else None,
        )

    def _record_entity(
        self,
        business_id: BusinessId,
        action: AuditAction,
        actor: UserId | None,
        entity: AuditEntityName,
        reference: AuditEntityReference | None,
    ) -> None:
        now = self.clock.now_unix()
        self.audit.append(
            AuditLogEntryDocument(
                business_id=business_id,
                actor_id=actor,
                action=action,
                entity=entity,
                entity_id=reference,
                created_at=now,
                updated_at=now,
            )
        )


def current_question(row: AccountingDocument) -> DocumentQuestion | None:
    question = row.question
    if not question or question.field not in MONEY_FIELDS or len(row.readings) != 2:
        return question
    first, second = row.readings
    if first.fields.currency == second.fields.currency:
        return question
    # Older pending questions may still advertise a choice in a different currency.
    evidence = money_evidence(first, second, row.resolved.get(DisputedField.CURRENCY))
    return choice(question.field, *evidence) or choice(
        DisputedField.CURRENCY, first, second
    )


EXTRACTION_LEASE_US = 3600 * 1_000_000


def attempt_expired(row: AccountingDocument, now: Microseconds) -> bool:
    return (
        row.state is DocumentReviewState.UPLOADING
        and now - row.updated_at > EXTRACTION_LEASE_US
    )


def extraction_unavailable(row: AccountingDocument) -> bool:
    # Earlier releases labelled an incomplete pair of reads as unreadable.
    return row.state is DocumentReviewState.EXTRACTION_UNAVAILABLE or (
        row.state is DocumentReviewState.UNREADABLE and len(row.readings) < 2
    )


def view(
    row: AccountingDocument, now: Microseconds | None = None
) -> AccountingDocumentView:
    retryable = extraction_unavailable(row) or (
        now is not None and row.original_saved and attempt_expired(row, now)
    )
    return AccountingDocumentView(
        duplicate_of=row.duplicate_of,
        question=current_question(row),
        can_retry=retryable,
        can_undo=row.auto_fields is not None
        and row.state is DocumentReviewState.AUTO_ACCEPTED,
        id=row.id,
        kind=row.kind,
        media_type=row.media_type,
        state=DocumentReviewState.EXTRACTION_UNAVAILABLE if retryable else row.state,
        fields=row.fields,
        include_in_spend=row.include_in_spend,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )
