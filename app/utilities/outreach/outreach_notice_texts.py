"""
The English notices the platform team gets of each new sign-up and each
paid payment (the founder's outreach; the team works in English). A
sign-up names the account's sign-in e-mail or phone and the link it came
by; a payment the business, the amount and the provider's mode. Neither
names the visitor's browser or address.
"""

from app.schemas.domain.users import UserDocument
from app.schemas.dto.outreach_notices import PaymentNotice
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.schemas.typings.monitoring.strings import PlatformAlertMessage
from app.schemas.typings.platform.constrained_strings import CabinetBaseUrl
from app.utilities.money.money_formatting import format_money

OUTREACH_PAGE_PATH: str = "/admin/outreach"
NONE: str = "-"
TEAM_LANGUAGE: LanguageTag = LanguageTag("en")


def compose_signup_notice(
    user: UserDocument, cabinet_base_url: CabinetBaseUrl | None
) -> PlatformAlertMessage:
    attribution = user.signup_attribution
    contact: object = user.email or user.phone_number or NONE
    lines: list[str] = [
        "NEW SIGN-UP",
        f"Account: {contact}",
        "Business: not created yet (the setup comes next)",
    ]
    if attribution is not None:
        lines += [
            f"Ref: {attribution.referral_code or NONE}",
            f"Source: {attribution.utm_source or NONE}"
            f" / {attribution.utm_medium or NONE}"
            f" / {attribution.utm_campaign or NONE}",
        ]
    else:
        lines.append("Ref: - (no link code)")
    return PlatformAlertMessage("\n".join([*lines, *page_line(cabinet_base_url)]))


def compose_payment_notice(
    notice: PaymentNotice, cabinet_base_url: CabinetBaseUrl | None
) -> PlatformAlertMessage:
    amount: str = (
        NONE if notice.amount is None else format_money(notice.amount, TEAM_LANGUAGE)
    )
    lines: list[str] = [
        "PAYMENT RECEIVED",
        f"Business: {notice.business_name or NONE} ({notice.business_id})",
        f"Amount: {amount}",
        f"Provider: {notice.provider.value}, {mode_text(notice)}",
    ]
    return PlatformAlertMessage("\n".join([*lines, *page_line(cabinet_base_url)]))


def mode_text(notice: PaymentNotice) -> str:
    if notice.is_live_mode is None:
        return "mode unknown"

    return "LIVE" if notice.is_live_mode else "TEST mode (no real money)"


def page_line(cabinet_base_url: CabinetBaseUrl | None) -> list[str]:
    if cabinet_base_url is None:
        return []

    return [f"{str(cabinet_base_url).rstrip('/')}{OUTREACH_PAGE_PATH}"]
