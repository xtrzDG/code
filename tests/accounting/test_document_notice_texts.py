"""Payment, expiry and weekly alerts reach each owner in their cabinet language."""

import pytest

from app.schemas.constants.localization import CABINET_LANGUAGES, CabinetLanguage
from app.schemas.dto.accounting_autopilot import DocumentWeek
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.use_cases.accounting.document_reminders import (
    DocumentReminderTexts,
    WeeklyDocumentTexts,
)
from app.utilities.localization.localized_text_resolver import LocalizedTextResolver
from app.utilities.localization.owner_texts import owner_text


@pytest.mark.parametrize("locale", CABINET_LANGUAGES)
def test_document_alerts_render_their_catalog_texts_and_each_count(
    locale: CabinetLanguage,
) -> None:
    language = LanguageTag(locale.value)
    resolver = LocalizedTextResolver()
    for expiry, key in ((False, "accounting.due"), (True, "accounting.expiry")):
        reminder = DocumentReminderTexts(resolver, expiry=expiry)
        expected = str(owner_text(key).values[language])
        assert str(reminder.brief(language).title) == expected
        assert str(reminder.detailed(language)) == expected

    counts = dict(processed=31, verified=11, questions=13, unreadable=7, retryable=5)
    weekly = WeeklyDocumentTexts(resolver, DocumentWeek.model_validate(counts))
    brief = weekly.brief(language)
    assert str(brief.title) == str(owner_text("accounting.week_title").values[language])
    detail = str(owner_text("accounting.week_detail").values[language]).format(**counts)
    assert str(brief.detail) == detail
    assert str(weekly.detailed(language)) == detail
