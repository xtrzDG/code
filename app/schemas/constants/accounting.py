from enum import StrEnum


class AccountingKind(StrEnum):
    RECEIPT = "receipt"
    INVOICE = "invoice"
    CONTRACT = "contract"
    PERMIT = "permit"
    UNKNOWN = "unknown"


class AccountingMediaType(StrEnum):
    JPEG = "image/jpeg"
    PNG = "image/png"
    WEBP = "image/webp"
    PDF = "application/pdf"


class ExpenseCategory(StrEnum):
    SUPPLIES = "supplies"
    RENT = "rent"
    UTILITIES = "utilities"
    TRANSPORT = "transport"
    SERVICES = "services"
    FEES = "fees"
    OTHER = "other"


class DocumentReviewState(StrEnum):
    UPLOADING = "uploading"
    EXTRACTION_UNAVAILABLE = "extraction_unavailable"
    AUTO_ACCEPTED = "auto_accepted"
    NEEDS_ONE_ANSWER = "needs_one_answer"
    UNREADABLE = "unreadable"
    DUPLICATE = "duplicate"
    SUPERSEDED = "superseded"
    REVIEWED = "reviewed"
    DELETING = "deleting"


class DisputedField(StrEnum):
    TOTAL = "total"
    SUBTOTAL = "subtotal"
    TAX = "tax"
    CURRENCY = "currency"
    DOCUMENT_DATE = "document_date"
    DUE_DATE = "due_date"
    EXPIRY_DATE = "expiry_date"
    DUPLICATE = "duplicate"


class DecisionAction(StrEnum):
    UPLOADED = "uploaded"
    RETRY_STARTED = "retry_started"
    EXTRACTION_UNAVAILABLE = "extraction_unavailable"
    AUTO_ACCEPTED = "auto_accepted"
    QUESTION = "question"
    UNREADABLE = "unreadable"
    ANSWERED = "answered"
    CORRECTED = "corrected"
    UNDONE = "undone"
    SUPERSEDED = "superseded"
    DUPLICATE = "duplicate"
