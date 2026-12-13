"""Score offline receptionist turns against labelled reference cases."""

import argparse
import json
import re
from pathlib import Path
from typing import cast

from pydantic import BaseModel, ConfigDict

CORPUS = Path(__file__).resolve().parents[1] / "evals" / "voice-reception"


class Identified(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: str


class Case(Identified):
    language: str
    caller: str
    criterion: str
    required_phrases: list[str]
    forbidden_phrases: list[str]
    expected_tools: list[str]
    expected_numbers: list[str]


class Turn(Identified):
    response: str
    tools: list[str]


def load_records[T: Identified](path: Path, model: type[T]) -> dict[str, T]:
    records: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(records, list) or not records:
        raise ValueError(f"Expected a nonempty sequence in {path.name}")
    result: dict[str, T] = {}
    for record in cast(list[object], records):
        item = model.model_validate(record)
        key = item.id
        if key in result:
            raise ValueError(f"Duplicate scenario: {key}")
        result[key] = item
    return result


def score(case: Case, turn: Turn) -> list[str]:
    words = turn.response.casefold()
    failures: list[str] = []
    if not 1 <= len(words.split()) <= 32 or words.count("?") > 1:
        failures.append("not a short, single follow-up")
    if not all(phrase.casefold() in words for phrase in case.required_phrases):
        failures.append(
            f"missing expected response in {case.language}: {case.criterion}"
        )
    if any(phrase.casefold() in words for phrase in case.forbidden_phrases):
        failures.append("inappropriate tone, unverified promise or personal detail")
    if re.findall(r"\d+(?:[.,]\d+)?", words) != case.expected_numbers:
        failures.append("unverified or missing numeric fact")
    if turn.tools != case.expected_tools:
        failures.append("unexpected or missing tool action")
    return failures


def replay(path: Path) -> dict[str, list[str]]:
    cases = load_records(CORPUS / "cases.json", Case)
    turns = load_records(path, Turn)
    if cases.keys() != turns.keys():
        raise ValueError("A replay must cover every reference case exactly once")
    return {key: score(case, turns[key]) for key, case in cases.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, default=CORPUS / "synthetic-replay.json")
    results = replay(parser.parse_args().replay)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return int(any(results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
