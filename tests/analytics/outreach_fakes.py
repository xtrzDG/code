"""A fake of the team's outreach notices that records what it was told."""

from app.contracts.analytics import OutreachNoticeFacilitatorContract
from app.schemas.domain.users import UserDocument
from app.schemas.dto.outreach_notices import OutreachDailySummary, PaymentNotice
from app.schemas.typings.platform.constrained_integers import ProcessedItemCount


class RecordingOutreachNotices(OutreachNoticeFacilitatorContract):
    """Keeps every announced sign-up, payment and daily summary."""

    def __init__(self) -> None:
        self.signups: list[UserDocument] = []
        self.payments: list[PaymentNotice] = []
        self.summaries: list[OutreachDailySummary] = []

    def announce_signup(self, user: UserDocument) -> None:
        self.signups.append(user)

    def announce_payment(self, notice: PaymentNotice) -> None:
        self.payments.append(notice)

    def send_daily_summary(self, summary: OutreachDailySummary) -> ProcessedItemCount:
        self.summaries.append(summary)
        return ProcessedItemCount(1)
