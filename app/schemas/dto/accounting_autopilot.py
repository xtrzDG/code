from typing import Self

from base_pydantic_schemas import ImmutableDTO
from pydantic import model_validator
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import DecisionAction
from app.schemas.dto.accounting import AccountingItemRequest, AccountingRequest
from app.schemas.typings.accounting.booleans import StrictReading
from app.schemas.typings.accounting.constrained_strings import AnswerKey, DocumentValue
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.assistants.constrained_floats import AutotestPassRate
from app.schemas.typings.users.constrained_strings import EmailAddress


class AccountingRevision(ImmutableDTO):
    expected_updated_at: Microseconds


class DocumentAnswer(AccountingRevision):
    choice: AnswerKey


class AccountingAnswerRequest(AccountingItemRequest):
    answer: DocumentAnswer


class AccountingRevisionRequest(AccountingItemRequest):
    revision: AccountingRevision


class AccountingCropRequest(AccountingItemRequest):
    choice: AnswerKey


class HistoryItem(ImmutableDTO):
    action: DecisionAction
    fields: list[DocumentValue]
    at: Microseconds


class AccountingHistory(ImmutableDTO):
    items: list[HistoryItem]


class StrictModeSettings(ImmutableDTO):
    strict: StrictReading


class DocumentSettings(StrictModeSettings):
    strict_until: Microseconds | None
    forwarding_email: EmailAddress | None = None


class UpdateDocumentSettings(AccountingRequest):
    settings: StrictModeSettings


class DocumentWeek(ImmutableDTO):
    processed: AccountingDocumentCount
    verified: AccountingDocumentCount
    questions: AccountingDocumentCount
    unreadable: AccountingDocumentCount
    retryable: AccountingDocumentCount = AccountingDocumentCount(0)


class DocumentPrecision(ImmutableDTO):
    correct_fields: AccountingDocumentCount
    audited_fields: AccountingDocumentCount
    accepted_documents: AccountingDocumentCount
    precision: AutotestPassRate | None
    target: AutotestPassRate

    @model_validator(mode="after")
    def consistent_sample(self) -> Self:
        if self.correct_fields > self.audited_fields or (
            self.audited_fields and not self.accepted_documents
        ):
            raise ValueError("An audited field must belong to an accepted document.")
        return self
