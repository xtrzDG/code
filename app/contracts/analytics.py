"""
The use cases' one line into the founder's product analytics, and the
team's notices of new owners and their payments.
"""

from typing import Protocol

from app.contracts.facilitator_contract import FacilitatorContract
from app.schemas.domain.users import UserDocument
from app.schemas.dto.analytics.product_event_drafts import ProductEventDraft
from app.schemas.dto.outreach_notices import OutreachDailySummary, PaymentNotice
from app.schemas.typings.platform.constrained_integers import ProcessedItemCount


class RecordProductEventFacilitatorContract(FacilitatorContract, Protocol):
    def record(self, *events: ProductEventDraft) -> None:
        """
        Store the product events the step produced (none is fine). A
        once-only step gets the id derived from its subject, so recording it
        again changes nothing. Never raises: analytics must not fail the
        owner's action; a lost once-only step comes back with the daily
        reconciliation.
        """
        raise NotImplementedError


class OutreachNoticeFacilitatorContract(FacilitatorContract, Protocol):
    """
    The platform team's notice of each new sign-up and each paid payment
    (to PLATFORM_ALERT_EMAILS and PLATFORM_ALERT_TELEGRAM_CHAT_IDS), and
    the daily outreach summary (to PLATFORM_ALERT_EMAILS only).
    """

    def announce_signup(self, user: UserDocument) -> None:
        """
        Queue the notice of a new account: its sign-in e-mail or phone and
        the link it came by. Never raises: a notice must not fail a sign-up.
        """
        raise NotImplementedError

    def announce_payment(self, notice: PaymentNotice) -> None:
        """
        Queue the notice of a payment: the business, the amount and the
        provider's mode. Never raises: a notice must not fail a payment.
        """
        raise NotImplementedError

    def send_daily_summary(self, summary: OutreachDailySummary) -> ProcessedItemCount:
        """
        Queue the day's outreach summary e-mail to each address of
        PLATFORM_ALERT_EMAILS and log how many (none: nothing is queued and
        a warning says so); how many were queued. Never raises.
        """
        raise NotImplementedError
