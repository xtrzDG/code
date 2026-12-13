from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.accounting_settings import AccountingSettingsDocument
from app.schemas.typings.storage.constrained_strings import DocumentCollectionName
from app.utilities.storage.document_collection_definition import (
    DocumentCollectionDefinition,
)
from app.utilities.storage.lookup_field_builders import integer_field, text_field

ACCOUNTING_DOCUMENTS_COLLECTION = DocumentCollectionName("accounting_documents")
ACCOUNTING_BOOKS_COLLECTION = DocumentCollectionName("accounting_books")
ACCOUNTING_COLLECTIONS = (
    DocumentCollectionDefinition(ACCOUNTING_BOOKS_COLLECTION, AccountingBookDocument),
    DocumentCollectionDefinition(ACCOUNTING_DOCUMENTS_COLLECTION, AccountingDocument),
    DocumentCollectionDefinition(
        DocumentCollectionName("accounting_settings"), AccountingSettingsDocument
    ),
)
ACCOUNTING_FIELDS = {
    ACCOUNTING_BOOKS_COLLECTION: (integer_field("created_at"),),
    ACCOUNTING_DOCUMENTS_COLLECTION: (
        text_field("month"),
        text_field("vendor_key"),
        text_field("original_hash"),
        integer_field("priority"),
        text_field("auto_kind"),
        text_field("state"),
        integer_field("created_at"),
        integer_field("correct_fields"),
        integer_field("audited_fields"),
        text_field("spend_currency"),
        text_field("spend_category"),
        integer_field("spend_amount"),
    ),
}
