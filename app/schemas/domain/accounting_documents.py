from datetime import date

from base_pydantic_schemas import BaseDocument, SchemaVersion
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DisputedField,
    DocumentReviewState,
    ExpenseCategory,
)
from app.schemas.domain.accounting_decisions import (
    DecisionEvent,
    DocumentQuestion,
    Reading,
)
from app.schemas.domain.accounting_fields import AccountingFields as AccountingFields
from app.schemas.typings.accounting.booleans import (
    IncludeInSpend,
    OriginalSaved,
    OwnerConfirmedDocument,
)
from app.schemas.typings.accounting.constrained_strings import (
    AccountingMonth,
    DocumentValue,
)
from app.schemas.typings.accounting.integers import (
    AccountingDocumentCount,
    DocumentPriority,
)
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyRequestFingerprint,
)
from app.schemas.typings.localization.constrained_strings import CurrencyCode


class AccountingDocument(BaseDocument):
    """Tenant-owned original and its independently reviewable bookkeeping fields."""

    schema_version: SchemaVersion = SchemaVersion("2")
    id: AccountingDocumentId = Field(default_factory=AccountingDocumentId)
    business_id: BusinessId
    kind: AccountingKind
    media_type: AccountingMediaType
    state: DocumentReviewState
    upload_fingerprint: IdempotencyRequestFingerprint | None = None
    fields: AccountingFields = Field(default_factory=AccountingFields)
    reminded_due: date | None = None
    reminded_expiry: date | None = None
    include_in_spend: IncludeInSpend = False
    reviewed_at: Microseconds | None = None
    month: AccountingMonth | None = None
    spend_currency: CurrencyCode | None = None
    spend_category: ExpenseCategory | None = None
    spend_amount: MoneyAmountMinor | None = None

    original_saved: OriginalSaved = False
    original_hash: IdempotencyRequestFingerprint | None = None
    vendor_key: IdempotencyRequestFingerprint | None = None
    priority: DocumentPriority = DocumentPriority(2)
    readings: list[Reading] = Field(default_factory=list[Reading])
    resolved: dict[DisputedField, DocumentValue] = Field(
        default_factory=dict[DisputedField, DocumentValue]
    )
    question: DocumentQuestion | None = None
    duplicate_of: AccountingDocumentId | None = None
    replaces_document_id: AccountingDocumentId | None = None
    history: list[DecisionEvent] = Field(default_factory=list[DecisionEvent])
    auto_fields: AccountingFields | None = None
    auto_kind: AccountingKind | None = None
    owner_confirmed: OwnerConfirmedDocument = False
    audited_fields: AccountingDocumentCount = AccountingDocumentCount(0)
    correct_fields: AccountingDocumentCount = AccountingDocumentCount(0)
