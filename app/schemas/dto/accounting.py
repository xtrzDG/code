from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DocumentReviewState,
    ExpenseCategory,
)
from app.schemas.domain.accounting_decisions import DocumentQuestion
from app.schemas.domain.accounting_documents import AccountingFields
from app.schemas.dto.paging import PageRequest
from app.schemas.typings.accounting.booleans import (
    CanRetryExtraction,
    HasEvidence,
    IncludeInSpend,
)
from app.schemas.typings.accounting.constrained_strings import (
    AccountingFileBase64,
    AccountingMonth,
)
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.feature_flags.booleans import IsFeatureFlagOn
from app.schemas.typings.idempotency.constrained_strings import IdempotencyKey
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.platform.constrained_strings import PageCursor
from app.schemas.typings.users.prefixed_id import UserId


class AccountingRequest(ImmutableDTO):
    business_id: BusinessId
    user_id: UserId


class AccountingAvailability(ImmutableDTO):
    enabled: IsFeatureFlagOn


class AccountingItemRequest(AccountingRequest):
    document_id: AccountingDocumentId


class AccountingListRequest(AccountingRequest):
    page: PageRequest


class AccountingMonthRequest(AccountingRequest):
    month: AccountingMonth


class AccountingExportRequest(AccountingRequest):
    month: AccountingMonth | None = None


class AccountingUpload(ImmutableDTO):
    replaces_document_id: AccountingDocumentId | None = None
    kind: AccountingKind = AccountingKind.UNKNOWN
    media_type: AccountingMediaType
    data_base64: AccountingFileBase64 = Field(repr=False)


class AccountingUploadRequest(AccountingRequest):
    upload: AccountingUpload
    upload_key: IdempotencyKey | None = None


class AccountingReview(ImmutableDTO):
    kind: AccountingKind | None = None
    include_in_spend: IncludeInSpend
    fields: AccountingFields
    expected_updated_at: Microseconds


class AccountingReviewRequest(AccountingItemRequest):
    review: AccountingReview


class AccountingDocumentView(ImmutableDTO):
    duplicate_of: AccountingDocumentId | None = None
    question: DocumentQuestion | None = None
    can_undo: HasEvidence = False
    can_retry: CanRetryExtraction = False
    id: AccountingDocumentId
    kind: AccountingKind
    media_type: AccountingMediaType
    state: DocumentReviewState
    include_in_spend: IncludeInSpend
    fields: AccountingFields
    created_at: Microseconds
    updated_at: Microseconds


class AccountingPage(ImmutableDTO):
    items: list[AccountingDocumentView]
    next_cursor: PageCursor | None


class AccountingSpend(ImmutableDTO):
    category: ExpenseCategory | None
    currency: CurrencyCode
    amount_minor: MoneyAmountMinor


class AccountingMonthView(ImmutableDTO):
    month: AccountingMonth
    spend: list[AccountingSpend]
    included: AccountingDocumentCount
    excluded: AccountingDocumentCount
