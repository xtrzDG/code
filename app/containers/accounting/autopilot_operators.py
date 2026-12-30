from collections.abc import Callable

from app.containers.accounting.operation import Operation
from app.containers.role_chain_factories import (
    business_scoped_operator,
    platform_wide_operator,
)
from app.contracts.repositories.user_repositories import UserRepoContract
from app.contracts.storage import StorageScopeContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.domain.users import UserDocument
from app.schemas.dto.platform_admins import PlatformAdminAccessRequest
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.users.constrained_strings import EmailAddress
from app.use_cases.accounting.answer_document import DocumentActions
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.accounting.document_crop import DocumentCropUseCase
from app.use_cases.accounting.retry_document_extraction import (
    RetryDocumentExtractionUseCase,
)
from app.use_cases.accounting.workspace_summary import (
    DocumentPrecisionUseCase,
    WorkspaceSummary,
)


class AutopilotOperators:
    def __init__(
        self,
        access: DocumentAccess,
        scope: StorageScopeContract,
        authorize: UseCaseContract[PlatformAdminAccessRequest, UserDocument],
        users: UserRepoContract,
        forwarding: Callable[[BusinessId], EmailAddress | None],
    ) -> None:
        actions = DocumentActions(access)
        workspace = WorkspaceSummary(access, users, forwarding)
        self.answer = business_scoped_operator(Operation(actions.answer), scope)
        self.retry = business_scoped_operator(
            RetryDocumentExtractionUseCase(access), scope
        )
        self.undo = business_scoped_operator(Operation(actions.undo), scope)
        self.history = business_scoped_operator(Operation(actions.history), scope)
        self.crop = business_scoped_operator(DocumentCropUseCase(access), scope)
        self.settings = business_scoped_operator(Operation(workspace.settings), scope)
        self.update = business_scoped_operator(Operation(workspace.update), scope)
        self.weekly = business_scoped_operator(Operation(workspace.summary), scope)
        self.precision = platform_wide_operator(
            DocumentPrecisionUseCase(access, authorize), scope
        )
