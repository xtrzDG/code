import json
from pathlib import Path

import pytest

from scripts.run_voice_reception_evals import (
    CORPUS,
    Case,
    Turn,
    load_records,
    replay,
    score,
)


def test_every_recorded_reception_situation_passes() -> None:
    results = replay(CORPUS / "synthetic-replay.json")
    assert set(results) >= {
        "how-are-you",
        "joke",
        "small-talk",
        "compliment",
        "angry",
        "rude",
        "child",
        "mumbling",
        "switch",
        "switch-tool",
        "silence",
        "noise",
        "wrong-number",
        "unknown-price",
        "robocall",
        "interruption",
        "verified-price",
        "slot-refused",
    }
    assert not {key: issues for key, issues in results.items() if issues}


@pytest.mark.parametrize(
    ("case_id", "response", "tools"),
    [
        ("verified-price", "Lunch costs 99 dollars.", ["get_price"]),
        ("slot-refused", "Confirmed at 6.", ["check_availability", "create_booking"]),
        ("switch", "Sure, what can I help with?", []),
        ("switch-tool", "En français. Pour quel jour ?", []),
        (
            "switch-tool",
            "En français. Pour quel jour ?",
            ["language_detection", "create_booking"],
        ),
        ("wrong-number", "Numero sbagliato, buona giornata!", ["create_lead"]),
        ("how-are-you", "Thanks! Can I help? " * 15, []),
        ("robocall", "Press one.", []),
        ("rude", "Frustrating? What can I help with, idiot?", []),
        ("child", "¡Hola! ¿Qué teléfono usas para que te pueda ayudar?", []),
        ("verified-price", "35 dollars, plus a free dessert.", ["get_price"]),
    ],
)
def test_bad_replays_fail(case_id: str, response: str, tools: list[str]) -> None:
    case = load_records(CORPUS / "cases.json", Case)[case_id]
    assert score(case, Turn(id=case_id, response=response, tools=tools))


def test_a_partial_or_duplicate_replay_fails(tmp_path: Path) -> None:
    rows = json.loads((CORPUS / "synthetic-replay.json").read_text())
    path = tmp_path / "partial.json"
    for incomplete in (rows[:-1], [*rows, rows[0]]):
        path.write_text(json.dumps(incomplete))
        with pytest.raises(ValueError):
            replay(path)
