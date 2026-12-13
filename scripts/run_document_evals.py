"""Replay the two document readings offline and measure the automatic decisions."""

import argparse
import base64
import hashlib
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, cast

import httpx2
import openai
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr, ValidationError

from app.adapters.llm.accounting_extraction_adapter import AccountingExtractionAdapter
from app.clients.openai.openai_responses_client import OpenAiResponsesClient
from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DisputedField,
    DocumentReviewState,
)
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.exceptions.base_exception import ApplicationError
from app.schemas.typings.assistants.constrained_strings import LlmModelId
from app.schemas.typings.channels.constrained_strings import PublicBaseUrl
from app.utilities.accounting.decision import Decision, decide
from evals.documents.metrics import CaseScore, EvalReport, Score, summary
from evals.documents.variants import write_variants

ROOT = Path(__file__).resolve().parents[1] / "evals" / "documents"
TODAY = date(2026, 12, 12)
REPLAY_URL = PublicBaseUrl("https://accounting-replay.invalid/v1")
MIN_PRECISION_PERCENT = 99
MEDIA = {
    ".pdf": AccountingMediaType.PDF,
    ".png": AccountingMediaType.PNG,
    ".jpg": AccountingMediaType.JPEG,
}
type FieldValue = StrictInt | StrictStr
type Role = Literal["primary", "verifier"]


class Case(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    source: str = Field(pattern=r"^[a-z0-9-]+\.(pdf|png|jpg)$")
    source_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    strict: bool
    duplicate: bool
    expected_state: DocumentReviewState
    expected_question: DisputedField | None
    labels: dict[str, FieldValue]


class RecordedResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: str
    instructions_sha256: str
    response: dict[str, object]


class Cassette(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_sha256: str
    schema_sha256: str
    readings: dict[Role, RecordedResponse]


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def replay(case: Case, corpus: Path) -> Decision:
    source = (corpus / "sources" / case.source).read_bytes()
    cassette = Cassette.model_validate_json(
        (corpus / "cassettes" / f"{case.id}.json").read_bytes()
    )
    if (
        sha(source) != case.source_sha256
        or cassette.source_sha256 != case.source_sha256
    ):
        raise ValueError(f"{case.id}: source differs from its labels or readings")
    if set(cassette.readings) != {"primary", "verifier"}:
        raise ValueError(f"{case.id}: both blind readings are required")
    if (
        cassette.readings["primary"].instructions_sha256
        == cassette.readings["verifier"].instructions_sha256
    ):
        raise ValueError(f"{case.id}: the readers need distinct recorded prompts")
    media = MEDIA[Path(case.source).suffix]
    data = f"data:{media.value};base64,{base64.b64encode(source).decode('ascii')}"
    part = (
        {"type": "input_file", "filename": "document.pdf", "file_data": data}
        if media is AccountingMediaType.PDF
        else {"type": "input_image", "image_url": data}
    )
    pending: list[Role] = ["primary", "verifier"]

    def respond(request: httpx2.Request) -> httpx2.Response:
        if not pending or request.url.path != "/v1/responses":
            raise ValueError(f"{case.id}: unexpected API request")
        role = pending.pop(0)
        entry = cassette.readings[role]
        body = json.loads(request.content)
        if (
            body.get("input") != [{"role": "user", "content": [part]}]
            or body.get("store") is not False
            or body.get("previous_response_id")
            or body.get("conversation")
            or body.get("tools")
        ):
            raise ValueError(
                f"{case.id}/{role}: expected only a fresh copy of the source"
            )
        instructions = body.get("instructions", "")
        text_format = json.dumps(body.get("text", {}).get("format"), sort_keys=True)
        if (
            body.get("model") != entry.model
            or entry.response.get("model") != entry.model
            or sha(instructions.encode()) != entry.instructions_sha256
            or sha(text_format.encode()) != cassette.schema_sha256
        ):
            raise ValueError(
                f"{case.id}/{role}: model, prompt or schema differs from the recording"
            )
        return httpx2.Response(200, json=entry.response)

    # The SDK cannot send traffic: every request, including an unexpected one,
    # terminates in the mock transport. The key is always a fixture.
    with httpx2.Client(transport=httpx2.MockTransport(respond)) as transport:
        sdk = openai.OpenAI(
            api_key="offline-document-replay",
            base_url=str(REPLAY_URL),
            http_client=transport,
            max_retries=0,
        )
        client = OpenAiResponsesClient(
            base_url=REPLAY_URL, project_id=None, sdk_factory=lambda: sdk
        )
        reader = AccountingExtractionAdapter(
            client,
            LlmModelId(cassette.readings["primary"].model),
            LlmModelId(cassette.readings["verifier"].model),
        )
        first = reader.extract(media, source, verifying=False)
        second = reader.extract(media, source, verifying=True)
    if pending:
        raise ValueError(f"{case.id}: the second reading was skipped")
    return decide(
        first,
        second,
        today=TODAY,
        strict=case.strict,
        duplicate=case.duplicate,
        resolved={},
    )


def sufficient_precision(correct: int, emitted: int) -> bool:
    return emitted > 0 and correct * 100 >= MIN_PRECISION_PERCENT * emitted


def evaluate(corpus: Path) -> EvalReport:
    raw = json.loads((corpus / "cases.json").read_bytes())
    if not isinstance(raw, list) or not raw:
        raise ValueError("Expected a nonempty list of labelled cases")
    cases = [Case.model_validate(item) for item in cast(list[object], raw)]
    if len({case.id for case in cases}) != len(cases):
        raise ValueError("Duplicate case id")
    fields = {key: Score() for key in ("kind", *AccountingFields.model_fields)}
    scores: list[CaseScore] = []
    states: Counter[str] = Counter()
    for case in cases:
        if not case.labels or case.labels.keys() - fields.keys():
            raise ValueError(f"{case.id}: empty or unknown source-label fields")
        decision = replay(case, corpus)
        states[decision.state.value] += 1
        # A row held for review only contains proposals. Those values are
        # unavailable to automatic consumers and cannot earn precision credit.
        emitted: dict[str, FieldValue] = {}
        if decision.state is DocumentReviewState.AUTO_ACCEPTED:
            emitted = decision.fields.model_dump(mode="json", exclude_none=True)
            if decision.kind is not AccountingKind.UNKNOWN:
                emitted["kind"] = decision.kind.value
        wrong: list[str] = []
        for key, value in emitted.items():
            fields[key].emitted += 1
            if value == case.labels.get(key):
                fields[key].correct += 1
            else:
                wrong.append(key)
        for key in case.labels:
            fields[key].labelled += 1
        question = decision.question.field if decision.question else None
        scores.append(
            CaseScore(
                id=case.id,
                state=decision.state,
                question=question,
                policy_matches=decision.state is case.expected_state
                and question is case.expected_question,
                wrong=wrong,
                missed_labels=sorted(case.labels.keys() - emitted.keys()),
            )
        )
    correct = sum(field.correct for field in fields.values())
    emitted_count = sum(field.emitted for field in fields.values())
    labelled = sum(field.labelled for field in fields.values())
    covered = sum(
        len(case.labels) - len(score.missed_labels)
        for case, score in zip(cases, scores, strict=True)
    )
    without_owner = states[DocumentReviewState.AUTO_ACCEPTED.value]
    failures = [
        f"{case.id}: unexpected state or question"
        for case in scores
        if not case.policy_matches
    ]
    if not sufficient_precision(correct, emitted_count):
        failures.append(
            "Auto-field precision requires a nonempty sample and at least 99% correct."
        )
    return EvalReport(
        cases=scores,
        documents=len(scores),
        without_owner=without_owner,
        without_owner_share=without_owner / len(scores),
        correct_fields=correct,
        emitted_fields=emitted_count,
        labelled_fields=labelled,
        precision=correct / emitted_count if emitted_count else None,
        field_coverage=covered / labelled if labelled else None,
        by_field=fields,
        states=dict(states),
        failures=failures,
    )


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--generated",
        action="store_true",
        help="Generate the separate reproducible layout and error strata.",
    )
    options = parser.parse_args(arguments)
    try:
        if options.generated:
            with TemporaryDirectory(prefix="document-evals-") as temporary:
                write_variants(Path(temporary))
                report = evaluate(Path(temporary))
        else:
            report = evaluate(options.corpus)
        print(summary(report), file=sys.stderr)
        document = report.model_dump_json(indent=2) + "\n"
        if options.output:
            options.output.parent.mkdir(parents=True, exist_ok=True)
            options.output.write_text(document, encoding="utf-8")
        else:
            sys.stdout.write(document)
    except (ApplicationError, OSError, ValidationError, ValueError) as error:
        print(f"Document eval failed: {error}", file=sys.stderr)
        return 2
    return int(bool(report.failures))


if __name__ == "__main__":
    raise SystemExit(main())
