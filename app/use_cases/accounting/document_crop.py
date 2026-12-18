from app.schemas.constants.accounting import AccountingMediaType, DisputedField
from app.schemas.constants.compliance import AuditAction
from app.schemas.dto.accounting_autopilot import AccountingCropRequest
from app.schemas.dto.accounting_download import DocumentDownload, download
from app.schemas.exceptions.application_errors import NotFoundError
from app.use_cases.accounting.document_access import DocumentAccess
from app.utilities.accounting.preview import preview


class DocumentCropUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingCropRequest) -> DocumentDownload:
        access = self._access
        business = access.owner(input_data, exporting=True)
        row = access.get(business.id, input_data.document_id)
        question = row.question
        if not question or not any(
            o.key == input_data.choice for o in question.options
        ):
            raise NotFoundError("No source preview for that choice.")
        box = None
        if question.field is DisputedField.DUPLICATE:
            if input_data.choice == "same" and row.duplicate_of:
                row = access.get(business.id, row.duplicate_of)
        elif question.has_crop and len(row.readings) == 2:
            source = row.readings[1 if input_data.choice == "second" else 0]
            box = source.evidence.get(question.field)
            if row.media_type is not AccountingMediaType.PDF and box and box.page != 1:
                box = None
        pieces = access.vault.read(business.id, row.id)
        if pieces is None:
            raise NotFoundError("Document original is unavailable.")
        image = preview(row.media_type, b"".join(pieces), box)
        access.record(business.id, AuditAction.VIEW, input_data.user_id, row.id)
        return download("source-region.png", "image/png", (image,))
