"""
Courtesy translations of the legal texts: a file `<doc>-<date>.<lang>.md`
beside the English one of the same version is served to a reader of that
language, the English text stays the binding one (a translation alone
never puts a version in force) and the DPA accepted is the English text.
The fixtures live here, never in docs/legal (published.json fingerprints
every file there).
"""

from pathlib import Path

from app.registries.legal.legal_document_registry import LegalDocumentRegistry
from app.schemas.typings.compliance.constrained_strings import DpaDocumentVersion
from app.schemas.typings.localization.constrained_strings import LanguageTag
from tests.legal.legal_http import build_legal_client
from tests.legal.legal_world import Clock

IN_FORCE: str = "2026-10-05"


def write_texts(directory: Path) -> Path:
    files: dict[str, str] = {
        f"privacy-{IN_FORCE}.en.md": "# Privacy Policy\n\nThe binding text.",
        f"privacy-{IN_FORCE}.es.md": "# Política de privacidad\n\nLa traducción.",
        f"privacy-{IN_FORCE}.ru.md": "# Политика конфиденциальности\n\nПеревод.",
        # An older version's translation stays with its version.
        "terms-2026-09-01.en.md": "# Terms\n\nOld.",
        "terms-2026-09-01.fr.md": "# Conditions\n\nAncienne.",
        f"terms-{IN_FORCE}.en.md": "# Terms\n\nCurrent.",
        # A translation without its English text is no version at all.
        "cookies-2026-10-01.en.md": "# Cookies\n\nIn force.",
        "cookies-2026-10-04.it.md": "# Cookie\n\nSolo traduzione.",
    }
    for name, text in files.items():
        (directory / name).write_text(text, encoding="utf-8")
    return directory


def test_the_translation_of_the_version_in_force_is_served(tmp_path: Path) -> None:
    client = build_legal_client(Clock(IN_FORCE), documents=write_texts(tmp_path))

    spanish = client.get("/v1/legal/privacy", params={"language": "es-MX"}).json()
    russian = client.get("/v1/legal/privacy", headers={"Accept-Language": "ru"}).json()
    english = client.get("/v1/legal/privacy", params={"language": "en"}).json()

    assert spanish["language"] == "es"
    assert spanish["version"] == IN_FORCE
    assert spanish["title"] == "Política de privacidad"
    assert spanish["available_languages"] == ["en", "es", "ru"]
    assert russian["language"] == "ru"
    assert russian["text"].endswith("Перевод.")
    assert english["language"] == "en"
    assert english["text"].endswith("The binding text.")


def test_a_language_without_a_translation_reads_english(tmp_path: Path) -> None:
    client = build_legal_client(Clock(IN_FORCE), documents=write_texts(tmp_path))

    french = client.get("/v1/legal/privacy", params={"language": "fr"}).json()

    assert french["language"] == "en"
    assert french["title"] == "Privacy Policy"


def test_a_new_english_version_reads_english_until_it_is_translated(
    tmp_path: Path,
) -> None:
    client = build_legal_client(Clock(IN_FORCE), documents=write_texts(tmp_path))

    current = client.get("/v1/legal/terms", params={"language": "fr"}).json()
    older = client.get(
        "/v1/legal/terms", params={"language": "fr", "version": "2026-09-01"}
    ).json()

    assert current["version"] == IN_FORCE
    assert current["language"] == "en"
    assert older["language"] == "fr"
    assert older["text"].endswith("Ancienne.")


def test_a_translation_alone_puts_no_version_in_force(tmp_path: Path) -> None:
    client = build_legal_client(Clock(IN_FORCE), documents=write_texts(tmp_path))

    cookies = client.get("/v1/legal/cookies", params={"language": "it"}).json()
    asked = client.get(
        "/v1/legal/cookies", params={"language": "it", "version": "2026-10-04"}
    )

    assert cookies["version"] == "2026-10-01"
    assert cookies["language"] == "en"
    assert cookies["upcoming_version"] is None
    assert asked.status_code == 404


def test_a_dpa_translation_is_read_and_english_is_what_owners_accept(
    tmp_path: Path,
) -> None:
    (tmp_path / "dpa-2026-10-06.en.md").write_text("# DPA\n\nBinding.", "utf-8")
    (tmp_path / "dpa-2026-10-06.fr.md").write_text("# Accord\n\nTraduit.", "utf-8")
    registry = LegalDocumentRegistry(tmp_path)
    version = DpaDocumentVersion("2026-10-06")

    french = registry.find_dpa(version, LanguageTag("fr"))
    accepted = registry.find_dpa(version, LanguageTag("en"))

    assert french is not None
    assert french.language == "fr"
    assert french.available_languages == ["en", "fr"]
    assert accepted is not None
    assert accepted.language == "en"
    assert accepted.text.endswith("Binding.")
