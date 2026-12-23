"""
The founder's daily outreach summary as one e-mail in Russian (the founder
reads it; the subject is "Assistant Workshop: сводка за <date>", easy to
find by search): the period, Stripe's mode now, the campaign visits per
`ref` code, the sign-ups (sign-in e-mail or phone, the link they came by,
their businesses) and the payments (business, amount, live or test). No
visitor's browser, address or country, and never a key.
"""

from datetime import datetime

from app.schemas.constants.payments import PaymentProviderMode
from app.schemas.dto.analytics.outreach_view import (
    OutreachPaymentView,
    OutreachSignupView,
)
from app.schemas.dto.outreach_notices import OutreachDailySummary
from app.schemas.typings.localization.constrained_strings import (
    LanguageTag,
    TimezoneName,
)
from app.schemas.typings.monitoring.strings import PlatformAlertMessage
from app.schemas.typings.platform.constrained_strings import CabinetBaseUrl
from app.utilities.money.money_formatting import format_money
from app.utilities.outreach.outreach_notice_texts import OUTREACH_PAGE_PATH
from app.utilities.outreach.outreach_summary_schedule import SUMMARY_ROW_LIMIT
from app.utilities.scheduling.zoned_time import load_time_zone

SUBJECT_PREFIX: str = "Assistant Workshop: сводка за "
SUMMARY_LANGUAGE: LanguageTag = LanguageTag("ru")
MICROSECONDS_PER_SECOND: int = 1_000_000
MOMENT_FORMAT: str = "%Y-%m-%d %H:%M"
NONE: str = "-"
STRIPE_MODE_TEXT: dict[PaymentProviderMode, str] = {
    PaymentProviderMode.LIVE: "LIVE (реальные деньги)",
    PaymentProviderMode.TEST: "TEST (тестовый режим, без реальных денег)",
    PaymentProviderMode.NOT_CONFIGURED: "не настроен",
}


def compose_daily_summary(
    summary: OutreachDailySummary, cabinet_base_url: CabinetBaseUrl | None
) -> PlatformAlertMessage:
    start: datetime = local_moment(summary.time_zone, int(summary.window_start))
    end: datetime = local_moment(summary.time_zone, int(summary.window_end))
    lines: list[str] = [
        f"{SUBJECT_PREFIX}{end.date().isoformat()}",
        f"Период: {start.strftime(MOMENT_FORMAT)} – {end.strftime(MOMENT_FORMAT)}"
        f" ({summary.time_zone})",
        f"Stripe сейчас: {STRIPE_MODE_TEXT[summary.stripe_mode]}",
        "",
        *visit_lines(summary),
        "",
        *signup_lines(summary.signups),
        "",
        *payment_lines(summary.payments),
    ]
    if cabinet_base_url is not None:
        page: str = f"{str(cabinet_base_url).rstrip('/')}{OUTREACH_PAGE_PATH}"
        lines += ["", f"Страница: {page}"]
    return PlatformAlertMessage("\n".join(lines))


def local_moment(time_zone: TimezoneName, microseconds: int) -> datetime:
    return datetime.fromtimestamp(
        microseconds // MICROSECONDS_PER_SECOND, tz=load_time_zone(time_zone)
    )


def visit_lines(summary: OutreachDailySummary) -> list[str]:
    total: int = sum(int(tally.count) for tally in summary.visits)
    ranked = sorted(
        summary.visits,
        key=lambda tally: (
            tally.referral_code is None,
            -int(tally.count),
            str(tally.referral_code or ""),
        ),
    )
    return [f"Визиты по ссылкам: {total}"] + [
        f"  {tally.referral_code or 'без ref (только utm)'}: {int(tally.count)}"
        for tally in ranked
    ]


def signup_lines(signups: list[OutreachSignupView]) -> list[str]:
    lines: list[str] = [f"Регистрации: {len(signups)}"]
    for signup in signups:
        contact: object = signup.email or signup.phone_number or NONE
        link: str = f"ref {signup.referral_code}" if signup.referral_code else "без ref"
        if signup.utm_source or signup.utm_campaign:
            link += (
                f" (utm: {signup.utm_source or NONE} / {signup.utm_campaign or NONE})"
            )
        businesses: str = ", ".join(str(name) for name in signup.business_names)
        lines.append(
            f"  {contact} — {link}" + (f" — бизнес: {businesses}" if businesses else "")
        )
    return lines + cut_line(len(signups))


def payment_lines(payments: list[OutreachPaymentView]) -> list[str]:
    lines: list[str] = [f"Оплаты: {len(payments)}"]
    for payment in payments:
        mode: str = (
            "режим неизвестен"
            if payment.is_live_mode is None
            else ("LIVE" if payment.is_live_mode else "TEST")
        )
        whose: object = payment.business_name or payment.business_id
        amount: str = str(format_money(payment.amount, SUMMARY_LANGUAGE))
        lines.append(f"  {whose} — {amount} — {mode}")
    return lines + cut_line(len(payments))


def cut_line(shown: int) -> list[str]:
    if shown < int(SUMMARY_ROW_LIMIT):
        return []

    return [f"  (показаны {shown} последних, остальные — на странице)"]
