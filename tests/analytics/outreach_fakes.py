"""A fake of the team's outreach notices that records what it was told."""

from app.contracts.analytics import OutreachNoticeFacilitatorContract
from app.schemas.domain.users import UserDocument
from app.schemas.dto.outreach_notices import PaymentNotice


class RecordingOutreachNotices(OutreachNoticeFacilitatorContract):
    """Keeps every announced sign-up and payment."""

    def __init__(self) -> None:
        self.signups: list[UserDocument] = []
        self.payments: list[PaymentNotice] = []

    def announce_signup(self, user: UserDocument) -> None:
        self.signups.append(user)

    def announce_payment(self, notice: PaymentNotice) -> None:
        self.payments.append(notice)
