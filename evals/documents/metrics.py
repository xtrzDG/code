"""Precision counts for accepted document fields and coverage across all originals."""

from pydantic import BaseModel

from app.schemas.constants.accounting import DisputedField, DocumentReviewState


class Score(BaseModel):
    correct: int = 0
    emitted: int = 0
    labelled: int = 0


class CaseScore(BaseModel):
    id: str
    state: DocumentReviewState
    question: DisputedField | None
    policy_matches: bool
    wrong: list[str]
    missed_labels: list[str]


class EvalReport(BaseModel):
    cases: list[CaseScore]
    documents: int
    without_owner: int
    without_owner_share: float
    correct_fields: int
    emitted_fields: int
    labelled_fields: int
    precision: float | None
    field_coverage: float | None
    by_field: dict[str, Score]
    states: dict[str, int]
    failures: list[str]


def summary(report: EvalReport) -> str:
    price = report.by_field["amount_minor"]
    precision = "undefined" if report.precision is None else f"{report.precision:.2%}"
    coverage = (
        "undefined" if report.field_coverage is None else f"{report.field_coverage:.2%}"
    )
    return (
        f"Automatic precision {report.correct_fields}/{report.emitted_fields} "
        f"({precision}). "
        f"Printed field coverage {coverage} of {report.labelled_fields} labels. "
        f"Without owner {report.without_owner}/{report.documents} "
        f"({report.without_owner_share:.1%}). "
        f"Totals {price.correct}/{price.emitted} correct."
    )
