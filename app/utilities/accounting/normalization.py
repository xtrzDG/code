import hashlib
import re
import unicodedata
from datetime import date
from decimal import Decimal

from babel.numbers import get_currency_precision

from app.schemas.constants.accounting import DisputedField
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.typings.idempotency.constrained_strings import (
    IdempotencyRequestFingerprint,
)

FIELD_NAMES = {
    DisputedField.TOTAL: "amount_minor",
    DisputedField.SUBTOTAL: "subtotal_minor",
    DisputedField.TAX: "tax_minor",
    DisputedField.CURRENCY: "currency",
    DisputedField.DOCUMENT_DATE: "document_date",
    DisputedField.DUE_DATE: "due_date",
    DisputedField.EXPIRY_DATE: "expiry_date",
}
MONEY_FIELDS = (DisputedField.TOTAL, DisputedField.SUBTOTAL, DisputedField.TAX)


def vendor_text(value: str | None) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKC", value or "").casefold() if c.isalnum()
    )


def vendor_key(value: str | None) -> IdempotencyRequestFingerprint | None:
    name = vendor_text(value)
    return (
        IdempotencyRequestFingerprint(hashlib.sha256(name.encode()).hexdigest())
        if name
        else None
    )


def local_day_limit(today: date, days: int = 3653) -> date:
    return date.fromordinal(max(1, today.toordinal() - days))


def tax_id(value: str | None) -> str | None:
    """Conservative format checks. Unknown formats remain unverified."""
    if not value:
        return None
    raw = unicodedata.normalize("NFKC", value).upper().strip()
    if re.fullmatch(r"[0-9]{2}-[0-9]{7}", raw):
        return raw
    compact = re.sub(r"[\s.\-]", "", raw)
    formats = {
        "IT": r"[0-9]{11}",
        "DE": r"[0-9]{9}",
        "FR": r"[A-Z0-9]{2}[0-9]{9}",
        "ES": r"[A-Z0-9][0-9]{7}[A-Z0-9]",
        "GB": r"[0-9]{9}(?:[0-9]{3})?",
        "GE": r"[0-9]{9}",
        "US": r"[0-9]{9}",
        "NL": r"[0-9]{9}B[0-9]{2}",
    }
    pattern = formats.get(compact[:2])
    return compact if pattern and re.fullmatch(pattern, compact[2:]) else None


def choice_text(fields: AccountingFields, field: DisputedField) -> str | None:
    value = getattr(fields, FIELD_NAMES[field])
    if value is None:
        return None
    if field in MONEY_FIELDS:
        return (
            format(
                Decimal(int(value)).scaleb(-get_currency_precision(fields.currency)),
                "f",
            )
            if fields.currency
            else None
        )
    return str(value)
