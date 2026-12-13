"""Compare independent readings and check whether a document can be accepted."""

from dataclasses import dataclass
from datetime import date

from app.schemas.constants.accounting import (
    AccountingKind,
    DisputedField,
    DocumentReviewState,
)
from app.schemas.domain.accounting_decisions import (
    AnswerOption,
    DocumentQuestion,
    Reading,
)
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.typings.accounting.constrained_strings import AnswerKey, DocumentValue
from app.utilities.accounting.normalization import (
    FIELD_NAMES,
    MONEY_FIELDS,
    choice_text,
    local_day_limit,
    tax_id,
    vendor_text,
)


@dataclass(frozen=True)
class Decision:
    fields: AccountingFields
    kind: AccountingKind
    state: DocumentReviewState
    question: DocumentQuestion | None = None


def choice(
    field: DisputedField, first: Reading, second: Reading, *, duplicate: bool = False
) -> DocumentQuestion | None:
    pairs: list[tuple[str, str]]
    if duplicate:
        pairs = [("same", "same_document"), ("separate", "separate_documents")]
    else:
        pairs = []
        for key, reading in (("first", first), ("second", second)):
            value = choice_text(reading.fields, field)
            if value is not None and all(previous != value for _, previous in pairs):
                pairs.append((key, value))
    if not pairs:
        return None
    return DocumentQuestion(
        field=field,
        options=[
            AnswerOption(key=AnswerKey(key), value=DocumentValue(value))
            for key, value in pairs
        ],
        has_crop=any(field in r.evidence for r in (first, second)),
    )


def suspect(
    fields: AccountingFields,
    today: date,
    *,
    strict: bool,
    resolved: dict[DisputedField, DocumentValue],
) -> DisputedField | None:
    if (
        DisputedField.DOCUMENT_DATE not in resolved
        and fields.document_date
        and not local_day_limit(today) <= fields.document_date <= today
    ):
        return DisputedField.DOCUMENT_DATE
    if (
        DisputedField.DUE_DATE not in resolved
        and fields.due_date
        and fields.document_date
        and fields.due_date <= fields.document_date
    ):
        return DisputedField.DUE_DATE
    if (
        DisputedField.EXPIRY_DATE not in resolved
        and fields.expiry_date
        and fields.document_date
        and fields.expiry_date < fields.document_date
    ):
        return DisputedField.EXPIRY_DATE
    if (
        DisputedField.TOTAL not in resolved
        and fields.amount_minor is not None
        and fields.subtotal_minor is not None
        and fields.tax_minor is not None
        and abs(fields.subtotal_minor + fields.tax_minor - fields.amount_minor)
        > (0 if strict else 1)
    ):
        return DisputedField.TOTAL
    return None


def without_money(reading: Reading) -> Reading:
    return reading.model_copy(
        update={
            "fields": reading.fields.model_copy(
                update={FIELD_NAMES[field]: None for field in MONEY_FIELDS}
            )
        }
    )


def money_evidence(
    first: Reading, second: Reading, currency_choice: DocumentValue | None
) -> tuple[Reading, Reading]:
    # Each amount is evidence only in its own currency. A one-source amount
    # needs confirmation even if another currency has the same minor integer.
    if first.fields.currency == second.fields.currency:
        return first, second
    return (
        first if currency_choice == "first" else without_money(first),
        second if currency_choice == "second" else without_money(second),
    )


def decide(
    first: Reading,
    second: Reading,
    *,
    today: date,
    strict: bool,
    duplicate: bool,
    resolved: dict[DisputedField, DocumentValue],
    memory: AccountingFields | None = None,
    supplied_kind: AccountingKind = AccountingKind.UNKNOWN,
) -> Decision:
    first, second = money_evidence(first, second, resolved.get(DisputedField.CURRENCY))
    a, b = first.fields, second.fields
    kind = first.kind if first.kind == second.kind else supplied_kind
    common_vendor = a.vendor if vendor_text(a.vendor) == vendor_text(b.vendor) else None
    clean_tax = tax_id(a.tax_id)
    base: dict[str, object] = {
        "vendor": common_vendor,
        "tax_id": clean_tax if clean_tax == tax_id(b.tax_id) else None,
        "category": a.category if a.category == b.category else None,
    }
    if memory and common_vendor:
        base["category"] = base["category"] or memory.category
        base["tax_id"] = base["tax_id"] or (
            memory.tax_id if not a.tax_id and not b.tax_id else None
        )
    dispute = None
    for field in (
        DisputedField.CURRENCY,
        DisputedField.TOTAL,
        DisputedField.DOCUMENT_DATE,
        DisputedField.SUBTOTAL,
        DisputedField.TAX,
        DisputedField.DUE_DATE,
        DisputedField.EXPIRY_DATE,
    ):
        attr = FIELD_NAMES[field]
        previous = resolved.get(field)
        selected_value = getattr(a if previous == "first" else b, attr)
        if previous in ("first", "second") and selected_value is not None:
            base[attr] = selected_value
        elif getattr(a, attr) == getattr(b, attr):
            base[attr] = getattr(a, attr)
        elif dispute is None:
            dispute = field
    fields = AccountingFields.model_validate(base)
    if duplicate and DisputedField.DUPLICATE not in resolved:
        return Decision(
            fields,
            kind,
            DocumentReviewState.NEEDS_ONE_ANSWER,
            choice(DisputedField.DUPLICATE, first, second, duplicate=True),
        )
    if resolved.get(DisputedField.DUPLICATE) == "same":
        return Decision(fields, kind, DocumentReviewState.DUPLICATE)
    observed = {code for reading in (first, second) for code in reading.currencies}
    if fields.currency:
        observed.add(fields.currency)
    if len(observed) > 1 and DisputedField.CURRENCY not in resolved:
        dispute = DisputedField.CURRENCY
    if dispute:
        question = choice(dispute, first, second)
        if not question:
            return Decision(fields, kind, DocumentReviewState.UNREADABLE)
        return Decision(fields, kind, DocumentReviewState.NEEDS_ONE_ANSWER, question)
    financial = (
        first.has_printed_money
        or second.has_printed_money
        or kind not in (AccountingKind.CONTRACT, AccountingKind.PERMIT)
        or any(getattr(fields, FIELD_NAMES[f]) is not None for f in MONEY_FIELDS)
    )
    if fields.document_date is None or (
        financial and (fields.amount_minor is None or fields.currency is None)
    ):
        return Decision(fields, kind, DocumentReviewState.UNREADABLE)
    check = suspect(fields, today, strict=strict, resolved=resolved)
    if check:
        return Decision(
            fields,
            kind,
            DocumentReviewState.NEEDS_ONE_ANSWER,
            choice(check, first, second),
        )
    state = (
        DocumentReviewState.REVIEWED if resolved else DocumentReviewState.AUTO_ACCEPTED
    )
    return Decision(fields, kind, state)
