"""
The backend placeholder guard. Spanish, Russian and French joined the
cabinet with English placeholders that translators replace: the owner text
catalog (app/registries/localization/texts/{es,ru,fr}.json), the frames of
the owner notices written in code (sub-processor changes, data breaches,
the DPA's sub-processor table) and the help center (docs/help/{es,ru,fr}).
These tests fail while any of them is still the English text, except the
few that stay English in every language (same_as_english.py):

    uv run pytest tests/localization/test_placeholder_texts.py

The translations are in; they keep a new or changed text from being left
in English.
"""

import re
from dataclasses import asdict
from pathlib import Path

import pytest

from app.schemas.constants.localization import CabinetLanguage
from app.use_cases.admin.incidents.incident_notices import (
    NOTICE_FRAMES as BREACH_NOTICE_FRAMES,
)
from app.use_cases.legal.subprocessor_notice_texts import (
    NOTICE_FRAMES as SUBPROCESSOR_NOTICE_FRAMES,
)
from app.utilities.legal.subprocessor_table import (
    FROM_LABEL,
    HEADERS,
    TRANSFER_LABELS,
    UNTIL_LABEL,
)
from app.utilities.localization.owner_texts import OWNER_TEXT_CATALOG
from tests.localization.same_as_english import (
    PLACEHOLDER_LANGUAGES,
    SAME_BY_KEY,
    SAME_BY_VALUE,
)

HELP_DIRECTORY: Path = Path(__file__).resolve().parents[2] / "docs" / "help"
STATUS_LINE: re.Pattern[str] = re.compile(r"^status: needs_review\n", re.MULTILINE)


def has_no_words(text: str) -> bool:
    """No letters outside the `{placeholders}`: nothing to translate."""

    return re.search(r"[^\W\d_]", re.sub(r"\{[^}]*\}", " ", text)) is None


def may_stay_english(language: str, key: str, text: str) -> bool:
    return has_no_words(text) or text in SAME_BY_VALUE or key in SAME_BY_KEY[language]


def still_english(language: str, pairs: dict[str, tuple[str, str]]) -> list[str]:
    """The keys whose text (translated, English) is still the English one."""

    return [
        key
        for key, (translated, english) in pairs.items()
        if translated == english and not may_stay_english(language, key, english)
    ]


def report(language: str, left: list[str], total: int) -> str:
    sample: str = "\n".join(left[:40])
    return f"{len(left)} of {total} {language} texts are still English, e.g.:\n{sample}"


@pytest.mark.parametrize("language", PLACEHOLDER_LANGUAGES)
def test_the_owner_text_catalog_is_translated(language: str) -> None:
    english = OWNER_TEXT_CATALOG.files[CabinetLanguage.ENGLISH].texts
    translated = OWNER_TEXT_CATALOG.files[CabinetLanguage(language)].texts
    pairs: dict[str, tuple[str, str]] = {
        str(key): (str(translated.get(key, "")), str(value))
        for key, value in english.items()
    }

    left: list[str] = still_english(language, pairs)

    assert left == [], report(language, left, len(pairs))


def frame_pairs(language: str) -> dict[str, tuple[str, str]]:
    """Every line of the notice frames and the DPA table in code."""

    pairs: dict[str, tuple[str, str]] = {}
    for name, frames in (
        ("breach", BREACH_NOTICE_FRAMES),
        ("subprocessor", SUBPROCESSOR_NOTICE_FRAMES),
    ):
        english: dict[str, str] = asdict(frames["en"])
        for field, text in asdict(frames[language]).items():
            pairs[f"{name}.{field}"] = (str(text), english[field])
    for index, header in enumerate(HEADERS[language]):
        pairs[f"table.header.{index}"] = (header, HEADERS["en"][index])
    for mechanism, label in TRANSFER_LABELS[language].items():
        pairs[f"table.transfer.{mechanism.value}"] = (
            label,
            TRANSFER_LABELS["en"][mechanism],
        )
    pairs["table.from"] = (FROM_LABEL[language], FROM_LABEL["en"])
    pairs["table.until"] = (UNTIL_LABEL[language], UNTIL_LABEL["en"])
    return pairs


@pytest.mark.parametrize("language", PLACEHOLDER_LANGUAGES)
def test_the_owner_notices_written_in_code_are_translated(language: str) -> None:
    pairs: dict[str, tuple[str, str]] = frame_pairs(language)

    left: list[str] = still_english(language, pairs)

    assert left == [], report(language, left, len(pairs))


@pytest.mark.parametrize("language", PLACEHOLDER_LANGUAGES)
def test_the_help_center_is_translated(language: str) -> None:
    english: dict[str, str] = {
        path.name: path.read_text(encoding="utf-8")
        for path in sorted((HELP_DIRECTORY / "en").glob("*.md"))
    }
    left: list[str] = [
        name
        for name, text in english.items()
        if STATUS_LINE.sub("", (HELP_DIRECTORY / language / name).read_text("utf-8"))
        == text
    ]

    assert left == [], report(language, left, len(english))


def test_the_guard_covers_every_new_cabinet_language_and_nothing_else() -> None:
    assert set(PLACEHOLDER_LANGUAGES) == {
        language.value for language in CabinetLanguage
    } - {"en", "it"}
    for language in PLACEHOLDER_LANGUAGES:
        assert language in BREACH_NOTICE_FRAMES
        assert language in SUBPROCESSOR_NOTICE_FRAMES
        assert language in HEADERS
    english = {
        str(value)
        for value in OWNER_TEXT_CATALOG.files[CabinetLanguage.ENGLISH].texts.values()
    }
    table = {label for labels in TRANSFER_LABELS.values() for label in labels.values()}
    assert english | table >= SAME_BY_VALUE
    assert has_no_words("{business} · {reason}")
    assert not has_no_words("{count} min")
