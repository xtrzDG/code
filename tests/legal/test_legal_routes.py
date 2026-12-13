"""
GET /v1/legal/subprocessors and GET /v1/legal/{terms|privacy|cookies}:
public, in the language asked for (else its base language, else English),
the version in force by the day, a later version announced ahead.
"""

from pathlib import Path

from tests.legal.legal_http import build_legal_client
from tests.legal.legal_world import (
    ORIGINAL_ENTRIES,
    Clock,
    announced_entry,
    retiring_entry,
)


def test_the_sub_processor_list_in_the_language_asked_for() -> None:
    client = build_legal_client(Clock("2026-10-06"))

    english = client.get("/v1/legal/subprocessors")
    italian = client.get("/v1/legal/subprocessors", params={"language": "it-IT"})
    russian = client.get("/v1/legal/subprocessors", params={"language": "ru-RU"})
    georgian = client.get(
        "/v1/legal/subprocessors", headers={"Accept-Language": "ka,en;q=0.5"}
    )

    assert english.status_code == 200
    assert english.headers["cache-control"] == "public, max-age=300"
    body = english.json()
    assert body["language"] == "en"
    assert body["as_of"] == "2026-10-06"
    assert body["notice_days"] == 30
    assert [item["key"] for item in body["subprocessors"]][:2] == [
        "openai",
        "elevenlabs",
    ]
    assert body["subprocessors"][0] == {
        "key": "openai",
        "name": "OpenAI",
        "purpose": (
            "Language model that writes the assistant's replies, checks them "
            "against the Client's facts, summarises conversations, transcribes "
            "customers' voice notes, grades the assistant's automatic checks "
            "and a small sample of real conversations, and reads the documents "
            "an owner uploads when the Client uses Documents"
        ),
        "personal_data": (
            "Messages and voice notes, the Client's knowledge, booking details, "
            "uploaded documents"
        ),
        "location": (
            "EU data residency where enabled for the Provider's project; "
            "otherwise the United States"
        ),
        "transfer_mechanisms": ["eea_processing", "standard_contractual_clauses"],
        "transfer": "Processed in the EEA; standard contractual clauses (2021)",
        "added_on": "2026-10-01",
        "removed_on": None,
        "is_in_force": True,
    }
    # Anthropic as the judge of a sample of real conversations (announced on
    # 2026-10-06), OpenAI embeddings for the knowledge search across
    # languages and Stripe for owners in the EU, the US and Israel (both
    # announced on 2026-10-23), each in force 30 days later.
    assert [
        (change["key"], change["notice_from"]) for change in body["upcoming_changes"]
    ] == [
        ("anthropic_quality_review-added-2026-11-05", "2026-10-06"),
        ("openai_knowledge_search-added-2026-11-22", "2026-10-23"),
        ("stripe-added-2026-11-22", "2026-10-23"),
    ]
    # Italian is a list language, but the entries carry no Italian text
    # yet, so each cell reads English; Russian is a cabinet language again
    # and its entries have Russian texts; Georgian reads the English list.
    assert italian.json()["language"] == "it"
    assert italian.json()["subprocessors"][0]["purpose"].startswith("Language model")
    # The safeguards are worded by the list itself, so Italian has them.
    assert italian.json()["subprocessors"][0]["transfer"] == (
        "Trattamento nel SEE; clausole contrattuali standard (2021)"
    )
    assert russian.json()["language"] == "ru"
    assert russian.json()["subprocessors"][0]["purpose"].startswith("Языковая модель")
    assert georgian.json()["language"] == "en"


def test_announced_changes_show_when_owners_hear_of_them() -> None:
    entries = (
        retiring_entry(removed_on="2027-01-01", announced_on="2026-11-15"),
        *ORIGINAL_ENTRIES[1:],
        announced_entry("mailbox", added_on="2026-12-01", announced_on="2026-10-20"),
    )
    client = build_legal_client(Clock("2026-10-25"), entries=entries)

    body = client.get("/v1/legal/subprocessors", params={"language": "de"}).json()

    assert body["language"] == "en"
    mailbox = next(item for item in body["subprocessors"] if item["key"] == "mailbox")
    assert mailbox["is_in_force"] is False
    assert [
        (change["key"], change["kind"], change["name"], change["notice_from"])
        for change in body["upcoming_changes"]
    ] == [
        ("mailbox-added-2026-12-01", "added", "Mailbox EU", "2026-11-01"),
        (
            "openai-removed-2027-01-01",
            "removed",
            "OpenAI",
            "2026-12-02",
        ),
    ]


def test_a_sub_processor_that_left_is_gone_from_the_list() -> None:
    entries = (
        retiring_entry(removed_on="2027-01-01", announced_on="2026-11-15"),
        *ORIGINAL_ENTRIES[1:],
    )
    client = build_legal_client(Clock("2027-01-01"), entries=entries)

    body = client.get("/v1/legal/subprocessors").json()

    assert "openai" not in {item["key"] for item in body["subprocessors"]}
    assert body["upcoming_changes"] == []


def test_the_terms_in_force_are_english_whatever_language_is_asked_for() -> None:
    client = build_legal_client(Clock("2026-10-05"))

    terms = client.get("/v1/legal/terms", params={"language": "it"})
    privacy = client.get("/v1/legal/privacy", headers={"Accept-Language": "ka"})
    cookies = client.get("/v1/legal/cookies", params={"language": "ru-RU"})

    assert terms.status_code == 200
    body = terms.json()
    assert body["kind"] == "terms"
    assert body["version"] == "2026-10-05"
    # Italian is a cabinet language, but its DPA is still a draft: English.
    assert body["language"] == "en"
    assert "en" in body["available_languages"]
    assert "it" not in body["available_languages"]
    assert body["title"] == "Terms of Service"
    assert body["text"].startswith("# Terms of Service")
    assert body["has_placeholders"] is True
    # The completed version is announced before its day.
    assert body["upcoming_version"] == "2026-12-14"
    assert privacy.json()["language"] == "en"
    assert privacy.json()["title"] == "Privacy Policy"
    assert cookies.json()["language"] == "en"
    assert cookies.json()["title"] == "Cookie Statement"


def test_no_text_before_the_first_version_and_unknown_documents() -> None:
    client = build_legal_client(Clock("2026-10-04"))

    assert client.get("/v1/legal/terms").status_code == 404
    assert client.get("/v1/legal/refunds").status_code == 404
    assert (
        client.get("/v1/legal/terms", params={"version": "2030-01-01"}).status_code
        == 404
    )
    assert client.get("/v1/legal/terms", params={"version": "soon"}).status_code == 422
    assert client.get("/v1/legal/terms", params={"language": "!!"}).status_code == 422


def test_a_published_later_version_is_announced_and_readable(tmp_path: Path) -> None:
    (tmp_path / "terms-2026-10-05.en.md").write_text("# Terms\n\nOld.", "utf-8")
    (tmp_path / "terms-2026-12-01.en.md").write_text(
        "# Terms\n\nNew, see [the help](https://example.com).", "utf-8"
    )
    client = build_legal_client(Clock("2026-11-10"), documents=tmp_path)

    current = client.get("/v1/legal/terms").json()
    ahead = client.get("/v1/legal/terms", params={"version": "2026-12-01"}).json()
    later = build_legal_client(Clock("2026-12-01"), documents=tmp_path)

    assert current["version"] == "2026-10-05"
    assert current["upcoming_version"] == "2026-12-01"
    assert current["has_placeholders"] is False
    assert ahead["text"].startswith("# Terms\n\nNew")
    # A Markdown link is not a field to fill.
    assert ahead["has_placeholders"] is False
    assert ahead["upcoming_version"] is None
    assert later.get("/v1/legal/terms").json()["version"] == "2026-12-01"
