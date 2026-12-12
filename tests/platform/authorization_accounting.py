from app.contracts.storage import StorageScopeContract
from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DisputedField,
    DocumentReviewState,
)
from app.schemas.domain.accounting_decisions import AnswerOption, DocumentQuestion
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.typings.accounting.constrained_strings import AnswerKey, DocumentValue
from app.schemas.typings.businesses.prefixed_id import BusinessId
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import Workshop

B = "/v1/businesses/{business_id}/documents"
OWNER_ONLY_DOCUMENT_OPERATIONS = {
    f"GET {B}",
    f"POST {B}",
    f"GET {B}/availability",
    f"GET {B}/books/{{month}}",
    f"POST {B}/books/{{month}}",
    f"GET {B}/books/{{month}}/export",
    f"GET {B}/settings",
    f"PUT {B}/settings",
    f"GET {B}/weekly",
    f"GET {B}/{{document_id}}/history",
    f"GET {B}/{{document_id}}/crop",
    f"POST {B}/{{document_id}}/answer",
    f"POST {B}/{{document_id}}/undo",
    f"POST {B}/{{document_id}}/retry",
    f"GET {B}/months/{{month}}",
    f"GET {B}/exports/csv",
    f"GET {B}/exports/zip",
    f"GET {B}/{{document_id}}/original",
    f"PUT {B}/{{document_id}}",
    f"DELETE {B}/{{document_id}}",
}
DOCUMENT_BODIES: dict[str, dict[str, object]] = {
    f"PUT {B}/settings": {"strict": True},
    f"POST {B}/books/{{month}}": {
        "expected_revision": 0,
        "action": "balance",
        "currency": "EUR",
        "opening_minor": 0,
        "closing_minor": 0,
    },
    f"POST {B}/{{document_id}}/answer": {"choice": "first", "expected_updated_at": 1},
    f"POST {B}/{{document_id}}/undo": {"expected_updated_at": 1},
    f"POST {B}/{{document_id}}/retry": {"expected_updated_at": 1},
    f"POST {B}": {
        "kind": "receipt",
        "media_type": "image/png",
        "data_base64": encoded(photo()),
    },
    f"PUT {B}/{{document_id}}": {
        "fields": {},
        "expected_updated_at": 1,
        "include_in_spend": False,
    },
}


def document_path_values(
    workshop: Workshop, storage_scope: StorageScopeContract, business_id: str
) -> dict[str, str]:
    tenant = BusinessId(business_id)
    enable_documents(workshop.container, tenant)
    row = AccountingDocument(
        business_id=tenant,
        kind=AccountingKind.RECEIPT,
        media_type=AccountingMediaType.PNG,
        state=DocumentReviewState.NEEDS_ONE_ANSWER,
        question=DocumentQuestion(
            field=DisputedField.TOTAL,
            options=[AnswerOption(key=AnswerKey("first"), value=DocumentValue("1.23"))],
            has_crop=False,
        ),
    )
    with storage_scope.scoped_to_business(tenant):
        workshop.container.repositories.accounting_document_repo().save(row)
        workshop.container.adapters.accounting_vault().put(tenant, row.id, photo())
    return {"month": "2026-10", "document_id": str(row.id)}
