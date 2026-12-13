"""Deterministic independent readings for the browser suite's synthetic images."""

from datetime import date
from io import BytesIO

from PIL import Image

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DisputedField,
    ExpenseCategory,
)
from app.schemas.domain.accounting_decisions import CropBox, Reading
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.accounting.constrained_strings import DocumentVendor
from app.schemas.typings.accounting.integers import CropCoordinate, CropPage
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import CurrencyCode


class BrowserDocumentReader:
    def extract(
        self, media_type: AccountingMediaType, content: bytes, *, verifying: bool
    ) -> Reading:
        if media_type is not AccountingMediaType.PNG:
            raise ExternalServiceError("No browser fixture for that file.")
        with Image.open(BytesIO(content)) as source:
            size = source.size
        if size == (2, 2):
            raise ExternalServiceError("Synthetic provider outage.")
        if size not in ((32, 32), (48, 48)):
            return Reading(fields=AccountingFields())
        disputed = size == (32, 32)
        total = (14280 if verifying else 14230) if disputed else 5210
        fields = AccountingFields(
            document_date=date(2026, 1, 5),
            vendor=DocumentVendor("Example Stationery"),
            category=ExpenseCategory.SUPPLIES,
            currency=CurrencyCode("USD"),
            amount_minor=MoneyAmountMinor(total),
        )
        box = CropBox(
            page=CropPage(1),
            left=CropCoordinate(100),
            top=CropCoordinate(200),
            right=CropCoordinate(900),
            bottom=CropCoordinate(700),
        )
        return Reading(
            kind=AccountingKind.INVOICE,
            fields=fields,
            evidence={DisputedField.TOTAL: box},
        )
