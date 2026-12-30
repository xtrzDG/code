"""Evaluate labelled originals and reject stale, ungrounded or uninformative replays."""

import json
import shutil
from pathlib import Path

import pikepdf
import pytest
from PIL import Image

from app.schemas.constants.accounting import DisputedField
from scripts.run_document_evals import ROOT, evaluate, main, sufficient_precision


def copy_case(tmp_path: Path, slug: str = "paper-invoice") -> Path:
    cases = json.loads((ROOT / "cases.json").read_text())
    case = next(item for item in cases if item["id"] == slug)
    (tmp_path / "cases.json").write_text(json.dumps([case]))
    for group, name in [("sources", case["source"]), ("cassettes", f"{slug}.json")]:
        (tmp_path / group).mkdir()
        shutil.copyfile(ROOT / group / name, tmp_path / group / name)
    return tmp_path


def test_replay_matches_labels_and_abstains_on_foreign_currency_and_bad_totals() -> (
    None
):
    report = evaluate(ROOT)
    assert report.failures == []
    assert report.documents == 12
    assert report.without_owner == 6 and report.without_owner_share == 0.5
    assert report.correct_fields == report.emitted_fields == 44
    assert report.labelled_fields == 83
    assert report.field_coverage == pytest.approx(44 / 83)
    assert report.by_field["amount_minor"].emitted == 4
    assert report.by_field["tax_minor"].correct == 4  # zero is a printed fact
    outcomes = {case.id: case for case in report.cases}
    assert outcomes["mixed-currency"].question is DisputedField.CURRENCY
    assert outcomes["bad-arithmetic"].question is DisputedField.TOTAL
    assert outcomes["second-paper-upload"].question is DisputedField.DUPLICATE
    assert outcomes["missing-date"].state == "unreadable"


def test_a_spurious_automatic_value_is_a_false_positive(tmp_path: Path) -> None:
    corpus = copy_case(tmp_path)
    path = corpus / "cases.json"
    cases = json.loads(path.read_text())
    del cases[0]["labels"]["tax_id"]
    cases[0]["labels"]["expiry_date"] = "2027-12-03"
    path.write_text(json.dumps(cases))
    report = evaluate(corpus)
    assert report.failures
    assert report.correct_fields == report.emitted_fields - 1
    assert report.cases[0].wrong == ["tax_id"]
    assert report.cases[0].missed_labels == ["expiry_date"]
    assert report.by_field["tax_id"].emitted == 1
    assert report.by_field["expiry_date"].emitted == 0


def test_an_abstaining_corpus_cannot_pass_with_no_auto_fields(tmp_path: Path) -> None:
    corpus = copy_case(tmp_path, "disputed-total")
    report = evaluate(corpus)
    assert report.precision is None and report.emitted_fields == 0
    assert report.without_owner == 0 and report.failures
    target = tmp_path / "output" / "result.json"
    assert main(["--corpus", str(corpus), "--output", str(target)]) == 1
    assert json.loads(target.read_text())["failures"] == report.failures


@pytest.mark.parametrize(
    "correct,emitted,passes",
    [(0, 0, False), (98, 100, False), (99, 100, True), (100, 100, True)],
)
def test_minimum_precision_uses_integer_counts(
    correct: int, emitted: int, passes: bool
) -> None:
    assert sufficient_precision(correct, emitted) is passes


def test_a_changed_source_cannot_reuse_old_ground_truth_and_readings(
    tmp_path: Path,
) -> None:
    corpus = copy_case(tmp_path)
    (corpus / "sources" / "paper-invoice.pdf").write_bytes(b"another original")
    assert main(["--corpus", str(corpus)]) == 2


def test_second_reader_cannot_replay_the_first_prompt(tmp_path: Path) -> None:
    corpus = copy_case(tmp_path)
    cassette = corpus / "cassettes" / "paper-invoice.json"
    data = json.loads(cassette.read_text())
    readings = data["readings"]
    readings["verifier"]["instructions_sha256"] = readings["primary"][
        "instructions_sha256"
    ]
    cassette.write_text(json.dumps(data))
    # The SDK rethrows an unexpected request as an application error.
    assert main(["--corpus", str(corpus)]) == 2


def test_sources_are_readable_pdfs_and_raster_documents() -> None:
    for path in (ROOT / "sources").iterdir():
        if path.suffix == ".pdf":
            with pikepdf.Pdf.open(path) as document:
                assert len(document.pages) == 1
                assert (
                    b"SYNTHETIC WORKSHOP DOCUMENT"
                    in document.pages[0].Contents.read_bytes()
                )
        else:
            with Image.open(path) as photo:
                assert photo.size == (760, 900)
                photo.load()


def test_generated_layouts_expose_correlated_errors_and_count_them(
    tmp_path: Path,
) -> None:
    from evals.documents.variants import SAMPLE_SIZE, write_variants

    write_variants(tmp_path)
    report = evaluate(tmp_path)
    assert report.documents == SAMPLE_SIZE
    assert report.states == {
        "auto_accepted": 204,
        "needs_one_answer": 30,
        "unreadable": 6,
    }
    assert report.without_owner_share == pytest.approx(0.85)
    assert report.cases[35].question is DisputedField.TOTAL
    assert report.cases[-1].state == "auto_accepted"
    assert report.cases[-1].wrong == ["amount_minor"]
    assert report.emitted_fields - report.correct_fields == 1
    assert (
        report.by_field["amount_minor"].emitted
        - report.by_field["amount_minor"].correct
        == 1
    )
    assert report.failures == []
    cases = json.loads((tmp_path / "cases.json").read_text())
    assert cases[32]["source_sha256"] == cases[37]["source_sha256"]
