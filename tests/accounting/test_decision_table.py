import json
from datetime import date

import pytest

from app.schemas.constants.accounting import (
    AccountingKind,
    DisputedField,
    DocumentReviewState,
)
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.typings.accounting.constrained_strings import DocumentValue
from app.utilities.accounting.decision import decide
from app.utilities.accounting.normalization import tax_id

TODAY = date(2026, 12, 12)
BASE = {
    "vendor": "Café test",
    "currency": "EUR",
    "amount_minor": 12500,
    "document_date": "2026-12-10",
    "subtotal_minor": 10000,
    "tax_minor": 2500,
}


def reading(**changes: object) -> Reading:
    return Reading.model_validate_json(
        json.dumps({"kind": "invoice", "fields": {**BASE, **changes}})
    )


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"document_date": "2026-12-13"}, DisputedField.DOCUMENT_DATE),
        ({"document_date": "2010-12-11"}, DisputedField.DOCUMENT_DATE),
        ({"due_date": "2026-12-10"}, DisputedField.DUE_DATE),
        ({"expiry_date": "2026-12-09"}, DisputedField.EXPIRY_DATE),
        ({"tax_minor": 2000}, DisputedField.TOTAL),
    ],
)
def test_invalid_agreement_asks_only_the_failing_check(
    changes: dict[str, object], field: DisputedField
) -> None:
    source = reading(**changes)
    result = decide(
        source, source, today=TODAY, strict=False, duplicate=False, resolved={}
    )
    assert result.state is DocumentReviewState.NEEDS_ONE_ANSWER
    assert result.question and result.question.field is field


@pytest.mark.parametrize(
    ("change", "value", "field"),
    [
        ("amount_minor", 12510, DisputedField.TOTAL),
        ("subtotal_minor", 10010, DisputedField.SUBTOTAL),
        ("tax_minor", 2510, DisputedField.TAX),
        ("currency", "GBP", DisputedField.CURRENCY),
        ("document_date", "2026-12-09", DisputedField.DOCUMENT_DATE),
        ("expiry_date", "2027-02-01", DisputedField.EXPIRY_DATE),
        ("due_date", "2026-12-31", DisputedField.DUE_DATE),
    ],
)
def test_disagreement_shows_only_observed_alternatives(
    change: str, value: object, field: DisputedField
) -> None:
    result = decide(
        reading(),
        reading(**{change: value}),
        today=TODAY,
        strict=True,
        duplicate=False,
        resolved={},
    )
    assert result.question and result.question.field is field
    assert result.state is DocumentReviewState.NEEDS_ONE_ANSWER
    assert all(option.value for option in result.question.options)


def test_rounding_optional_fields_normalisation_and_identifier_formats() -> None:
    first = reading(tax_minor=2501, category="other", tax_id="DE 123 456 789")
    second = reading(
        vendor="Cafe\u0301 TEST", tax_minor=2501, category="rent", tax_id="de123456789"
    )
    regular = decide(
        first, second, today=TODAY, strict=False, duplicate=False, resolved={}
    )
    assert regular.state is DocumentReviewState.AUTO_ACCEPTED
    assert regular.fields.category is None and regular.fields.vendor == "Café test"
    assert regular.fields.tax_id == "DE123456789"
    strict = decide(
        first, second, today=TODAY, strict=True, duplicate=False, resolved={}
    )
    assert strict.question and strict.question.field is DisputedField.TOTAL
    for malformed in ("AB12", "DE123", "ES@@@", None):
        assert tax_id(malformed) is None
    assert tax_id("12-3456789") == "12-3456789"
    unverified = reading(tax_id="DE123")
    assert (
        decide(
            unverified,
            unverified,
            today=TODAY,
            strict=True,
            duplicate=False,
            resolved={},
        ).fields.tax_id
        is None
    )


def test_missing_critical_facts_and_mixed_currencies_never_auto_accept() -> None:
    missing = reading(
        currency=None, amount_minor=None, subtotal_minor=None, tax_minor=None
    )
    result = decide(
        missing, missing, today=TODAY, strict=True, duplicate=False, resolved={}
    )
    assert result.state is DocumentReviewState.UNREADABLE
    permit = missing.model_copy(update={"kind": AccountingKind.PERMIT})
    assert (
        decide(
            permit, permit, today=TODAY, strict=True, duplicate=False, resolved={}
        ).state
        is DocumentReviewState.AUTO_ACCEPTED
    )
    mixed = Reading.model_validate_json(
        reading()
        .model_dump_json()
        .replace('"currencies":[]', '"currencies":["EUR","USD"]')
    )
    result = decide(
        mixed, mixed, today=TODAY, strict=False, duplicate=False, resolved={}
    )
    assert result.question and result.question.field is DisputedField.CURRENCY


def test_several_bad_fields_are_resolved_one_at_a_time() -> None:
    source = reading(
        document_date="2000-01-01", due_date="1999-12-31", amount_minor=14000
    )
    resolved: dict[DisputedField, DocumentValue] = {}
    for expected in (
        DisputedField.DOCUMENT_DATE,
        DisputedField.DUE_DATE,
        DisputedField.TOTAL,
    ):
        decision = decide(
            source, source, today=TODAY, strict=True, duplicate=False, resolved=resolved
        )
        assert decision.question and decision.question.field is expected
        resolved[expected] = DocumentValue("first")
    assert (
        decide(
            source, source, today=TODAY, strict=True, duplicate=False, resolved=resolved
        ).state
        is DocumentReviewState.REVIEWED
    )
