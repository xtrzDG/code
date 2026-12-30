from collections.abc import Callable

from typed_time_provider import Microseconds

from app.contracts.repositories.user_repositories import UserRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.access import PlatformAdminPermission
from app.schemas.constants.accounting import DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.constants.users import BusinessMemberRole, LoginMethod
from app.schemas.domain.users import UserDocument
from app.schemas.dto.accounting import AccountingRequest
from app.schemas.dto.accounting_autopilot import (
    DocumentPrecision,
    DocumentSettings,
    DocumentWeek,
    UpdateDocumentSettings,
)
from app.schemas.dto.platform_admins import PlatformAdminAccessRequest
from app.schemas.typings.accounting.integers import AccountingDocumentCount as Count
from app.schemas.typings.assistants.constrained_floats import AutotestPassRate
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.users.constrained_strings import EmailAddress
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.accounting.decision_record import ACCEPTED
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.accounting.policy import is_strict, started, strict_until

WEEK_US = 7 * 86400 * 1_000_000


def document_summary(
    access: DocumentAccess,
    tenant: BusinessId,
    since: Microseconds | None,
    before: Microseconds | None = None,
) -> DocumentWeek:
    all_states = {
        str(group.values[0]): int(group.count)
        for group in access.repo.state_groups(tenant, None)
    }
    recent = {
        str(group.values[0]): int(group.count)
        for group in access.repo.state_groups(tenant, since, before)
    }
    invisible = (
        DocumentReviewState.UPLOADING,
        DocumentReviewState.DELETING,
        DocumentReviewState.EXTRACTION_UNAVAILABLE,
    )
    return DocumentWeek(
        processed=Count(
            sum(value for state, value in recent.items() if state not in invisible)
        ),
        verified=Count(sum(recent.get(state, 0) for state in ACCEPTED)),
        questions=Count(all_states.get(DocumentReviewState.NEEDS_ONE_ANSWER, 0)),
        unreadable=Count(all_states.get(DocumentReviewState.UNREADABLE, 0)),
        retryable=Count(all_states.get(DocumentReviewState.EXTRACTION_UNAVAILABLE, 0)),
    )


class WorkspaceSummary:
    def __init__(
        self,
        access: DocumentAccess,
        users: UserRepoContract,
        forwarding: Callable[[BusinessId], EmailAddress | None],
    ) -> None:
        self._access = access
        self._forwarding = forwarding
        self._users = users

    def settings(self, request: AccountingRequest) -> DocumentSettings:
        business = self._access.owner(request)
        saved = self._access.repo.settings(business.id)
        strict = (
            True if saved is None else is_strict(saved, self._access.clock.now_unix())
        )
        settings = DocumentSettings(
            strict=strict,
            strict_until=strict_until(saved)
            if saved and saved.strict is None
            else None,
            forwarding_email=self._forwarding(business.id),
        )
        if settings.forwarding_email is None:
            return settings
        owner = self._users.get(request.user_id)
        if (
            owner
            and owner.login_method is LoginMethod.EMAIL
            and owner.is_verified
            and owner.email
            and any(
                member.user_id == request.user_id
                and member.role is BusinessMemberRole.OWNER
                for member in business.members
            )
        ):
            return settings
        return settings.model_copy(update={"forwarding_email": None})

    def update(self, request: UpdateDocumentSettings) -> DocumentSettings:
        business = self._access.owner(request)
        with self._access.write(business.id):
            saved = started(self._access, business.id)
            self._access.repo.save_settings(
                saved.model_copy(
                    update={
                        "strict": request.settings.strict,
                        "updated_at": self._access.clock.now_unix(),
                    }
                )
            )
            self._access.record(business.id, AuditAction.UPDATE, request.user_id)
        return self.settings(request)

    def summary(self, request: AccountingRequest) -> DocumentWeek:
        business = self._access.owner(request)
        now = self._access.clock.now_unix()
        return document_summary(
            self._access, business.id, Microseconds(max(0, int(now) - WEEK_US))
        )


class DocumentPrecisionUseCase:
    def __init__(
        self,
        access: DocumentAccess,
        authorize: UseCaseContract[PlatformAdminAccessRequest, UserDocument],
    ) -> None:
        self._access = access
        self._authorize = authorize

    def run(self, input_data: UserId) -> DocumentPrecision:
        self._authorize.run(
            PlatformAdminAccessRequest(
                user_id=input_data, permission=PlatformAdminPermission.VIEW_METRICS
            )
        )
        accepted = correct = audited = 0
        # Only aggregate columns leave the store; the platform does not load
        # tenant originals, readings or owner corrections to measure precision.
        for group in self._access.repo.precision_groups():
            if group.values[0] is not None:
                accepted += int(group.count)
                correct += int(group.totals[0])
                audited += int(group.totals[1])
        return DocumentPrecision(
            accepted_documents=Count(accepted),
            audited_fields=Count(audited),
            correct_fields=Count(correct),
            precision=AutotestPassRate(correct / audited) if audited else None,
            target=AutotestPassRate(0.99),
        )
