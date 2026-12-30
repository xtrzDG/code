from babel.numbers import list_currencies
from typed_time_provider import Microseconds

from app.schemas.constants.accounting import DecisionAction, DocumentReviewState
from app.schemas.constants.compliance import AuditAction
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.dto.accounting import AccountingDocumentView, AccountingReviewRequest
from app.schemas.exceptions.application_errors import (
    ConflictError,
    ValidationFailedError,
)
from app.use_cases.accounting.decision_record import apply_decision
from app.use_cases.accounting.document_access import DocumentAccess, view
from app.use_cases.shared.storage_transaction import in_unit_of_work
from app.utilities.accounting.decision import Decision
from app.utilities.accounting.normalization import tax_id, vendor_key


def check_revision(row: AccountingDocument, expected: Microseconds) -> None:
    if (
        row.state in (DocumentReviewState.UPLOADING, DocumentReviewState.DELETING)
        or row.updated_at != expected
    ):
        raise ConflictError("The document changed. Refresh before saving.")


class ReviewAccountingDocumentUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingReviewRequest) -> AccountingDocumentView:
        access = self._access
        business = access.owner(input_data)
        review = input_data.review
        fields = review.fields
        if fields.currency and fields.currency not in list_currencies():
            raise ValidationFailedError("Unknown currency.")
        if (
            any(
                amount is not None
                for amount in (
                    fields.amount_minor,
                    fields.subtotal_minor,
                    fields.tax_minor,
                )
            )
            and not fields.currency
        ):
            raise ValidationFailedError("Choose a currency for the amount.")
        if review.include_in_spend and (
            fields.amount_minor is None
            or fields.currency is None
            or fields.document_date is None
        ):
            raise ValidationFailedError(
                "Counting a document requires its date, amount and currency."
            )
        if fields.tax_id and not tax_id(fields.tax_id):
            raise ValidationFailedError("The tax identifier format is unsupported.")
        with access.write(business.id), in_unit_of_work(access.unit):
            row = access.get(business.id, input_data.document_id)
            check_revision(row, review.expected_updated_at)
            current = apply_decision(
                row,
                Decision(fields, review.kind or row.kind, DocumentReviewState.REVIEWED),
                access.clock.now_unix(),
                DecisionAction.CORRECTED,
                include=review.include_in_spend,
                actor=input_data.user_id,
            )
            current = current.model_copy(
                update={"vendor_key": vendor_key(fields.vendor)}
            )
            access.repo.save(current)
            access.record(business.id, AuditAction.UPDATE, input_data.user_id, row.id)
            return view(current)
