from datetime import date

from app.contracts.localization_utilities import LocalizedTextResolverContract
from app.contracts.notifications import (
    StaffAlertFacilitatorContract,
    StaffAlertTextsContract,
)
from app.contracts.owner_emails import OwnerAccountEmailFacilitatorContract
from app.schemas.constants.notifications import DocumentLinkTarget
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.accounting_autopilot import DocumentWeek
from app.schemas.dto.localization import LocalizedText
from app.schemas.dto.notifications.staff_alerts import StaffAlert, StaffAlertBrief
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.schemas.typings.notifications.constrained_strings import (
    PushNotificationTag,
    StaffAlertSubject,
)
from app.schemas.typings.notifications.strings import StaffAlertDetail, StaffAlertTitle
from app.utilities.localization.owner_texts import owner_text

PAYMENT_DUE: LocalizedText = owner_text("accounting.due")
DOCUMENT_EXPIRY: LocalizedText = owner_text("accounting.expiry")
WEEKLY_TITLE: LocalizedText = owner_text("accounting.week_title")
WEEKLY_DETAIL: LocalizedText = owner_text("accounting.week_detail")


class DocumentReminderTexts(StaffAlertTextsContract):
    def __init__(
        self, resolver: LocalizedTextResolverContract, *, expiry: bool
    ) -> None:
        self._resolver = resolver
        self._text = DOCUMENT_EXPIRY if expiry else PAYMENT_DUE

    def detailed(self, language: LanguageTag) -> MessageText:
        return MessageText(str(self._resolver.resolve(self._text, language)))

    def brief(self, language: LanguageTag) -> StaffAlertBrief:
        return StaffAlertBrief(title=StaffAlertTitle(str(self.detailed(language))))


class WeeklyDocumentTexts(StaffAlertTextsContract):
    def __init__(
        self, resolver: LocalizedTextResolverContract, summary: DocumentWeek
    ) -> None:
        self._resolver = resolver
        self._summary = summary

    def detailed(self, language: LanguageTag) -> MessageText:
        template = self._resolver.resolve(WEEKLY_DETAIL, language)
        return MessageText(str(template).format(**self._summary.model_dump()))

    def brief(self, language: LanguageTag) -> StaffAlertBrief:
        title = self._resolver.resolve(WEEKLY_TITLE, language)
        return StaffAlertBrief(
            title=StaffAlertTitle(str(title)),
            detail=StaffAlertDetail(str(self.detailed(language))),
        )


class DocumentReminders:
    def __init__(
        self,
        alerts: StaffAlertFacilitatorContract,
        email: OwnerAccountEmailFacilitatorContract,
        resolver: LocalizedTextResolverContract,
    ) -> None:
        self._alerts = alerts
        self._email = email
        self._resolver = resolver

    def send(
        self,
        business: BusinessDocument,
        row: AccountingDocument,
        date_due: date,
        *,
        expiry: bool,
    ) -> bool:
        kind = "expiry" if expiry else "due"
        marker = f"accounting:{row.id}-{kind}-{date_due.isoformat()}"
        return self._notify(
            business, marker, DocumentReminderTexts(self._resolver, expiry=expiry)
        )

    def weekly(
        self, business: BusinessDocument, summary: DocumentWeek, period: int
    ) -> bool:
        return self._notify(
            business,
            f"accounting:week-{business.id}-{period}",
            WeeklyDocumentTexts(self._resolver, summary),
        )

    def _notify(
        self, business: BusinessDocument, marker: str, texts: StaffAlertTextsContract
    ) -> bool:
        owners = [
            m.user_id for m in business.members if m.role is BusinessMemberRole.OWNER
        ]
        alert = StaffAlert(
            business_id=business.id,
            target=DocumentLinkTarget.DOCUMENTS,
            tag=PushNotificationTag(marker),
            subject=StaffAlertSubject(marker),
            recipient_user_ids=owners,
            contact_channels=[],
        )
        pushed = self._alerts.alert(business, alert, texts)
        emailed = self._email.email_owners(business, alert, texts)
        return bool(pushed or emailed)
