"""Private evidence, owner choices and decision history in one tenant row."""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import (
    AccountingKind,
    DecisionAction,
    DisputedField,
    DocumentReviewState,
)
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.typings.accounting.booleans import (
    HasEvidence,
    HasPrintedMoney,
    IncludeInSpend,
)
from app.schemas.typings.accounting.constrained_strings import AnswerKey, DocumentValue
from app.schemas.typings.accounting.integers import CropCoordinate, CropPage
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.schemas.typings.users.prefixed_id import UserId


class CropBox(ImmutableDTO):
    page: CropPage
    left: CropCoordinate
    top: CropCoordinate
    right: CropCoordinate
    bottom: CropCoordinate


class Reading(ImmutableDTO):
    has_printed_money: HasPrintedMoney = False
    fields: AccountingFields
    kind: AccountingKind = AccountingKind.UNKNOWN
    currencies: list[CurrencyCode] = Field(default_factory=list[CurrencyCode])
    evidence: dict[DisputedField, CropBox] = Field(
        default_factory=dict[DisputedField, CropBox]
    )


class AnswerOption(ImmutableDTO):
    key: AnswerKey
    value: DocumentValue


class DocumentQuestion(ImmutableDTO):
    field: DisputedField
    options: list[AnswerOption]
    has_crop: HasEvidence


class DecisionEvent(ImmutableDTO):
    action: DecisionAction
    fields: list[DocumentValue]
    at: Microseconds
    actor_id: UserId | None = None
    state: DocumentReviewState | None = None
    kind: AccountingKind | None = None
    include_in_spend: IncludeInSpend = False
    answered_field: DisputedField | None = None
    answer: DocumentValue | None = None
    before: AccountingFields | None = None
    after: AccountingFields | None = None
